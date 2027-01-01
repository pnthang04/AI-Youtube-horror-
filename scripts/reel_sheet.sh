#!/bin/bash
# 36 pictures of a reel on one sheet.  bash scripts/reel_sheet.sh IN.mp4 OUT.jpg
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1" | cut -d. -f1)
ffmpeg -v error -y -threads 2 -i "$1" -vf "fps=36/$d,scale=160:-2,setsar=1,tile=12x3" -frames:v 1 -q:v 3 "$2"
