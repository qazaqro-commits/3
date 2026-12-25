#!/bin/bash
# Анаморфик түс: ./boyau.sh шығыс_папка клип1 клип2 ...  (1080x1920)
cd "$(dirname "$0")"; D=$1; shift
GR=$(tr -d '\n' < grade_ana.txt)
for c in "$@"; do ffmpeg -v error -y -i out/$c.mp4 -filter_complex "[0:v]format=gbrp,$GR,fps=24,format=yuv420p,setsar=1[v]" -map "[v]" -map 0:a -c:v libx264 -crf 14 -preset veryfast -c:a copy $D/$c.mp4 && echo ok $c; done
