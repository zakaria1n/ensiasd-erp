from pathlib import Path
import html
import cairosvg
P=Path(__file__).resolve().parents[1]/'docs'/'rapport'/'illustrations'
P.mkdir(parents=True,exist_ok=True)
base='<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="650" viewBox="0 0 1200 650"><rect width="1200" height="650" fill="#ffffff"/><style>text{font-family:Arial,sans-serif;fill:#102e49}.label{font-size:22px}.small{font-size:18px}.title{font-size:28px;font-weight:bold}.big{font-size:48px;font-weight:bold;fill:#087d86}</style>'
def text(x,y,s,cls='label',anchor='middle'): return f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}">{html.escape(s)}</text>'
def rect(x,y,w,h,fill='#edf5f6',stroke='#bcd7db',r=18): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
def line(x1,y1,x2,y2): return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#168e96" stroke-width="5" fill="none" marker-end="url(#a)"/>'
arrow='<defs><marker id="a" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0 0 L0 6 L9 3 Z" fill="#168e96"/></marker></defs>'
def file(x,y): return f'<path d="M{x} {y} h70 l22 22 v92 h-92 z" fill="#fff" stroke="#148b8e" stroke-width="3"/><path d="M{x+70} {y} v22 h22" fill="none" stroke="#148b8e" stroke-width="3"/><path d="M{x+20} {y+47} h48 M{x+20} {y+61} h48 M{x+20} {y+75} h48" stroke="#9cc7c7" stroke-width="4"/>'
def person(x,y): return f'<circle cx="{x}" cy="{y}" r="20" fill="#14979c"/><path d="M{x-35} {y+65} q0-44 35-44 t35 44" fill="#d8eeee" stroke="#14979c" stroke-width="3"/>'
def save(name,s):
 s+='</svg>'; (P/(name+'.svg')).write_text(s,encoding='utf-8'); cairosvg.svg2png(bytestring=s.encode(),write_to=str(P/(name+'.png')),output_width=1800,output_height=975)
s=base+arrow+text(200,55,'AVANT · fichiers dispersés','title')+text(600,55,'TRANSITION','title')+text(1000,55,'APRÈS · Odoo centralisé','title')
for i in range(7): s+=file(45+(i%4)*65,110+(i//4)*105)
s+=text(180,390,'7 fichiers Excel','title')+text(180,425,'Saisies séparées · doublons','small')+text(180,453,'formats et références hétérogènes','small')
s+=line(348,300,455,300)+rect(460,190,280,230)+text(600,235,'NETTOYER','title')+text(600,280,'Normaliser et filtrer','label')+text(600,320,'Importer par l’ORM','label')+text(600,360,'Contrôler les résultats','label')+line(745,300,830,300)
s+=rect(840,145,300,145,'#102e49','#102e49')+'<text x="990" y="210" text-anchor="middle" style="font: bold 43px Arial;fill:white">ODOO</text><text x="990" y="248" text-anchor="middle" style="font: 20px Arial;fill:#bce6e4">Scolarité centralisée</text>'
s+='<ellipse cx="990" cy="355" rx="90" ry="23" fill="#d7eded" stroke="#148b8e" stroke-width="3"/><path d="M900 355 v60 c0 31 180 31 180 0 v-60" fill="#e9f5f4" stroke="#148b8e" stroke-width="3"/><ellipse cx="990" cy="415" rx="90" ry="23" fill="#e9f5f4" stroke="#148b8e" stroke-width="3"/>'+text(990,382,'Base commune','small')
for x,n in [(865,'Admin.'),(990,'Professeur'),(1115,'Étudiant')]: s+=person(x,520)+text(x,620,n,'small')
save('transformation',s)
s=base+arrow+text(600,55,'UNE INSTANCE DÉDIÉE, TROIS PROFILS','title')
for x,n in [(150,'Administration'),(350,'Professeur'),(550,'Étudiant')]: s+=person(x,100)+text(x,195,n,'label')
s+=rect(70,230,580,65,'#edf5f6')+text(360,270,'Navigateurs · accès HTTP local : 8070','label')+line(360,300,360,350)
s+=rect(60,350,610,235,'#102e49','#102e49')+'<text x="365" y="398" text-anchor="middle" style="font:bold 30px Arial;fill:white">ODOO 20 · instance du projet</text>'
for x,n in [(130,'Contacts'),(275,'Calendrier'),(420,'Employés'),(565,'Portail')]: s+=rect(x-62,425,125,55,'#f5fbfb','#f5fbfb',8)+text(x,460,n,'small')
s+=rect(130,505,470,52,'#167b85','#167b85',8)+'<text x="365" y="538" text-anchor="middle" style="font:bold 19px Arial;fill:white">Module scolaire personnalisé</text>'
s+=line(680,390,750,390)+rect(755,340,370,95)+text(940,380,'PostgreSQL 16','title')+text(940,410,'Base ensiasd_erp','small')
s+=line(680,485,750,485)+rect(755,455,370,76)+text(940,501,'Stockage des supports','label')
s+=line(680,565,750,565)+rect(755,550,370,70)+text(940,593,'Google Gemini · résumé','label')
save('architecture',s)
s=base+arrow+text(600,60,'DU FICHIER SOURCE AUX DONNÉES UTILISABLES','title')
xs=[150,450,750,1050]; nums=['7','586','570','534']; labs=['fichiers Excel','lignes brutes','lignes nettoyées','lignes sources importées']
for i,(x,n,l) in enumerate(zip(xs,nums,labs)):
 s+=f'<circle cx="{x}" cy="220" r="66" fill="{("#102e49" if i in (0,3) else "#e4f3f2")}"/>'
 s+=f'<text x="{x}" y="232" text-anchor="middle" style="font:bold 38px Arial;fill:{("white" if i in (0,3) else "#087d86")}">{n}</text>'+text(x,320,l,'small')
 if i<3: s+=line(x+72,220,xs[i+1]-75,220)
s+=text(600,390,'Nettoyage','title')+text(950,390,'Validation à l’import','title')
s+=rect(505,425,190,80,'#fff2e9','#e5c1a4')+text(600,462,'16 rejets','title')+text(600,489,'doublons, valeurs…','small')
s+=rect(855,425,190,80,'#fff2e9','#e5c1a4')+text(950,462,'36 refus','title')+text(950,489,'règle RG-18','small')
s+=text(600,585,'438 notes importées  +  197 finales calculées  =  635 notes','title')
save('migration',s)

s=base+arrow+text(600,55,'UN PARCOURS PARTAGÉ, DES ACCÈS ADAPTÉS','title')
for x,label,detail in [(180,'Administration','Organise et contrôle'),(600,'Professeur','Enseigne et publie'),(1020,'Étudiant','Consulte ses données')]:
 s+=person(x,105)+text(x,210,label,'title')+text(x,244,detail,'small')
s+=line(180,275,500,365)+line(600,275,600,350)+line(1020,275,700,365)
s+=rect(430,365,340,130,'#102e49','#102e49')+'<text x="600" y="420" text-anchor="middle" style="font:bold 32px Arial;fill:white">Scolarité Odoo</text><text x="600" y="460" text-anchor="middle" style="font:20px Arial;fill:#c4e9e7">Une base commune</text>'
for x,n in [(165,'Personnes'),(380,'Planning'),(600,'Évaluations'),(820,'Supports'),(1035,'Résultats')]:
 s+=rect(x-90,550,180,55,'#edf5f6','#c4dddf',10)+text(x,585,n,'small')
save('solution_cible',s)
