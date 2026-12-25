#!/bin/bash
# Үйдің іші: 1 + 2 (ішінде балалар) + терезе + 3
cd "$(dirname "$0")/out"
G="curves=master='0/0 0.25/0.33 0.5/0.59 0.8/0.84 1/1',eq=saturation=1.03"
N="fps=24,format=yuv420p,setsar=1,setpts=PTS-STARTPTS"
# бейне: 0-10 | 10-17.5 | балалар 17.5-21.2 | 21.2-23.7 | терезе 23.7-27.7 | блогер 27.7-37.7
ffmpeg -v error -y -i v7_ui_01_kiru.mp4 -i v7_ui_02_azyq.mp4 -i v7_ui_balalar.mp4 -i v7_ui_tereze.mp4 -i v7_ui_03_bloger.mp4 -filter_complex "
[0:v]trim=0:10,$G,$N[a];[1:v]split[p][q];[p]trim=0:7.5,$G,$N[b];[2:v]trim=0:3.7,$G,$N[c];[q]trim=7.5:10,$G,$N[d];[3:v]trim=0:4,$G,$N[e];[4:v]trim=0:10,$G,$N[f];
[a][b][c][d][e][f]concat=n=6:v=1[v];
[0:a]atrim=0:10,afade=t=out:st=9.9:d=0.1[a0];
[1:a]asplit[x][y];[x]atrim=0:7.5,volume=4dB,afade=t=in:d=0.08,afade=t=out:st=7.35:d=0.15,adelay=10000:all=1[a1];
[y]atrim=7.5:10,asetpts=PTS-STARTPTS,volume=4dB,afade=t=in:d=0.1,afade=t=out:st=2.35:d=0.15,adelay=21200:all=1[a3];
[2:a]asplit[k][l];[k]volume=5dB,afade=t=in:d=0.7,afade=t=out:st=3.6:d=0.9,adelay=16800:all=1[a2];
[l]atrim=0:3,lowpass=f=700,volume=-7dB,afade=t=in:d=0.6,afade=t=out:st=2:d=1,adelay=20900:all=1[a5];
[3:a]afade=t=in:d=0.1,afade=t=out:st=3.85:d=0.15,adelay=23700:all=1[a4];
[4:a]afade=t=in:d=0.08,adelay=27700:all=1[a6];
[a0][a1][a2][a3][a4][a5][a6]amix=inputs=7:normalize=0:duration=longest,alimiter=limit=0.89:level=disabled,apad,atrim=0:37.7[m]
" -map "[v]" -map "[m]" -c:v libx264 -crf 17 -preset fast -c:a aac -b:a 192k -movflags +faststart -t 37.7 UI_1_3_bolik.mp4
