Set-Location C:\Projeler\omer-skills
$f = "rapor\hiz-h3\kravat_crop.png"
foreach ($v in @(@("a_taban", @{}), @("b_wave0", @{WAVEA="0"}), @("c_isikkur", @{ISIKKUR="1"}))) {
  $d = "rapor\hiz-h3\t36\" + $v[0]; New-Item -ItemType Directory -Force $d | Out-Null
  foreach ($k in $v[1].Keys) { Set-Item "env:$k" $v[1][$k] }
  $t = Get-Date
  python tools\foto_video.py $f "$d\turntable.mp4" *> "$d\log.txt"
  ("{0} {1:N1}s exit={2}" -f $v[0], ((Get-Date) - $t).TotalSeconds, $LASTEXITCODE) | Add-Content rapor\hiz-h3\t36\sonuc.txt
  foreach ($k in $v[1].Keys) { Remove-Item "env:$k" }
}
