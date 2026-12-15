# broadcast-voices

Speaker-level analysis of live sports broadcast audio (NFL RedZone, single-game broadcasts, other sports).
Goal: identify every speaker (studio host, play-by-play, analyst, sideline, referee, ads) and attach what each one says to games, teams and plays.

- `capture/` – desktop-audio recorder and live Whisper transcriber (copied from `Documents\redzone_transcripts`, which still runs the live jobs).
- `speakers/` – voice embeddings (SpeechBrain ECAPA) and speaker identification.
- `experiments/` – dated experiments, each with its results write-up.

Data is not in git. Audio, transcripts and embeddings live in `E:\redzone_transcripts\<day>\`; ground-truth pulls (ESPN play-by-play, officials, networks) go in `data/` (ignored).
