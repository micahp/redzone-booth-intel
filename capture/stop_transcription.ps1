# Stops tonight's transcription pipeline. Order matters: the recorder loop first (so it cannot respawn),
# then the recorder's own cmd, its children (audio capture and encoder), then the transcriber.
# Matches only processes started for the 2026-12-07 recording, never the screenstream stream.
$log = 'E:\redzone_transcripts\2026-12-07\autostop.log'
function Stop-One($p) {
  Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
  Add-Content $log ("{0} stopped {1} {2}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $p.ProcessId, $p.Name)
}
$all = Get-CimInstance Win32_Process
$loop = $all | Where-Object { $_.CommandLine -match 'record_loop\.ps1' }
$loop | ForEach-Object { Stop-One $_ }
Start-Sleep 1
$cmds = $all | Where-Object { $_.Name -eq 'cmd.exe' -and $_.CommandLine -match 'redzone_transcripts\\2026-12-07' }
$cmds | ForEach-Object { Stop-One $_ }
Start-Sleep 1
$all = Get-CimInstance Win32_Process
$kids = $all | Where-Object { $_.ParentProcessId -in $cmds.ProcessId -or ($_.Name -in 'python.exe','ffmpeg.exe' -and $_.CommandLine -match 'redzone_transcripts\\2026-12-07') }
$kids | ForEach-Object { Stop-One $_ }
Start-Sleep 1
$all = Get-CimInstance Win32_Process
$tx = $all | Where-Object { $_.CommandLine -match 'transcribe_live\.py' -and $_.CommandLine -match '2026-12-07' }
$tx | ForEach-Object { Stop-One $_ }
Add-Content $log ("{0} auto-stop finished" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'))

