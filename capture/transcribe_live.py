"""Live RedZone transcriber.

Watches <day>/audio/ for 30 s WAV chunks named YYYY-MM-DD_HH-MM-SS.wav (wall-clock start time
of the chunk, written by the ffmpeg recorder reading the stream's own HLS output), transcribes
each finished chunk with faster-whisper on the GPU, and appends lines with absolute clock times:

    transcript.txt    [2026-11-22 15:35:04] text
    transcript.jsonl  {"start": "...", "end": "...", "text": "...", "chunk": "..."}

Times are when the audio reached the stream. The stream itself runs a few seconds behind the
live broadcast, so these times are roughly 3-6 s behind the TV clock.

usage: python transcribe_live.py <day_dir> [--model small.en]
"""
import datetime as dt, glob, json, os, sys, time, wave
import numpy as np

# make the pip-installed CUDA DLLs (cublas, cudnn) findable on Windows
for pkg in ("nvidia.cublas", "nvidia.cudnn"):
    try:
        mod = __import__(pkg, fromlist=["x"])
        for p in mod.__path__:
            b = os.path.join(p, "bin")
            if os.path.isdir(b):
                os.add_dll_directory(b); os.environ["PATH"] = b + os.pathsep + os.environ["PATH"]
    except ImportError:
        pass

from faster_whisper import WhisperModel

day = sys.argv[1]
model_name = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "small.en"
audio = os.path.join(day, "audio")
done_path = os.path.join(day, ".done")
done = set(open(done_path).read().split()) if os.path.exists(done_path) else set()

try:
    model = WhisperModel(model_name, device="cuda", compute_type="float16")
    dev = "cuda"
except Exception as e:  # noqa: BLE001
    print("GPU unavailable, using CPU int8:", e, flush=True)
    model = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=2)
    dev = "cpu"
print(f"model {model_name} on {dev}", flush=True)

txt = open(os.path.join(day, "transcript.txt"), "a", encoding="utf-8")
jl = open(os.path.join(day, "transcript.jsonl"), "a", encoding="utf-8")

while True:
    files = sorted(glob.glob(os.path.join(audio, "*.wav")))
    for f in files[:-1]:  # the newest file is still being written
        name = os.path.basename(f)
        if name in done:
            continue
        t0 = dt.datetime.strptime(name[:-4], "%Y-%m-%d_%H-%M-%S")
        try:
            with wave.open(f, "rb") as w:
                pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        except Exception as e:  # noqa: BLE001  (empty/partial chunk from a recorder restart)
            print("skip", name, e, flush=True); done.add(name); open(done_path, "a").write(name + "\n"); continue
        if pcm.size < 16000:
            done.add(name); open(done_path, "a").write(name + "\n"); continue
        segs, _ = model.transcribe(pcm, language="en", vad_filter=True, beam_size=1)
        for s in segs:
            a = t0 + dt.timedelta(seconds=s.start); b = t0 + dt.timedelta(seconds=s.end)
            text = s.text.strip()
            if not text:
                continue
            txt.write(f"[{a:%Y-%m-%d %H:%M:%S}] {text}\n")
            jl.write(json.dumps({"start": a.isoformat(), "end": b.isoformat(), "text": text, "chunk": name}) + "\n")
        txt.flush(); jl.flush()
        done.add(name); open(done_path, "a").write(name + "\n")
        print("transcribed", name, flush=True)
    time.sleep(5)
