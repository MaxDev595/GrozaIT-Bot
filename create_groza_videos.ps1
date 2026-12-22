$ErrorActionPreference = 'Stop'
$ff = (Get-Command ffmpeg).Source
$root = 'C:\Users\maksw\Documents\ChatGPT\IT school'
$logo = (Get-ChildItem 'C:\Users\maksw\Downloads' -Filter '*GROZA IT.png' | Select-Object -First 1).FullName
$out = Join-Path $root 'dist\videos'
New-Item -ItemType Directory -Force $out | Out-Null

function Make-Video($name, $intro) {
  $target = Join-Path $out $name
  $text = if ($intro) { 'GROZA IT  |  LETS BEGIN' } else { 'GROZA IT  |  SEE YOU SOON' }
  $sub = if ($intro) { 'LEARN IT  -  BUILD THE FUTURE' } else { 'LEARN  -  CREATE  -  GROW' }
  $logoFade = if ($intro) { 'fade=t=in:st=1.1:d=1.4' } else { 'fade=t=in:st=0.6:d=1.1,fade=t=out:st=12.9:d=1.4' }
  $logoScale = if ($intro) { 'scale=720:-1' } else { 'scale=620:-1' }
  $logoX = '(main_w-overlay_w)/2'
  $logoY = if ($intro) { '(main_h-overlay_h)/2-65' } else { '(main_h-overlay_h)/2-55' }
  $vf = "format=yuv420p,drawbox=x=0:y=0:w=iw:h=ih:color=black@0.18:t=fill,drawgrid=width=160:height=160:thickness=1:color=0x79ff2a@0.08,drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='$text':fontcolor=white@0.95:fontsize=38:x=(w-text_w)/2:y=76:enable='between(t,1,14)',drawtext=fontfile='C\:/Windows/Fonts/arial.ttf':text='$sub':fontcolor=0x9aff3b@0.85:fontsize=22:x=(w-text_w)/2:y=h-92:enable='between(t,2,14)'"
  $filter = ('[0:v]scale=1920:1080,' + $vf + '[bg];[1:v]' + $logoScale + ',' + $logoFade + '[lg];[bg][lg]overlay=' + $logoX + ':' + $logoY + ':format=auto[v]')
  $audio = 'sine=frequency=52:duration=15,volume=0.08[low];sine=frequency=220:duration=15,volume=0.035,afade=t=in:st=0:d=1,afade=t=out:st=13:d=2[mid];sine=frequency=880:duration=15,volume=0.018,afade=t=in:st=1:d=1,afade=t=out:st=13:d=2[hi];[low][mid][hi]amix=inputs=3:duration=longest,loudnorm=I=-18:TP=-2:LRA=11[a]'
  $args = @('-y','-f','lavfi','-i','color=c=0x050609:s=1920x1080:r=30:d=15','-loop','1','-i',$logo,'-filter_complex',($filter + ';' + $audio),'-map','[v]','-map','[a]','-t','15','-r','30','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',$target)
  & $ff @args
}

Make-Video 'GROZA_IT_intro_15s.mp4' $true
Make-Video 'GROZA_IT_outro_15s.mp4' $false
Write-Host "Created: $out"
