#!/bin/bash
# Екінші жартысы: 5 + қалқан жыртылады + 6 күл + 7 тәубе + қашу + 8 аты + таң. $1 = боялған клиптер папкасы
OUT="$(cd "$(dirname "$0")/out" && pwd)"; cd "$1"
python3 - "$OUT/UI_5_songy.mp4" <<'P'
import subprocess,sys
# клип, басы, ұзақтығы (секунд), дыбыс дБ
L=[('v7_ui_05_korsetu',0,10,0),('v7_17_zhyndar_kiru',0,6.25,-3),('v7_ui_06_kul',0,10,2),('v7_ui_07_taube',0,10,2),
   ('v7_24_zhyndar_qashu',1.75,6.25,-3),('v7_ui_08_atynyz_kim',0,10,3),('v7_27_tan',0,10,2)]
cmd=['ffmpeg','-v','error','-y'];f='';t=0
for i,(n,s,d,g) in enumerate(L):
    cmd+=['-i',n+'.mp4']
    f+=f'[{i}:v]tpad=stop=2:stop_mode=clone,trim={s}:{s+d},setpts=PTS-STARTPTS,fps=24,setsar=1,format=yuv420p[v{i}];'
    f+=f'[{i}:a]atrim={s}:{s+d},asetpts=PTS-STARTPTS,volume={g}dB,afade=t=in:d=0.06,afade=t=out:st={d-0.12}:d=0.12,apad=whole_dur={d}[a{i}];'
    t+=d
f+=''.join(f'[v{i}][a{i}]' for i in range(len(L)))+f'concat=n={len(L)}:v=1:a=1[v][x];[x]alimiter=limit=0.89:level=disabled[a]'
cmd+=['-filter_complex',f,'-map','[v]','-map','[a]','-c:v','libx264','-crf','20','-preset','veryfast','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[1]]
subprocess.run(cmd,check=True);print('ok',t)
P
