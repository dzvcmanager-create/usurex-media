# master para redes: compresor suave + limitador + -12 LUFS (dos pasadas). Uso: master.sh mudo.mp4 mezcla.wav salida.mp4
set -e
F="acompressor=threshold=-18dB:ratio=3:attack=5:release=90:makeup=2,alimiter=limit=0.89:attack=3:release=60"
M=$(ffmpeg -hide_banner -i "$2" -af "$F,loudnorm=I=-12:TP=-1:LRA=7:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -y -loglevel error -i "$1" -i "$2" -filter_complex "[1]$F,loudnorm=I=-12:TP=-1:LRA=7:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest "$3"
