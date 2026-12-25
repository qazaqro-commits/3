#!/usr/bin/env python3
# Бүкіл фильм. python3 qos_film.py <боялған клиптер папкасы> <шығыс.mp4>
import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
D,OUT=sys.argv[1],sys.argv[2]; q=lambda x:round(x*24)/24
# бейне, дыбыс, басы, ұзақтығы, дБ
L=[('v7_01_kelu',0,10,2),('v7_02_tabaldyryq',0,10,2),('v7_ui_01_kiru_zhana',0,10,2),
 ('v7_ui_02_azyq',0,7.5,4),('v7_ui_balalar',0,3.7,None),('v7_ui_02_azyq',7.5,2.5,4),('v8_31_pesh_tuzetilgen',0,10,2),
 ('zhyn_qalqan_muse',0,8,0),('v8_32_kire_almaidy',0,10,-2),('zhyn_saray_muse',0,10,0),('zhyn_bastyq_muse',0,8,0),
 ('v8_33_bloger_keledi',0,10,0),('v7_ui_tereze',0,4,0),('v7_ui_03_bloger',0,10,0),('v7_ui_04_kisimsu',0,10,0),('v8_34_zheli',0,10,0),('v8_35_ekrandar',0,10,0),('v7_ui_04b_zhurek',0,5,0),
 ('v7_ui_05_korsetu',0,10,0),
 ('v8_36_tamaq',0,10,0),('v8_37_syzat',0,5,-2),('v7_17_zhyndar_kiru',0,6.25,-2),('v7_18_kirinder',0,10,-2),('v7_19_ui_shaiqalu',0,6.35,-2),
 ('v7_19_ui_shaiqalu',8.25,1.7,-2),('v7_ui_06_kul',2.5,7.5,2),
 ('v7_ui_07_taube',0,10,2),('v8_38_bloger_oshiredi',2.0833,3.5,0),('v7_24_zhyndar_qashu_qara',0,8,-3),('v8_38_bloger_oshiredi',5.8333,2.1667,0),('v7_ui_08_atynyz_kim',0,10,3),
 ('tan_qar',0,12,2),('ayat',0,8,None)]
L=[(n,q(s),q(d),g) for n,s,d,g in L]
def vid(k,part):
    c=['ffmpeg','-v','error','-y'];f=''
    for i,(n,s,d,g) in enumerate(part):
        if n=='ayat':
            c+=['-loop','1','-framerate','24','-t',str(d),'-i',f'{D}/ayat.png']; f+=f'[{i}:v]fade=t=in:st=0.6:d=1.2,fade=t=out:st={d-1}:d=1,'
        else:
            c+=['-i',f'{D}/{n}.mp4']; f+=f'[{i}:v]tpad=stop=3:stop_mode=clone,'
            if n=='tan_qar': f+='fade=t=out:st=11:d=1,'
            if n=='v7_01_kelu': f+='fade=t=in:st=0:d=0.8,'
        f+=f'trim={s}:{s+d},setpts=PTS-STARTPTS,fps=24,setsar=1,format=yuv420p[v{i}];'
    f+=''.join(f'[v{i}]' for i in range(len(part)))+f'concat=n={len(part)}:v=1[v]'
    o=f'{D}/_{k}.mp4'
    subprocess.run(c+['-filter_complex',f,'-map','[v]','-c:v','libx264','-crf','21','-maxrate','2600k','-bufsize','5200k','-preset','veryfast','-threads','2',o],check=True); return o
def aud():
    c=['ffmpeg','-v','error','-y'];f='';t=0;m=[]
    def add(n,s,d,g,at,fi=.06,fo=.12):
        i=len(m); src='v7_27_tan' if n=='tan_qar' else n
        c.extend(['-i',f'{D}/{src}.mp4']); e=min(d,(10 if n=='tan_qar' else 99)-s)
        if n=='tan_qar': fo=1.5
        f_=f'[{i}:a]atrim={s}:{s+e},asetpts=PTS-STARTPTS,volume={g}dB,afade=t=in:d={fi},afade=t=out:st={e-fo}:d={fo},adelay={round(at*1000)}:all=1[a{i}];'
        m.append(f'[a{i}]'); return f_
    for n,s,d,g in L:
        if n=='v7_ui_balalar': f+=add(n,0,4,5,t-.7,.7,.5)
        elif g is not None: f+=add(n,s,d,g,t)
        t+=d
    f+=''.join(m)+f'amix=inputs={len(m)}:normalize=0:duration=longest,alimiter=limit=0.89:level=disabled,apad,atrim=0:{t}[a]'
    subprocess.run(c+['-filter_complex',f,'-map','[a]','-c:a','aac','-b:a','192k',f'{D}/_a.m4a'],check=True); return t
a,b=len(L)//3,2*len(L)//3
with ThreadPoolExecutor(4) as x:
    r=[x.submit(vid,1,L[:a]),x.submit(vid,2,L[a:b]),x.submit(vid,3,L[b:]),x.submit(aud)]; T=[y.result() for y in r]
open(f'{D}/_l.txt','w').write("file '_1.mp4'\nfile '_2.mp4'\nfile '_3.mp4'\n")
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i',f'{D}/_l.txt','-i',f'{D}/_a.m4a','-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',OUT],check=True)
print('ok',T[3])
