# Records the PC's audio output directly (WASAPI loopback, via screenstream's deskaudio.py)
# into 30 s mono 16 kHz WAV chunks named by wall-clock start time. No HTTP in the path.
# Restarts within 2 s if the pair ever exits.
param([string]$Day = ('E:\redzone_transcripts\' + (Get-Date -Format 'yyyy-MM-dd')))
$ss = 'C:\Users\micah\OneDrive\Desktop\Workspace\screenstream'
New-Item -ItemType Directory -Force "$Day\audio" | Out-Null
$cmd = "`"C:\Python314\python.exe`" `"$ss\deskaudio.py`" 2>>`"$Day\loopback.log`" | `"$ss\ffmpeg.exe`" -hide_banner -loglevel error -f s16le -ar 48000 -ac 2 -i pipe:0 -ac 1 -ar 16000 -f segment -segment_time 30 -reset_timestamps 1 -strftime 1 `"$Day\audio\%Y-%m-%d_%H-%M-%S.wav`" 2>>`"$Day\recorder.err`""
while ($true) {
    Add-Content "$Day\recorder.log" "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') loopback recorder started"
    cmd.exe /c $cmd
    Add-Content "$Day\recorder.log" "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') loopback recorder exited; restarting"
    Start-Sleep 2
}

