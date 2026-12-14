from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
import cairosvg

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/rapport/illustrations_academiques'
OUT.mkdir(parents=True,exist_ok=True)
PURPLE='#714B67'; DARK='#38323a'; GRAY='#746e73'; PALE='#ded5db'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none'})
def start(w=10,h=5):
 fig,ax=plt.subplots(figsize=(w,h));fig.patch.set_facecolor('white');ax.set_xlim(0,100);ax.set_ylim(0,100);ax.axis('off');return fig,ax
def label(ax,x,y,text,size=11,weight='normal',color=DARK,ha='center'):
 ax.text(x,y,text,fontsize=size,color=color,ha=ha,va='center',fontweight=weight,linespacing=1.5)
def connector(ax,x1,y1,x2,y2,arrow=True):
 p=FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>' if arrow else '-',mutation_scale=10,linewidth=1.25,color=PURPLE,shrinkA=0,shrinkB=0);ax.add_patch(p)
def save(fig,name):
 fig.savefig(OUT/(name+'.svg'),bbox_inches='tight',pad_inches=.08,facecolor='white');fig.savefig(OUT/(name+'.png'),dpi=220,bbox_inches='tight',pad_inches=.08,facecolor='white');plt.close(fig)

fig,a=start(10,5)
label(a,20,90,'SITUATION INITIALE',11,'bold',PURPLE);label(a,50,90,'REPRISE',11,'bold',PURPLE);label(a,80,90,'SITUATION CIBLE',11,'bold',PURPLE)
a.plot([4,96],[83,83],color=PALE,lw=.8)
label(a,20,68,'7 fichiers Excel',15,'bold');label(a,20,48,'Saisies séparées\nFormats hétérogènes\nDoublons et références erronées',10,color=GRAY)
label(a,50,68,'Nettoyage',13,'bold');label(a,50,51,'Normaliser  •  Contrôler\nImporter par l’ORM',10,color=GRAY)
label(a,80,68,'Odoo 20',15,'bold');label(a,80,48,'Données communes\nAccès selon le profil\nAdministration · Professeur · Étudiant',10,color=GRAY)
connector(a,33,68,39,68);connector(a,61,68,67,68)
label(a,50,18,'Du traitement manuel à un référentiel scolaire partagé',10,color=GRAY)
save(fig,'01_transformation')

fig,a=start(10,4)
label(a,50,89,'Trois profils, un même référentiel',13,'bold',PURPLE)
for x,t,sub in [(15,'Administration','Référentiels et évaluations'),(50,'Professeur','Notes et contenus'),(85,'Étudiant','Consultation personnelle')]:
 label(a,x,66,t,11,'bold');label(a,x,53,sub,9,color=GRAY);connector(a,x,42,50,20,False)
label(a,50,12,'Odoo 20  /  Scolarité',12,'bold',PURPLE)
save(fig,'02_solution')

fig,a=start(10,5)
label(a,50,92,'ADMINISTRATION     ·     PROFESSEUR     ·     ÉTUDIANT',10,'bold',PURPLE)
label(a,50,77,'Navigateurs — instance locale : port 8070',11)
connector(a,50,70,50,61)
label(a,50,54,'ODOO 20   /   ENSIASD SCOLARITÉ',14,'bold',PURPLE)
label(a,50,41,'Contacts  ·  Calendrier  ·  Employés  ·  Portail',9,color=GRAY)
connector(a,50,38,50,32,False);a.plot([8,92],[32,32],color=PALE,lw=1)
for x,t,sub in [(16,'PostgreSQL 16','Base ensiasd_erp'),(50,'Filestore','Supports pédagogiques'),(84,'Google Gemini','Génération de résumés')]:
 connector(a,x,31,x,23);label(a,x,16,t,10,'bold');label(a,x,6,sub,8,color=GRAY)
save(fig,'03_architecture')

fig,a=start(10,4.7)
vals=[('7','fichiers Excel'),('586','lignes brutes'),('570','lignes nettoyées'),('534','lignes importées')]
for x,(number,lab) in zip([10,36,64,90],vals):
 label(a,x,74,number,22,'bold',PURPLE);label(a,x,57,lab,9)
for x1,x2 in [(18,28),(44,56),(72,82)]:connector(a,x1,72,x2,72)
label(a,50,36,'16 rejets au nettoyage',9,color=GRAY);label(a,81,25,'36 refus à l’import : RG-18',9,color=GRAY)
a.plot([8,92],[12,12],color=PALE,lw=.8)
label(a,50,2,'438 notes importées  +  197 finales calculées  =  635 notes',11,'bold',PURPLE)
save(fig,'04_migration')

mapping={'#17365D':'#714B67','#2B5B84':'#8B6980','#0F766E':'#714B67','#CCFBF1':'#F4F0F3','#EBF2F7':'#F4F0F3','#F8FAFC':'#FFFFFF','#8FB0CC':'#C2AFBC','#15803D':'#714B67','#1E293B':'#38323A','#475569':'#746E73'}
for n in ['03_cas_utilisation_uml','04_modele_donnees_mcd','05_sequence_generation_ia']:
 raw=(ROOT/'docs/diagrams'/f'{n}.svg').read_text(encoding='utf-8')
 raw=raw.replace('1 fiche contact partagée par étudiant et professeur','une fiche contact pour chaque étudiant et professeur')
 for src,dst in mapping.items():raw=raw.replace(src,dst)
 (OUT/f'{n}.svg').write_text(raw,encoding='utf-8');cairosvg.svg2png(bytestring=raw.encode(),write_to=str(OUT/f'{n}.png'),output_width=2040)
print('Illustrations académiques générées :', OUT)
