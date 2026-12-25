#!/usr/bin/env python3
"""РИЯ, драмалық монтаж. Бір тізімнен екі нәрсе шығады:
   python3 montazh.py xml              -> RIYA_montazh.xml (Adobe Premiere Pro: File > Import)
   python3 montazh.py video ШЫҒЫС.mp4  -> дайын видео"""
import subprocess,sys,re,os,json
from concurrent.futures import ThreadPoolExecutor
from xml.sax.saxutils import escape
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(H,'..','out'); TMP=os.environ.get('TMP_M','/tmp/m'); os.makedirs(TMP,exist_ok=True)
F=24; S='s' ; Q='q'   # s: сөзі бар кадр, q: шу/тыныштық
B='black'
# клип, басы, соңы, дыбыс түрі
L=[
# ХУК
('v12_81_tereze',.95,2.1,Q),('v9_48_maqta',0,4.45,S),('v12_83_zhurek',2.0,2.75,Q),('v12_84_balalar',1.75,2.55,Q),(B,0,.6,None),
# 1. Жасырын жақсылық
('v9_42_qaigy',2.5,9.2,S),('v11_71_konvert',1.3,3.95,Q),('v11_71_konvert',4.05,8.2,Q),('v9_43_aitpanyz',1.1,3.35,S),('v9_43_aitpanyz',5.6,8.6,S),
('v7_ui_02_azyq',.3,1.8,Q),('v8_31_pesh_tuzetilgen',2.7,5.1,Q),
# 2. Шайтан кіре алмайды, бастықтың сабағы
('v9_44_nege',.4,2.5,Q),('v8_32_kire_almaidy',2.6,6.4,Q),('v9_44_nege',5.4,8.2,S),
('v9_45_riyasyz',2.6,8.6,S),('v9_46_bilemin',1.5,5.2,S),('v9_46_bilemin',6.2,7.6,Q),
('v9_47_sabaq',1.2,2.7,Q),('v9_47_sabaq',4.0,9.95,S),('v9_48_maqta',0,8.9,S),
('v8_33_bloger_keledi',0,2.15,S),('v9_49_sybyr',2.5,9.1,S),
# 3. Мақтау
('v7_ui_03_bloger',1.7,5.5,S),('v9_50_otirik',0,4.5,S),('v9_50_otirik',5.3,9.4,Q),
('v11_72_ashady',2.4,3.9,Q),('v11_72_ashady',4.4,6.85,Q),('v11_72_ashady',7.2,9.1,Q),
('v7_ui_05_korsetu',0,4.35,S),('v7_ui_05_korsetu',5.0,6.9,Q),
('v10_61_osek',.4,2.0,Q),('v10_61_osek',2.5,5.1,S),('v8_34_zheli',4.4,5.7,Q),('v8_34_zheli',6.3,7.8,S),('v10_61_osek',7.6,9.6,Q),
('v11_73_elester',2.0,9.3,S),('v11_74_masattanu',.6,9.2,S),
('v7_ui_04b_zhurek',1.3,4.8,Q),('v10_62_uyat',1.8,4.75,S),('v10_62_uyat',5.4,9.2,Q),
('v9_51_ashyldy_2',.5,4.75,Q),('v9_51_ashyldy_2',5.3,9.6,S),('v7_18_kirinder',0,3.38,S),('v7_18_kirinder',4.0,6.8,Q),
('v10_63_tereze',2.0,4.95,Q),('v10_63_tereze',5.2,8.3,S),
# 4. Шабуыл
('v12_81_tereze',.6,9.98,S),('v12_83_zhurek',.5,9.2,Q),('v12_82_astan',0,9.7,Q),('v12_84_balalar',.4,9.8,S),('v12_85_syrttan_qysqa',2.2,8.5,Q),
# 5. Тәубе және жарық
('v10_64_niet',2.4,3.38,Q),('v10_64_niet',3.45,6.4,S),('v10_64_niet',6.6,9.2,Q),('v10_65_sazhde',1.2,8.95,S),
('v10_66_bloger',1.3,3.95,Q),('v10_66_bloger',4.6,8.9,S),('v7_ui_07_taube',5.0,7.0,S),('v7_ui_07_taube',7.6,9.7,Q),
('v7_24_zhyndar_qashu_qara',.6,2.8,Q),('v7_24_zhyndar_qashu_qara',2.9,4.9,Q),('v7_24_zhyndar_qashu_qara',5.25,7.7,Q),
('v10_67_oshir',.7,4.9,S),('v10_67_oshir',6.2,9.3,Q),('v7_ui_08_atynyz_kim',2.0,9.6,S),('v10_68_zhalgasy',1.2,9.8,Q),
('v7_27_tan',1.0,9.8,S),('ayat',0,7,None)]
# Үстіңгі жол (V2): хуктағы бастықтың сөзінің үстіне Абылайдың күлкісі. (таймлайн секунды, клип, басы, соңы)
fr=lambda x:round(x*F)
seg=[];t=0
for n,a,b,k in L: seg.append(dict(n=n,a=fr(a),b=fr(b),k=k,t=t)); t+=fr(b)-fr(a)
TOT=t
V2=[dict(n='v11_74_masattanu',a=fr(2.0),b=fr(3.6),t=seg[1]['t']+fr(1.7))]
def src(n): return os.path.join(OUT,n+'.mp4')
def gain(s):
    if not s['k']: return 0
    r=subprocess.run(['ffmpeg','-hide_banner','-ss',str(s['a']/F),'-t',str((s['b']-s['a'])/F),'-i',src(s['n']),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]); P=re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS',r); P=float(P[-1]) if P and P[-1]!='-inf' else -60
    goal=-17 if s['k']=='s' else -20
    lo=(-8,8) if s['k']=='s' else (-8,3)
    return round(max(lo[0],min(lo[1],goal-I,-1-P+4)),1)
def gains():
    with ThreadPoolExecutor(4) as x:
        for s,g in zip(seg,x.map(gain,seg)): s['g']=g
def xml():
    ids={}
    def rate(): return '<rate><timebase>24</timebase><ntsc>FALSE</ntsc></rate>'
    def dur(n): return 24*20 if n=='ayat' else int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',src(n)],capture_output=True,text=True).stdout)
    def file(n):
        if n in ids: return f'<file id="{ids[n]}"/>'
        ids[n]=f'file-{len(ids)+1}'; still=n=='ayat'; fn=n+('.png' if still else '.mp4'); w,h=(1080,1920) if still else (720,1280)
        au='' if still else '<audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>2</channelcount></audio>'
        return f'<file id="{ids[n]}"><name>{fn}</name><pathurl>file://localhost/RIYA_Premiere/video/{fn}</pathurl>{rate()}<duration>{dur(n)}</duration><media><video><samplecharacteristics>{rate()}<width>{w}</width><height>{h}</height><anamorphic>FALSE</anamorphic><pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance></samplecharacteristics></video>{au}</media></file>'
    def item(s,i,kind,tr=1):
        n=s['n']; d=s['b']-s['a']; fx=''
        if kind=='v' and n!='ayat': fx='<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory><effecttype>motion</effecttype><mediatype>video</mediatype><parameter><parameterid>scale</parameterid><name>Scale</name><valuemin>0</valuemin><valuemax>1000</valuemax><value>150</value></parameter></effect></filter>'
        if kind=='a': fx=f'<filter><effect><name>Audio Levels</name><effectid>audiolevels</effectid><effectcategory>audiolevels</effectcategory><effecttype>audiolevels</effecttype><mediatype>audio</mediatype><parameter><parameterid>level</parameterid><name>Level</name><valuemin>0</valuemin><valuemax>3.98107</valuemax><value>{10**(s["g"]/20):.4f}</value></parameter></effect></filter><sourcetrack><mediatype>audio</mediatype><trackindex>{tr}</trackindex></sourcetrack>'
        lk=''
        if s.get('g') is not None and s['k'] and kind!='x':
            lk=f'<link><linkclipref>v-{i}</linkclipref><mediatype>video</mediatype><trackindex>1</trackindex></link>'+''.join(f'<link><linkclipref>a{q}-{i}</linkclipref><mediatype>audio</mediatype><trackindex>{q}</trackindex></link>' for q in (1,2))
        pid={'v':'v','a':f'a{tr}','x':'o'}[kind]
        mot=fx or ('' if n=='ayat' else '<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory><effecttype>motion</effecttype><mediatype>video</mediatype><parameter><parameterid>scale</parameterid><name>Scale</name><value>150</value></parameter></effect></filter>')
        return f'<clipitem id="{pid}-{i}"><name>{escape(n)}</name><enabled>TRUE</enabled><duration>{dur(n)}</duration>{rate()}<start>{s["t"]}</start><end>{s["t"]+d}</end><in>{s["a"]}</in><out>{s["b"]}</out>{file(n)}{mot}{lk}</clipitem>'
    v1=''.join(item(s,i,'v') for i,s in enumerate(seg) if s['n']!=B)
    v2=''.join(item({**s,'k':None},i,'x') for i,s in enumerate(V2))
    a=[''.join(item(s,i,'a',q) for i,s in enumerate(seg) if s['k']) for q in (1,2)]
    o=f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4"><sequence id="sequence-1"><name>RIYA montazh</name><duration>{TOT}</duration>{rate()}<timecode>{rate()}<string>00:00:00:00</string><frame>0</frame><displayformat>NDF</displayformat></timecode><media><video><format><samplecharacteristics>{rate()}<width>1080</width><height>1920</height><anamorphic>FALSE</anamorphic><pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance></samplecharacteristics></format><track>{v1}</track><track>{v2}</track></video><audio><numOutputChannels>2</numOutputChannels><format><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics></format><track>{a[0]}<outputchannelindex>1</outputchannelindex></track><track>{a[1]}<outputchannelindex>2</outputchannelindex></track></audio></media></sequence></xmeml>'
    open(os.path.join(H,'RIYA_montazh.xml'),'w').write(o)
    open(os.path.join(H,'klipter.txt'),'w').write('\n'.join(n+('.png' if n=='ayat' else '.mp4') for n in ids)+'\n')
def video(out):
    # бейне: V1 мен V2-ні жалпақ тізімге айналдырамыз
    flat=[]
    for s in seg:
        o=[v for v in V2 if s['t']<=v['t']<s['t']+s['b']-s['a']]
        if o:
            v=o[0]; p=v['t']-s['t']; q=p+v['b']-v['a']
            flat+=[(s['n'],s['a'],s['a']+p),(v['n'],v['a'],v['b']),(s['n'],s['a']+q,s['b'])]
        else: flat.append((s['n'],s['a'],s['b']))
    def part(k,P):
        c=['ffmpeg','-v','error','-y'];f=''
        for i,(n,a,b) in enumerate(P):
            d=(b-a)/F
            if n==B: c+=['-f','lavfi','-t',str(d),'-i','color=black:s=1080x1920:r=24']; f+=f'[{i}:v]'
            elif n=='ayat': c+=['-loop','1','-framerate','24','-t',str(d),'-i',os.path.join(H,'ayat.png')]; f+=f'[{i}:v]'
            else: c+=['-i',src(n)]; f+=f'[{i}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,'
            f+=f'fps=24,setsar=1,format=yuv420p[v{i}];'
        f+=''.join(f'[v{i}]' for i in range(len(P)))+f'concat=n={len(P)}:v=1[v]'
        subprocess.run(c+['-filter_complex',f,'-map','[v]','-c:v','libx264','-crf','20','-maxrate','5M','-bufsize','10M','-preset','veryfast','-threads','2',f'{TMP}/p{k}.mp4'],check=True)
    c=['ffmpeg','-v','error','-y'];f='';m=[]
    for s in seg:
        if not s['k']: continue
        i=len(m);d=(s['b']-s['a'])/F;c+=['-i',src(s['n'])]
        f+=f"[{i}:a]atrim={s['a']/F}:{s['b']/F},asetpts=PTS-STARTPTS,volume={s['g']}dB,afade=t=in:d=0.03,afade=t=out:st={d-.04:.4f}:d=0.04,adelay={round(s['t']/F*1000)}:all=1[a{i}];";m.append(f'[a{i}]')
    f+=''.join(m)+f'amix=inputs={len(m)}:normalize=0:duration=longest,alimiter=limit=0.89:level=disabled,apad,atrim=0:{TOT/F}[a]'
    N=6;z=[flat[round(i*len(flat)/N):round((i+1)*len(flat)/N)] for i in range(N)]
    with ThreadPoolExecutor(3) as x:
        r=[] if os.environ.get('TEK_DYBYS') else [x.submit(part,k,p) for k,p in enumerate(z)]
        r.append(x.submit(subprocess.run,c+['-filter_complex',f,'-map','[a]','-c:a','aac','-b:a','192k',f'{TMP}/a.m4a'],check=True))
        [y.result() for y in r]
    open(f'{TMP}/l.txt','w').write(''.join(f"file 'p{k}.mp4'\n" for k in range(N)))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i',f'{TMP}/l.txt','-i',f'{TMP}/a.m4a','-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',out],check=True)
gains()
if sys.argv[1]=='xml': xml()
else: video(sys.argv[2])
print('ұзақтығы',TOT,'кадр',f'{TOT/F:.2f} с'); json.dump(seg,open(f'{TMP}/seg.json','w'))
