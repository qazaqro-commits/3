"""Барлық сахнаның жалпы кестесі: python3 sabyr/keste.py"""
import os,subprocess
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__))+'/'
L=[('sahna/12_zhyn_nurdan_ote_almaidy','Бас: жын нұрдан өте алмайды'),('sahna/01_qart_kisi','1. Қарт кісіні өткізеді'),('sahna/02_03_kishi_zhyn_sybyr','2–3. Жол берді, кіші жын сыбырлайды'),('sahna/04_bastyq_artqy_oryndyq','4. Артта бастық жын'),('sahna/05_abylai_eki_zhyn','5. Көліктен шықты'),('sahna/05b_tereze_qagady','5б. Терезені қағады'),('foto/12_ake_men_balalar','6. Терезе түседі'),('foto/13_qyz_qol_bulgady','7. Қыз қол бұлғады'),('sahna/08_alaqan_koz','8. Жынның алақаны'),('sahna/09_taube','9. Тәубе'),('sahna/10_abylai_kulimsireidi','10. Жымиып тұр'),('foto/15_eki_zhyn_ayaldama','11. Жындар жол шетінде қалды'),('sahna/11_abylai_rulde','12. Рульде, соңғы сөзі')]
F=ImageFont.truetype(subprocess.run(['fc-match','-f','%{file}','DejaVu Sans:bold'],capture_output=True,text=True).stdout,22)
o=Image.new('RGB',(7*550+10,2*1020),'#15161a');d=ImageDraw.Draw(o)
for i,(f,t) in enumerate(L):
    x,y=10+i%7*550,i//7*1020
    o.paste(Image.open(D+f+'.png').convert('RGB').resize((540,960)),(x,y+50));d.text((x+4,y+12),t,font=F,fill='white')
o.save(D+'SAHNALAR.jpg',quality=90)
