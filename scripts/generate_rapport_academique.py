from pathlib import Path
import shutil, json
import fitz
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from PIL import Image
R=Path(__file__).resolve().parents[1]; D=R/'docs'/'rapport'; S=R/'docs'/'screenshots'/'v2'; I=D/'illustrations_academiques'; G=I
OUT=D/'Rapport_Final_ERP_ENSIASD.pdf'; COVER=D/'Rapport_Final_ERP_ENSIASD_Logo.pdf'; BODY=D/'_corps_academique.pdf'
font=Path('C:/Windows/Fonts'); pdfmetrics.registerFont(TTFont('Inter',str(font/'arial.ttf'))); pdfmetrics.registerFont(TTFont('InterB',str(font/'arialbd.ttf')))
W,H=A4; navy=HexColor('#714B67'); teal=HexColor('#714B67'); light=HexColor('#f7f5f6'); muted=HexColor('#777077'); ink=HexColor('#302c30'); border=HexColor('#d9d2d6'); amber=light
c=canvas.Canvas(str(BODY),pagesize=A4); c.setTitle('Rapport de projet ERP ENSIASD')
def p(x,y,t,w=490,size=10,leading=14,color=ink,bold=False):
 st=ParagraphStyle('t',fontName='InterB' if bold else 'Inter',fontSize=size,leading=leading,textColor=color,spaceAfter=0,allowWidows=0,allowOrphans=0)
 a=Paragraph(t,st); _,h=a.wrap(w,1000); a.drawOn(c,x,y-h); return y-h
def page(n,title,kicker):
 c.setFillColor(muted);c.setFont('Inter',8);c.drawString(43,H-38,'ENSIASD TAROUDANT  |  PROJET DE FIN DE MODULE ERP')
 c.setStrokeColor(border);c.line(43,H-47,W-43,H-47)
 c.setFillColor(navy);c.setFont('InterB',17);c.drawString(43,H-77,title)
 c.setFillColor(muted);c.setFont('Inter',8.5);c.drawString(43,H-96,kicker.upper())
 c.setStrokeColor(border);c.line(43,51,W-43,51)
 c.setFont('Inter',8);c.setFillColor(muted);c.drawString(43,35,'BELLAOUI  ·  DAHKOUNE  ·  SANBOULI');c.drawRightString(W-43,35,str(n));return H-120
def finish(): c.showPage()
def line(x,y,x2,y2,col=border): c.setStrokeColor(col); c.line(x,y,x2,y2)
def box(x,y,w,h,fill=light):
 c.setStrokeColor(border); c.setLineWidth(.6); c.line(x,y+h,x+w,y+h); c.line(x,y,x+w,y)
def img(path,x,top,w,h,caption=None):
 if not Path(path).exists(): raise FileNotFoundError(path)
 im=Image.open(path); iw,ih=im.size; sc=min(w/iw,h/ih); dw,dh=iw*sc,ih*sc; c.drawImage(str(path),x+(w-dw)/2,top-dh,width=dw,height=dh,mask='auto');
 if caption: p(x,top-dh-6,caption,w,8,10,muted)
 return top-dh-(21 if caption else 0)
def screenshot(name,top,caption,h=225):
 cropmap={'15_etudiant_portail_my.png':(45,50,970,285),'17_etudiant_notes.png':(50,45,975,400),'19_etudiant_resume_ia.png':(55,40,970,760),'02_admin_dashboard.png':(0,0,1024,480),'03_admin_etudiants.png':(0,0,1024,510),'10_prof_dashboard.png':(0,0,1024,410),'11_prof_notes.png':(0,0,1024,520),'12_prof_support_publie.png':(0,0,1024,365),'05_admin_modules.png':(0,0,1024,470),'02b_admin_filieres_kanban.png':(0,0,1024,380),'13_prof_resume_a_verifier.png':(0,0,1024,550),'14_prof_resume_publie.png':(0,0,1024,550),'20_etudiant_sdbdia_isolation.png':(50,40,970,360)}
 source=S/name
 if name in cropmap:
  cache=D/'_crops_refonte'; cache.mkdir(exist_ok=True); dest=cache/name
  Image.open(source).crop(cropmap[name]).save(dest); source=dest
 return img(source,43,top,509,h,caption)
def figure(name,top,caption,h=300): return img(I/name,43,top,509,h,caption)
def oldfig(name,top,caption,h=350): return img(G/name,43,top,509,h,caption)
def heading(y,s): return p(43,y,s,509,13,17,navy,True)-8
def prose(y,s): return p(43,y,s,509,10.5,15)-12
def bullets(y,items):
 for s in items: y=p(55,y,'<font color="#714B67">•</font>  '+s,490,10,14)-7
 return y
def cards(y,items):
 w=509/len(items)
 c.setStrokeColor(border);c.setLineWidth(.5);c.line(43,y-6,552,y-6)
 for i,(value,label) in enumerate(items):
  x=43+i*w
  p(x+6,y-18,value,w-12,13,16,navy,True)
  p(x+6,y-38,label,w-12,9.3,12,ink)
 c.line(43,y-60,552,y-60)
 return y-76
def table(y,rows,widths=None):
 widths=widths or [150,359]; x0=43
 c.setStrokeColor(border);c.setLineWidth(.5);c.line(x0,y,x0+sum(widths),y)
 for i,row in enumerate(rows):
  hs=[]
  for txt,w in zip(row,widths):
   st=ParagraphStyle('cell',fontName='InterB' if i==0 else 'Inter',fontSize=9.3,leading=12.7,textColor=navy if i==0 else ink)
   obj=Paragraph(txt,st);_,h=obj.wrap(w-12,900);hs.append((obj,h))
  rh=max(h for _,h in hs)+15;xx=x0
  for (obj,h),w in zip(hs,widths):obj.drawOn(c,xx+6,y-7-h);xx+=w
  y-=rh;c.setStrokeColor(border);c.line(x0,y,x0+sum(widths),y)
 return y-15

y=page(2,'Sommaire','Organisation du rapport')
entries=[('Introduction',3),('Cadrage et objectifs',4),('Acteurs et besoins',5),('Analyse du système existant',6),('Solution cible et écarts',7),('Architecture de la solution',8),('Cas d’utilisation',9),('Modèle de données',10),('Règles de gestion et accès',11),('Paramétrage Odoo',12),('Module scolaire personnalisé',13),('Espace administration',14),('Espace professeur',15),('Portail étudiant',16),('Fonctionnement de l’intelligence artificielle',17),('Résultats de l’intelligence artificielle',18),('Préparation et nettoyage',19),('Importation et résultats',20),('Tests et recette',21),('Déploiement et conduite du changement',22),('Conclusion et livraison',23)]
for title,num in entries:
 p(51,y,title,450,10.2,13,ink);c.setFillColor(navy);c.setFont('InterB',10);c.drawRightString(545,y-10,str(num));c.setStrokeColor(border);c.setLineWidth(.35);c.line(51,y-20,545,y-20);y-=25.5
finish()
y=page(3,'Introduction','Contexte et ambition')
y=prose(y,'Dans le scénario proposé par le sujet, la scolarité de l’ENSIASD Taroudant repose sur sept fichiers Excel dispersés. La multiplication des copies et les saisies manuelles compliquent la cohérence des informations et leur partage.')
y=prose(y,'Notre projet de fin de module consiste à intégrer un ERP Odoo pour centraliser la scolarité et mettre à disposition des étudiants des résumés de cours générés par intelligence artificielle. Les données utilisées sont fictives et l’installation est locale.')
y=cards(y-8,[('7','fichiers sources'),('3','profils utilisateurs'),('1','référentiel partagé')]);y=heading(y-8,'Une démarche complète')
y=bullets(y,['Analyser les besoins et les écarts avec les fonctions standard.','Paramétrer Odoo et réaliser les fonctions scolaires spécifiques.','Nettoyer et importer les données, puis vérifier les parcours.','Préparer la formation et la conduite du changement.'])
y=heading(y-6,'Périmètre et méthode')
y=prose(y,'Le projet s’appuie sur une instance locale dédiée, une base de démonstration et une base de test. Il s’agit d’un exercice d’intégration fondé sur des données fictives ; le déploiement réel décrit dans ce rapport reste une proposition.')
y=prose(y,'La démarche associe diagnostic des fichiers, choix des fonctions standard, adaptation aux besoins scolaires, migration contrôlée et vérification des parcours. Les constats chiffrés proviennent des résultats de migration, des statistiques et des journaux conservés avec le projet.')
finish()
y=page(4,'Cadrage et objectifs','Pilotage')
y=table(y,[['Objectif','Résultat attendu'],['Centraliser','Réunir étudiants, enseignants, modules, évaluations et notes.'],['Fiabiliser','Contrôler les références, les horaires et les notes.'],['Partager','Donner à chaque profil un accès adapté à ses activités.'],['Innover','Publier des résumés IA après vérification pédagogique.']])
y=heading(y-5,'Planning indicatif · 15 jours')
y=table(y,[['Période','Étape prévue'],['J1–J3','Cadrage et analyse'],['J4–J6','Conception et paramétrage'],['J7–J11','Module et migration'],['J12–J15','Tests, recette et rapport']]);y=heading(y,'Risques et réponses')
y=table(y,[['Risque','Réponse prévue'],['Données incohérentes','Nettoyage, rejets et registre de réconciliation.'],['Disponibilité du service IA','Traitement différé, message d’erreur et relance.'],['Adoption par les utilisateurs','Démonstration, formation courte et accompagnement.']])
finish()
y=page(5,'Acteurs et besoins','Analyse fonctionnelle')
y=table(y,[['Acteur','Besoin essentiel'],['Administration','Gérer les personnes, les filières, les emplois du temps et les évaluations ; suivre les indicateurs.'],['Professeur','Consulter son activité, saisir les notes de ses modules, déposer un support et publier son résumé vérifié.'],['Étudiant','Consulter son emploi du temps, ses résultats et les contenus publiés de sa filière.'],['Direction','Disposer d’une vue consolidée de la scolarité.']])
y=heading(y-6,'Qualités attendues')
y=cards(y,[('Accès','adapté aux rôles'),('Fiabilité','contrôles métier'),('Lisibilité','interface en français')]);y=prose(y,'Le projet doit préserver la confidentialité des données, tracer les anomalies de migration et permettre une démonstration reproductible. Les supports transmis à l’IA ne doivent pas contenir de données personnelles étudiantes.')
y=prose(y,'Le périmètre comprend les processus de scolarité et la publication pédagogique. Le paiement, les inscriptions publiques et la reconnaissance de texte des PDF scannés ne font pas partie de la réalisation.')
y=heading(y,'Besoins non fonctionnels')
y=bullets(y,['Des accès limités selon les responsabilités de chaque utilisateur.','Une interface lisible et utilisable en français.','Des données contrôlées et une migration documentée.'])
finish()
y=page(6,'Comprendre le système existant','Analyse AS-IS')
y=prose(y,'Les fichiers décrivent des domaines liés mais sont manipulés séparément. Une correction effectuée dans un fichier ne se propage pas automatiquement aux autres.')
y=figure('01_transformation.png',y,'Figure 1 — Passage des fichiers dispersés à une scolarité centralisée.',300)
y=heading(y-12,'Trois difficultés structurantes')
y=table(y,[['Limite','Conséquence'],['Fragmentation','Les listes, calendriers et notes circulent dans plusieurs fichiers.'],['Qualité','Doublons, valeurs manquantes et références inconnues exigent un traitement.'],['Saisies manuelles','Les contrôles et calculs dépendent de manipulations répétées.']],[135,374])
finish()
y=page(7,'Cible et écarts','Solution TO-BE')
y=prose(y,'La cible relie les trois profils à une base commune. Les données sont nettoyées avant import ; les contrôles de l’application complètent ensuite les validations de migration.')
y=figure('02_solution.png',y,'Figure 2 — Une scolarité partagée selon les rôles.',255)
y=heading(y-8,'Gap analysis')
y=table(y,[['Besoin','Odoo standard','Complément réalisé'],['Identités','Contacts, Employés','Fiches scolaires et liens'],['Planification','Calendrier','Séances et évaluations'],['Notes','Fonctions générales','Saisie et calcul scolaire'],['Cours et IA','Portail','Support, résumé et publication']],[125,150,234])
finish()
y=page(8,'Architecture de la solution','Conception')
y=prose(y,'L’instance dédiée utilise Odoo et PostgreSQL sur l’installation Windows existante. Les utilisateurs accèdent aux fonctions par navigateur ; le fournisseur IA intervient uniquement pour la génération de résumés.')
y=figure('03_architecture.png',y,'Figure 3 — Composants réels et relations principales.',390)
y=cards(y-10,[('Odoo','standard + module scolaire'),('PostgreSQL','référentiel du projet'),('Gemini','génération de résumés')]);y=prose(y,'Le stockage des supports est associé à l’instance ; les clés sont conservées hors du code et la vérification du contenu généré reste humaine.')
finish()
y=page(9,'Cas d’utilisation','Conception fonctionnelle')
y=prose(y,'Les droits et les parcours diffèrent selon le rôle. Le diagramme présente les interactions principales autour de la scolarité.')
y=oldfig('03_cas_utilisation_uml.png',y,'Figure 4 — Cas d’utilisation des trois profils.',430)
y=bullets(y-8,['Administration : référentiels, calendrier, évaluations et suivi.','Professeur : notes, supports et vérification des résumés.','Étudiant : consultation de ses données et des contenus publiés.'])
finish()
y=page(10,'Modèle de données','Conception métier')
y=prose(y,'La filière organise les étudiants et les modules. Les séances, évaluations, notes et supports sont liés aux modules ; les résumés sont rattachés aux supports.')
y=oldfig('04_modele_donnees_mcd.png',y,'Figure 5 — Modèle de données et relations principales.',430)
y=bullets(y-8,['Une filière regroupe plusieurs étudiants et plusieurs modules.','Un professeur peut enseigner plusieurs modules ; un module peut avoir plusieurs professeurs.','Une note associe un étudiant à un module et à un type d’évaluation.'])
finish()
y=page(11,'Règles et accès','Sécurité et qualité')
y=table(y,[['Règle','Application'],['Identifiants','Matricules et codes uniques pour éviter les doublons.'],['Notes','Valeur comprise entre 0 et 20 ; cohérence entre étudiant et filière.'],['Planning','Contrôle des conflits de créneaux et de surveillance.'],['Évaluation','Saisie liée à une évaluation passée et non annulée (RG-18).'],['Résumé','Vérification avant publication aux étudiants de la filière.']])
y=heading(y,'Accès par profil')
y=table(y,[['Ressource','Administration','Professeur','Étudiant'],['Référentiels','Gestion','Lecture limitée','Selon profil'],['Notes','Gestion','Ses modules','Ses résultats'],['Supports / résumés','Gestion','Ses contenus','Publiés, sa filière']],[133,125,125,126])
y=prose(y,'Les restrictions combinent droits d’accès et contrôles métier. Les tests disponibles vérifient des scénarios précis ; ils ne constituent pas une garantie absolue de sécurité.')
y=heading(y,'Calcul des résultats')
y=prose(y,'Par défaut, la note finale est calculée à partir de 40 % de contrôle et 60 % d’examen. Cette pondération est configurable ; elle constitue une hypothèse du projet et non une règle officielle. Une absence non régularisée empêche le calcul de la finale.')
finish()
y=page(12,'Paramétrage Odoo','Modules standard')
y=table(y,[['Module','Utilité dans le projet'],['Contacts','Fiches liées aux étudiants et aux professeurs.'],['Calendrier','Événements associés aux évaluations et surveillances.'],['Employés','Fiches des professeurs et rattachement aux départements.'],['Portail','Accès étudiant aux informations et contenus publiés.']])
y=screenshot('22_std_calendar.png',y,'Figure 6 — Calendrier Odoo : événements liés aux évaluations.',220)
y=screenshot('23_std_hr_employes.png',y-8,'Figure 7 — Employés : représentation des professeurs.',200)
finish()
y=page(13,'Module scolaire personnalisé','Réalisation')
y=prose(y,'Le module ENSIASD Scolarité réunit les fonctions spécifiques absentes du paramétrage standard : référentiels scolaires, évaluations, notes, supports et résumés.')
y=cards(y,[('Scolarité','filières · modules · personnes'),('Évaluations','séances · contrôles · examens'),('Pédagogie','supports · résumés · portail')]);y=screenshot('02b_admin_filieres_kanban.png',y,'Figure 8 — Filières dans le module scolaire.',255)
y=screenshot('12_prof_support_publie.png',y-8,'Figure 9 — Support pédagogique et action de génération IA.',220)
finish()
y=page(14,'Espace administration','Parcours utilisateur')
y=prose(y,'Le tableau de bord donne une vue d’ensemble des données de démonstration. Les listes et calendriers permettent ensuite de consulter et gérer les domaines scolaires.')
y=screenshot('02_admin_dashboard.png',y,'Figure 10 — Tableau de bord administratif et indicateurs.',260)
y=screenshot('03_admin_etudiants.png',y-8,'Figure 11 — Liste des étudiants dans le back-office.',205)
y=cards(y-6,[('40','étudiants'),('10','professeurs'),('12','modules')])
finish()
y=page(15,'Espace professeur','Parcours utilisateur')
y=prose(y,'Le professeur retrouve son activité et intervient sur les données qui relèvent de ses modules. Il peut déposer un support puis préparer un résumé à publier.')
y=screenshot('10_prof_dashboard.png',y,'Figure 12 — Tableau de bord du professeur.',260)
y=screenshot('11_prof_notes.png',y-8,'Figure 13 — Consultation et saisie des notes.',215)
y=prose(y-4,'Le parcours pédagogique associe dépôt du PDF, génération en arrière-plan, vérification et publication. La note finale est calculée selon la pondération configurée.')
finish()
y=page(16,'Portail étudiant','Parcours utilisateur')
y=prose(y,'Le portail natif donne accès aux informations personnelles et aux ressources publiées pour la filière de l’étudiant.')
y=screenshot('15_etudiant_portail_my.png',y,'Figure 14 — Accueil du portail étudiant.',155)
y=screenshot('17_etudiant_notes.png',y-8,'Figure 15 — Consultation des résultats personnels.',175)
y=screenshot('19_etudiant_resume_ia.png',y-8,'Figure 16 — Consultation d’un résumé publié.',165)
finish()
y=page(17,'Fonctionnement de l’IA','De la source à la publication')
y=prose(y,'Le professeur dépose un PDF textuel et demande la génération. Le traitement s’exécute en arrière-plan ; le résultat est conservé dans Odoo puis relu avant publication.')
y=oldfig('05_sequence_generation_ia.png',y,'Figure 17 — Séquence de génération et de validation.',390)
y=table(y-10,[['Étape','Rôle'],['1 · Préparer','Extraire le texte et, si nécessaire, le segmenter.'],['2 · Générer','Transmettre le contenu de cours au service Gemini.'],['3 · Vérifier','Le professeur contrôle et peut corriger le résumé.'],['4 · Publier','Le portail expose le contenu autorisé aux étudiants.']])
y=prose(y,'Gemini a été retenu pour sa compatibilité avec l’interface d’appel existante et les délais observés sur les supports de démonstration. Ces mesures ne constituent pas une comparaison exhaustive de modèles.')
finish()
y=page(18,'Résultats de l’IA','Générations documentées')
y=cards(y,[('2,55 s','MGS-103 · UML'),('2,62 s','SDB-202 · bases de données'),('12,88 s','SDB-203 · ERP')])
y=screenshot('13_prof_resume_a_verifier.png',y,'Figure 18 — Résumé prêt à être vérifié.',210)
y=screenshot('14_prof_resume_publie.png',y-8,'Figure 19 — Résumé publié après vérification.',195)
y=prose(y-6,'Ces trois générations réelles ont utilisé le modèle configuré gemini-3.5-flash-lite. Les supports de démonstration tenaient chacun en un segment ; les PDF scannés ne sont pas pris en charge. Deux résumés dépassent en caractères le texte source.')
y=prose(y,'L’évaluation par agent relève une structure en cinq rubriques et une couverture des notions principales, mais aussi une concision insuffisante pour deux supports. Ces appréciations restent à confirmer par une validation pédagogique humaine ; les temps observés ne garantissent pas la disponibilité future du service.')
finish()
y=page(19,'Préparation et nettoyage','Migration des données')
y=prose(y,'Sept fichiers fictifs ont été profilés et nettoyés. Les lignes ambiguës ou invalides ont été rejetées et documentées avant l’importation.')
y=figure('04_migration.png',y,'Figure 20 — Volumes de la migration et décompte des notes.',300)
y=heading(y-8,'Exemples de contrôles')
y=table(y,[['Anomalie','Traitement'],['Matricule dupliqué','Rejet de la seconde occurrence.'],['Note hors de 0 à 20','Rejet de la ligne.'],['Référence inconnue','Rejet ou correction tracée selon le cas.'],['Formats hétérogènes','Normalisation des dates, coordonnées et codes.']])
y=heading(y,'Exemple vérifié dans le fichier source')
y=table(y,[['Notes.xlsx · ligne Excel 18','Valeur observée','Décision'],['E2026002 · MGS-103 · contrôle','25 / 20','Rejet au nettoyage']],[260,125,124])
y=prose(y,'Le journal de nettoyage indique la ligne de donnée 17 : son décompte exclut l’en-tête du classeur.')
finish()
y=page(20,'Importation et résultats','Migration des données')
y=cards(y,[('570','lignes après nettoyage'),('36','refus à l’import RG-18'),('534','lignes sources importées')])
y=prose(y,'Les 534 lignes importées regroupent les enregistrements des différentes catégories, dont 438 notes. Les notes finales sont calculées dans Odoo et ne sont pas comptées comme lignes sources importées.')
y=table(y,[['Données créées','Nombre'],['Filières / modules','2 / 12'],['Professeurs / étudiants','10 / 40'],['Séances / contrôles / examens','12 / 11 / 11'],['Notes importées / finales calculées','438 / 197']],[365,144])
y=screenshot('09_admin_notes.png',y,'Figure 21 — Notes consultables dans Odoo après import.',245)
y=prose(y-8,'Sur 240 couples étudiant-module attendus, 43 sont sans note finale. Les 23 cas ignorés lors du calcul sont un indicateur différent : ils ne représentent pas l’ensemble des 43 couples.')
y=prose(y,'Correspondance principale : les fichiers étudiants et professeurs alimentent leurs fiches scolaires ; les calendriers créent les évaluations ; les lignes de notes alimentent les notes de contrôle et d’examen. L’import utilise les règles de l’ORM Odoo.')
finish()
y=page(21,'Tests et recette','Vérification')
y=cards(y,[('38','tests rapportés'),('0','échec'),('0','erreur de test')])
y=prose(y,'Le journal de la base de test du 13 décembre 2026 rapporte 38 tests sans échec ni erreur. Il mentionne aussi un refus d’accès lors du nettoyage de fichiers temporaires ; ce message ne doit pas être confondu avec le résultat des tests.')
y=table(y,[['Scénario','Contrôle recherché'],['Notes et évaluations','Bornes, cohérence et conditions de saisie.'],['Planification','Détection de conflits de séance ou de surveillance.'],['Accès par rôle','Limitation aux données et contenus autorisés.'],['Résumé IA','États, génération différée et publication.']])
y=heading(y,'Extrait du journal de test')
box(43,y-77,509,77,HexColor('#f2f5f7'));p(55,y-10,'13/12/2026 20:53:08 · ensiasd_erp_test<br/><b>38 post-tests in 22.10s</b><br/><b>0 failed, 0 error(s) of 38 tests</b>',485,10,17); y-=95
y=screenshot('20_etudiant_sdbdia_isolation.png',y,'Figure 22 — Vue du portail SDBDIA ; restriction vérifiée par les tests.',145)
y=prose(y-6,'La recette pédagogique reste distincte des tests techniques : une personne doit juger la pertinence des résumés par rapport au cours.')
finish()
y=page(22,'Déploiement et changement','Proposition de mise en œuvre')
y=prose(y,'La solution est démontrée localement avec des données fictives. Un déploiement réel nécessiterait une validation de l’établissement, une reprise contrôlée et un environnement adapté.')
y=table(y,[['Étape proposée','Action'],['Préparer','Séparer les environnements, sécuriser la configuration et organiser les sauvegardes.'],['Reprendre','Figer les fichiers, traiter les rejets et rapprocher les totaux.'],['Recetter','Valider les parcours avec les utilisateurs et contrôler les résultats.'],['Piloter','Démarrer progressivement et suivre les difficultés.']])
y=heading(y,'Formation proposée')
y=table(y,[['Public','Format et contenu'],['Administration','2 × 2 h : référentiels, planning, évaluations et rejets.'],['Professeurs','1 h + questions : notes, dépôt, vérification et publication.'],['Étudiants','15 min : portail, résultats, supports et résumés.'],['Administrateur technique','1 jour : configuration, sauvegardes et exploitation.']])
y=prose(y,'La conduite du changement associe démonstrations, guides et point de contact pour résoudre les difficultés ; les durées sont des propositions, non des formations déjà réalisées.')
finish()
y=page(23,'Conclusion et livraison','Bilan du projet')
y=prose(y,'Le projet illustre une démarche complète d’intégration ERP : analyse du besoin, articulation entre standard Odoo et développement scolaire, reprise des données, tests et préparation au changement.')
y=cards(y,[('40','étudiants fictifs'),('635','notes en base'),('3','résumés documentés')])
y=prose(y,'La centralisation facilite la consultation et la cohérence des informations. La qualité des données, la validation des résumés et l’accompagnement des utilisateurs restent des conditions essentielles avant tout usage réel.')
y=heading(y,'Travail du trinôme')
y=table(y,[['Membre','Contribution'],['BELLAOUI BRAHIM','Cadrage, besoins, fichiers Excel, nettoyage et migration.'],['DAHKOUNE ZAKARIA','Architecture, module personnalisé Odoo et intégration de l’IA.'],['SANBOULI MOUNIR','Paramétrage Odoo, interfaces, tests, recette et conduite du changement.'],['Travail collectif','Validation fonctionnelle, documentation, rapport et soutenance.']])
y=heading(y,'Références et livrables')
y=bullets(y,['Sujet du module ERP : Projets.pdf, Pr. BASMA SAAD.','Code source, scripts de migration, documentation et guides : dossier du projet local.','Statistiques et rapports de migration du 13 décembre 2026 ; journal de tests et résultats IA.','Code source : <link href="https://github.com/zkr-c/ensiasd-erp-projet" color="#714B67">github.com/zkr-c/ensiasd-erp-projet</link> (dépôt privé : accès à partager).'])
finish();c.save()
if not COVER.exists(): raise FileNotFoundError('Couverture validée introuvable : '+str(COVER))
if OUT.exists():
 archive=D/'archive'/'v2'/'Rapport_23_pages_avant_refonte.pdf'; archive.parent.mkdir(parents=True,exist_ok=True)
 if not archive.exists(): shutil.copy2(OUT,archive)
cover=fitz.open(COVER); body=fitz.open(BODY); doc=fitz.open();doc.insert_pdf(cover,from_page=0,to_page=0);doc.insert_pdf(body);doc.save(OUT,garbage=4,deflate=True);doc.close();body.close();cover.close()
print('Rapport produit :',OUT)
