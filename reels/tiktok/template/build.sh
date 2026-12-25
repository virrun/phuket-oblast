#!/bin/bash
# Сборка ролика. Запуск: DAY=5 COVER=1+1.3 bash build.sh  (COVER = номер реплики + секунда)
set -e; cd "$(dirname "$0")"; DAY=${DAY:?укажи DAY}; COVER=${COVER:-1+1.3}
python3 -c "import cairocffi,numpy" 2>/dev/null || pip install -q --break-system-packages cairocffi numpy
[ -d node_modules/@theatre ] || npm i --silent @theatre/core
node tl.mjs; python3 snd.py; F=$(python3 -c "import json,subprocess as s;print(int(json.loads(s.check_output(['python3','film.py','times']))[1]*30))"); M=$((F/2))
(python3 film.py 0 $M a.mp4 & python3 film.py $M $F b.mp4; wait); printf "file a.mp4\nfile b.mp4\n">l.txt
ffmpeg -y -loglevel error -f concat -i l.txt -i mix.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart full.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 full.mp4); BR=$(python3 -c "print(int(3.62e6*8/$D/1000-128-12))")
for p in 1 2; do ffmpeg -y -loglevel error -i full.mp4 -c:v libx264 -preset medium -b:v ${BR}k -pass $p -pix_fmt yuv420p $( [ $p = 1 ] && echo "-an -f mp4 /dev/null" || echo "-c:a aac -b:a 128k -movflags +faststart ostrov_den$DAY.mp4"); done
python3 film.py still "$COVER"; ffmpeg -y -loglevel error -i f00.png -vf format=yuvj420p -q:v 2 "cover_den$DAY.jpg"
ls -l "ostrov_den$DAY.mp4" "cover_den$DAY.jpg"
