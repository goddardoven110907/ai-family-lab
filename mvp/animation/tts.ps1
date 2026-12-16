param([string]$JobsFile)
Add-Type -AssemblyName System.Speech
$jobs = Get-Content -Raw -Encoding UTF8 $JobsFile | ConvertFrom-Json
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$voice = $synth.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -eq 'zh-CN' } | Select-Object -First 1
if(-not $voice){ throw 'No zh-CN voice installed' }
$synth.SelectVoice($voice.VoiceInfo.Name)
if($env:TTS_RATE){ $synth.Rate = [int]$env:TTS_RATE } else { $synth.Rate = 0 }
foreach($j in $jobs){
  $synth.SetOutputToWaveFile($j.path)
  $synth.Speak([string]$j.text)
}
$synth.SetOutputToNull()
$synth.Dispose()
