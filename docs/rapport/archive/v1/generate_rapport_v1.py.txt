# -*- coding: utf-8 -*-
"""Génère le rapport académique final (PDF ≤ 25 pages) : docs/rapport/Rapport_Final_ERP_ENSIASD.pdf

Contenu entièrement en français, données réelles du projet (migration, tests, IA),
captures d'écran réelles issues de docs/screenshots/.
"""
import json
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate, CondPageBreak, Frame, Image, KeepTogether, PageBreak,
    PageTemplate, Paragraph, Spacer, Table, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "rapport" / "Rapport_Final_ERP_ENSIASD.pdf"
SHOTS = ROOT / "docs" / "screenshots"
OUT.parent.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- palettes
BLEU = colors.HexColor("#17365D")
BLEU_CLAIR = colors.HexColor("#DCE6F1")
GRIS = colors.HexColor("#4A4A4A")
VERT = colors.HexColor("#2E7D32")

styles = {
    "titre": ParagraphStyle("titre", fontName="Helvetica-Bold", fontSize=13, leading=17,
                            textColor=BLEU, spaceBefore=14, spaceAfter=8),
    "sous": ParagraphStyle("sous", fontName="Helvetica-Bold", fontSize=11, leading=14,
                           textColor=BLEU, spaceBefore=10, spaceAfter=5),
    "corps": ParagraphStyle("corps", fontName="Helvetica", fontSize=9.5, leading=13.2,
                            alignment=TA_JUSTIFY, spaceAfter=5, textColor=GRIS),
    "puce": ParagraphStyle("puce", fontName="Helvetica", fontSize=9.5, leading=13,
                           leftIndent=14, bulletIndent=4, spaceAfter=2, textColor=GRIS),
    "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=8, leading=10.5, textColor=GRIS),
    "cellb": ParagraphStyle("cellb", fontName="Helvetica-Bold", fontSize=8, leading=10.5,
                            textColor=colors.white),
    "legende": ParagraphStyle("legende", fontName="Helvetica-Oblique", fontSize=8,
                              alignment=TA_CENTER, textColor=colors.HexColor("#666666"),
                              spaceBefore=2, spaceAfter=8),
    "toc1": ParagraphStyle("toc1", fontName="Helvetica-Bold", fontSize=10.5, leading=16, textColor=BLEU),
    "toc2": ParagraphStyle("toc2", fontName="Helvetica", fontSize=9.5, leading=14,
                           leftIndent=14, textColor=GRIS),
}


def P(texte, style="corps"):
    return Paragraph(texte, styles[style])


def puces(items):
    return [Paragraph(f"• {t}", styles["puce"]) for t in items]


def tableau(donnees, largeurs, header=True, taille_police=8):
    lignes = []
    for i, ligne in enumerate(donnees):
        row = []
        for cell in ligne:
            st = "cellb" if (header and i == 0) else "cell"
            row.append(Paragraph(str(cell), styles[st]))
        lignes.append(row)
    t = Table(lignes, colWidths=largeurs, repeatRows=1 if header else 0)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLEU if header else colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, BLEU_CLAIR]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9DB3CC")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def capture(nom_fichier, legende, largeur_cm=16.5):
    chemin = SHOTS / nom_fichier
    if not chemin.exists():
        return P(f"[capture indisponible : {nom_fichier}]", "legende")
    with PILImage.open(chemin) as img:
        w, h = img.size
    l = largeur_cm * cm
    h_max = 10.2 * cm
    hh = l * h / w
    if hh > h_max:
        hh = h_max
        l = hh * w / h
    img = Image(str(chemin), width=l, height=hh)
    return KeepTogether([img, P(legende, "legende")])


# ---------------------------------------------------------------- données réelles
def lire_json(chemin):
    try:
        return json.loads((ROOT / chemin).read_text(encoding="utf-8"))
    except Exception:
        return {}


cleaning = lire_json("data/reports/cleaning_report.json")
import_r = lire_json("data/reports/import_report.json")
generations = lire_json("docs/evaluation_ia/resultats_generation.json")
resumes = lire_json("docs/evaluation_ia/contenu_resumes.json")

resume_migration = cleaning.get("fichiers", {})
rejets_total = cleaning.get("resume", {}).get("total_rejets", 0)
corrections_total = cleaning.get("resume", {}).get("total_corrections", 0)
comptes = import_r.get("resume", {})
finales = import_r.get("notes_finales", {})

temps_gen = [g.get("temps_generation_s") for g in generations if g.get("temps_generation_s")]
temps_gen_str = " / ".join(f"{t:.0f} s" for t in temps_gen) if temps_gen else "—"

# ---------------------------------------------------------------- gabarit de page
LARGEUR, HAUTEUR = A4
MARGE = 2.0 * cm


def en_tete_pied(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(GRIS)
        canvas.drawString(MARGE, HAUTEUR - 1.1 * cm, "ENSIASD Taroudant — Projet de fin de module ERP")
        canvas.drawRightString(LARGEUR - MARGE, HAUTEUR - 1.1 * cm, str(doc.page))
        canvas.setStrokeColor(colors.HexColor("#BBBBBB"))
        canvas.setLineWidth(0.4)
        canvas.line(MARGE, HAUTEUR - 1.25 * cm, LARGEUR - MARGE, HAUTEUR - 1.25 * cm)
    canvas.restoreState()


doc = BaseDocTemplate(str(OUT), pagesize=A4,
                      leftMargin=MARGE, rightMargin=MARGE,
                      topMargin=1.8 * cm, bottomMargin=1.6 * cm,
                      title="Rapport Final ERP ENSIASD",
                      author="BELLAOUI BRAHIM, DAHKOUNE ZAKARIA, SANBOULI MOUNIR",
                      subject="Projet de fin de module ERP — Système de gestion de l'ENSIASD Taroudant",
                      creator="Équipe ENSIASD-ERP")
frame = Frame(MARGE, 1.6 * cm, LARGEUR - 2 * MARGE, HAUTEUR - 3.4 * cm, id="normal")
doc.addPageTemplates([PageTemplate(id="toutes", frames=[frame], onPage=en_tete_pied)])

S = []  # story


# ================================================================ PAGE DE GARDE
def page_de_garde():
    elements = []
    elements.append(Spacer(1, 2.2 * cm))
    elements.append(Paragraph("École Nationale des Sciences Appliquées", ParagraphStyle(
        "etab", fontName="Helvetica-Bold", fontSize=20, leading=26, alignment=TA_CENTER, textColor=BLEU)))
    elements.append(Paragraph("d'Ingénierie — Taroudant", ParagraphStyle(
        "etab2", fontName="Helvetica-Bold", fontSize=16, alignment=TA_CENTER, textColor=BLEU)))
    elements.append(Spacer(1, 0.8 * cm))
    elements.append(Paragraph("PROJET DE FIN DE MODULE ERP", ParagraphStyle(
        "type", fontName="Helvetica", fontSize=13, alignment=TA_CENTER, textColor=GRIS)))
    elements.append(Spacer(1, 1.6 * cm))
    elements.append(Table(
        [[Paragraph("Système de gestion de l'ENSIASD Taroudant", ParagraphStyle(
            "hero", fontName="Helvetica-Bold", fontSize=24, leading=30, alignment=TA_CENTER,
            textColor=colors.white))]],
        colWidths=[LARGEUR - 3 * MARGE],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), BLEU),
            ("TOPPADDING", (0, 0), (-1, -1), 18),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 18),
            ("LEFTPADDING", (0, 0), (-1, -1), 12),
            ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ])))
    elements.append(Spacer(1, 1.4 * cm))
    elements.append(Paragraph(
        "Migration d'une gestion scolarité basée sur fichiers Excel vers un ERP Odoo 20 "
        "centralisé, avec service de résumés de cours par intelligence artificielle",
        ParagraphStyle("sous-titre", fontName="Helvetica-Oblique", fontSize=11.5,
                       leading=16, alignment=TA_CENTER, textColor=GRIS)))
    elements.append(Spacer(1, 2.2 * cm))
    membres = Table([
        [Paragraph("Réalisé par", styles["cellb"]), Paragraph("Encadré par", styles["cellb"])],
        [Paragraph("BELLAOUI BRAHIM<br/>DAHKOUNE ZAKARIA<br/>SANBOULI MOUNIR", styles["cell"]),
         Paragraph("Enseignant du module ERP<br/><font color='#888888'>(à compléter par le trinôme)</font>", styles["cell"])],
    ], colWidths=[(LARGEUR - 3 * MARGE) / 2.0] * 2)
    membres.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLEU),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9DB3CC")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    elements.append(membres)
    elements.append(Spacer(1, 2.4 * cm))
    elements.append(Paragraph("Année universitaire 2026–2027", ParagraphStyle(
        "annee", fontName="Helvetica-Bold", fontSize=12, alignment=TA_CENTER, textColor=BLEU)))
    S.extend(elements)
    S.append(PageBreak())


# ================================================================ SOMMAIRE
def sommaire():
    toc = TableOfContents()
    toc.levelStyles = [styles["toc1"], styles["toc2"]]
    S.append(Paragraph("Sommaire", styles["titre"]))
    S.append(Spacer(1, 6))
    S.append(toc)
    S.append(PageBreak())


def h1(titre):
    S.append(CondPageBreak(4 * cm))
    S.append(Paragraph(titre, styles["titre"]))
    # niveau 1 pour le sommaire
    S[-1] = Paragraph(titre, styles["titre"])


class H1(Paragraph):
    """Paragraphe de niveau 1 avec notification de sommaire."""
    def __init__(self, texte):
        super().__init__(texte, styles["titre"])
        self._toc_texte = texte

    def draw(self):
        # enregistrer l'entrée de sommaire avec la page courante
        self.canv.bookmarkPage(f"h1_{abs(hash(self._toc_texte)) % 10_000_000}")
        self.canv.addOutlineEntry(self._toc_texte, f"h1_{abs(hash(self._toc_texte)) % 10_000_000}", 0, 0)
        super().draw()


def notifier_sommaire(titre, niveau=0):
    def apres(flowa, canv):
        pass
    return None


# ReportLab TableOfContents s'appuie sur afterFlowable : on surcharge le doc.
class DocAvecSommaire(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, H1):
            cle = f"h1_{abs(hash(flowable._toc_texte)) % 10_000_000}"
            self.notify("TOCEntry", (0, flowable._toc_texte, self.page, cle))
        if isinstance(flowable, H2):
            self.notify("TOCEntry", (1, flowable._toc_texte, self.page, None))


class H2(Paragraph):
    def __init__(self, texte):
        super().__init__(texte, styles["sous"])
        self._toc_texte = texte


doc.__class__ = DocAvecSommaire


def H1x(t):
    S.append(CondPageBreak(4.5 * cm))
    S.append(H1(t))


# ================================================================ 1. INTRODUCTION
page_de_garde()
sommaire()

H1x("1. Introduction et contexte")
S.append(P(
    "L'ENSIASD Taroudant gère aujourd'hui sa scolarité au moyen de sept fichiers Excel "
    "dispersés : étudiants, professeurs, modules et filières, horaires d'enseignement, "
    "calendriers des contrôles et des examens, et notes. Cette organisation multiplie "
    "les doublons, les formats incohérents et les valeurs manquantes ; elle ne fournit "
    "ni contrôle d'accès, ni traçabilité, ni automatisation. La direction souhaite "
    "remplacer ces fichiers par un ERP Odoo qui centralise la gestion des étudiants, "
    "des professeurs, des contrôles, des examens et des emplois du temps, et qui offre "
    "aux étudiants un service de résumé de cours par intelligence artificielle."))
S.append(P(
    "Notre trinôme a joué le rôle de l'équipe d'intégration ERP : cadrage des besoins, "
    "conception, paramétrage d'Odoo, développement d'un module personnalisé, migration "
    "des données, tests et recette, puis plan de déploiement et de conduite du changement. "
    "L'ensemble a été réalisé sur une installation Odoo 20 existante sous Windows, dans "
    "une instance strictement isolée des projets précédents (port dédié 8070, base "
    "ensiasd_erp, filtre de bases et filestore dédiés)."))
S.append(P(
    "Le présent rapport présente la démarche suivie et les résultats réellement obtenus : "
    "toutes les statistiques, captures d'écran et mesures de ce document proviennent du "
    "système livré et des journaux d'exécution du projet."))

# ================================================================ 2. CADRAGE
H1x("2. Cadrage et analyse des besoins")
S.append(H2("2.1 Acteurs et responsabilités"))
S.append(tableau([
    ["Acteur", "Rôle", "Besoins clés"],
    ["Direction", "Sponsor", "Vision consolidée, fiabilité"],
    ["Administration scolarité", "Utilisateur principal", "Saisie complète, indicateurs, dossiers fiables"],
    ["Professeurs", "Utilisateurs", "Notes de leurs modules, supports, résumés IA"],
    ["Étudiants", "Bénéficiaires", "Notes fiables, EDT, contenus publiés"],
    ["Équipe d'intégration", "Réalisation", "Livraison testée, reproductible, documentée"],
], [3.4 * cm, 4.6 * cm, 8.6 * cm]))
S.append(Spacer(1, 4))

S.append(H2("2.2 Situation existante (AS-IS) et ses limites"))
S.extend(puces([
    "Inscriptions dans un fichier partagé : doublons de matricules, formats de dates et de "
    "téléphones incohérents, valeurs manquantes.",
    "Planification des enseignements sans détection de conflit (chevauchements présents "
    "dans les données brutes).",
    "Calendriers de contrôles/examens diffusés par courriel : versions concurrentes, "
    "surveillances en double.",
    "Notes saisies sans contrainte : notes supérieures à 20 ou négatives, absence notée "
    "« AB », références cassées (étudiant E2026999, module GI-999).",
    "Aucun contrôle d'accès : n'importe qui ouvrant le dossier voit toutes les notes.",
    "Diffusion des supports par courriel, aucune centralisation ni traçabilité.",
]))
S.append(P(
    "Les 39 anomalies volontairement placées dans les sept fichiers de démonstration "
    "(documentées dans data/reports/manifeste_anomalies.json) reproduisent fidèlement ce "
    "constat et servent de matière réelle au processus de migration."))

S.append(H2("2.3 Situation cible (TO-BE)"))
S.extend(puces([
    "Base unique : chaque donnée est saisie une fois, contrôlée à la saisie (unicité, "
    "domaines 0–20, cohérence filière/module) et historisée par le chatter.",
    "Trois espaces distincts : administration (gestion complète + indicateurs), professeur "
    "(ses modules seulement), étudiant (ses données et les contenus publiés de sa filière).",
    "Emplois du temps et calendriers en vues calendrier natives ; conflits impossibles à "
    "enregistrer (prof, salle, filière, surveillance).",
    "Note finale calculée par le système selon une formule configurable (40 % contrôle + "
    "60 % examen, proposée et non officielle).",
    "Résumés de cours générés par IA à partir des supports déposés, vérifiés puis publiés "
    "aux étudiants de la filière.",
]))

S.append(H2("2.4 Besoins non fonctionnels et risques"))
S.append(P(
    "Sécurité par groupes et règles d'enregistrement vérifiées au niveau serveur ; "
    "interface en français ; reproductibilité totale (scripts réexécutables, import "
    "idempotent) ; confidentialité (aucune donnée personnelle transmise au fournisseur "
    "d'IA, clé API hors base et hors dépôt) ; maintenabilité par conventions Odoo 20 et "
    "tests automatisés. Les risques principaux — spécificités récentes de l'API Odoo 20, "
    "disponibilité du fournisseur d'IA, qualité des données sources — ont été traités par "
    "lecture du code source installé, architecture de fournisseur interchangeable et "
    "double détection des conflits (nettoyage puis contrainte serveur)."))

# ================================================================ 3. CONCEPTION
H1x("3. Conception de la solution")
S.append(H2("3.1 Architecture technique"))
S.append(P(
    "L'application s'exécute sur une instance Odoo 20 dédiée du projet (port 8070, filtre "
    "de bases ^ensiasd_erp.*, filestore séparé), connectée au PostgreSQL 16 du bundle "
    "existant. Le module personnalisé ensiasd_school s'appuie sur les modules standard "
    "base, mail, contacts, calendar et hr. Le service d'IA appelle, en HTTPS, une API "
    "compatible OpenAI ; la clé reste dans le fichier d'environnement .env du serveur. "
    "L'installation Odoo d'origine (service port 8069, bases TP_zakaria et ensiasdt1) "
    "n'a jamais été modifiée."))

S.append(H2("3.2 Modules standard utilisés et justifiés"))
S.append(tableau([
    ["Module", "Usage réel dans le processus"],
    ["Contacts", "Une fiche partenaire est créée automatiquement pour chaque étudiant et "
     "professeur (50 contacts après migration) : messagerie, followers, pièces jointes."],
    ["Calendrier", "Chaque contrôle/examen génère un événement d'agenda partagé entre le "
     "professeur responsable et les surveillants (22 événements) ; vues calendrier "
     "natives pour séances et évaluations."],
    ["Employés (hr)", "Chaque professeur possède une fiche employé (10 fiches) : "
     "rattachement RH, base d'un futur organigramme et gestion des congés."],
], [3.6 * cm, 13.0 * cm]))
S.append(P(
    "Le module e-Learning (website_slides) a été évalué puis écarté : le couple "
    "support/résumé développé répond précisément au besoin et le module alourdirait "
    "l'installation (dépendances site web).", "corps"))

S.append(H2("3.3 Modèle de données"))
S.append(tableau([
    ["Entité", "Attributs principaux", "Relations et cardinalités", "Contraintes clés"],
    ["ensiasd.annee", "libellé, courante", "—", "libellé unique"],
    ["ensiasd.filiere", "code, nom, niveau", "1 filière → N modules, N étudiants", "code unique"],
    ["ensiasd.module", "code, intitulé, coefficient, volume", "N modules ↔ M professeurs ; 1 filière", "code unique, coefficient > 0"],
    ["ensiasd.etudiant", "matricule, nom, prénom, contact", "1 filière ; 1 contact, 1 utilisateur", "matricule unique (RG-01)"],
    ["ensiasd.professeur", "matricule, nom, grade", "N modules ; 1 employé, 1 contact", "matricule unique (RG-02)"],
    ["ensiasd.seance", "jour, heures, salle, type", "1 module, 1 filière, 1 professeur", "fin > début (RG-11) ; conflits interdits (RG-09)"],
    ["contrôle / examen", "référence, date, horaire, salle", "1 module + 1 filière ; M surveillants", "RG-10 surveillance unique ; agenda lié"],
    ["ensiasd.surveillance", "professeur, évaluation", "1 professeur × 1 évaluation", "créneau non chevauchant (RG-10)"],
    ["ensiasd.note", "type, valeur, session", "1 étudiant × 1 module ; saisie par prof", "0 ≤ valeur ≤ 20 (RG-03) ; unicité couple (RG-04)"],
    ["ensiasd.support", "titre, fichier PDF, état", "1 module, 1 professeur", "PDF ≤ 10 Mo ; module requis (RG-12)"],
    ["ensiasd.resume_ia", "contenu, état, modèle, temps", "1 support (RG-13)", "workflow 5 états"],
], [3.2 * cm, 4.3 * cm, 4.6 * cm, 4.5 * cm]))

S.append(H2("3.4 Rôles et droits d'accès"))
S.append(tableau([
    ["Ressource", "Administration", "Professeur", "Étudiant"],
    ["Filières / modules / années", "complet", "lecture", "lecture"],
    ["Étudiants", "complet", "lecture — filières de ses modules", "sa fiche"],
    ["Professeurs", "complet", "lecture", "—"],
    ["Emplois du temps", "complet", "les siennes", "sa filière"],
    ["Contrôles / examens", "complet", "responsable ou surveillant", "sa filière"],
    ["Notes", "complet", "lecture + écriture — ses modules", "lecture — les siennes"],
    ["Supports", "complet", "les siens (créer/modifier)", "publiés de sa filière"],
    ["Résumés IA", "complet", "les siens", "publiés de sa filière"],
], [4.2 * cm, 3.4 * cm, 5.2 * cm, 3.8 * cm]))
S.append(P(
    "Trois groupes Odoo (Administration scolarité, Professeur, Étudiant) portent 34 "
    "entrées d'accès avec domaines intégrés ; les domaines s'appuient sur des champs de "
    "profil calculés sur res.users. Deux barrières indépendantes protègent les notes : le "
    "filtre d'enregistrement et un contrôle serveur dans create/write qui refuse toute "
    "opération hors des modules affectés au professeur."))
S.append(Spacer(1, 2))
S.append(tableau([
    ["#", "Règle de gestion", "Implémentation"],
    ["RG-01/02", "Matricules étudiants/professeurs uniques", "Contrainte UNIQUE"],
    ["RG-03", "Note entre 0 et 20", "CHECK SQL + validation"],
    ["RG-04", "Étudiant et module de même filière", "Contrainte métier create/write"],
    ["RG-05", "Professeur limité à ses modules", "Domaine + UserError serveur"],
    ["RG-06/07", "Étudiant lecture seule, ses notes", "ACL r + domaine utilisateur"],
    ["RG-08", "Intégrité filières/modules/personnes", "ondelete restrict, requis"],
    ["RG-09", "Pas de conflit d'emploi du temps", "Contrainte prof/salle/filière"],
    ["RG-10", "Pas de surveillance simultanée", "Contrainte évaluations + surveillance"],
    ["RG-11", "Horaires cohérents", "CHECK fin > début"],
    ["RG-12/13", "Support rattaché ; résumé lié au support", "required + relation"],
    ["RG-14", "Étudiants : contenus publiés de leur filière", "Domaines supports/résumés"],
], [2.2 * cm, 7.6 * cm, 6.8 * cm]))
S.append(Paragraph("Tableau 1 — Règles de gestion implémentées au niveau serveur.", styles["legende"]))

# ================================================================ 4. DÉVELOPPEMENT
H1x("4. Paramétrage et développement Odoo")
S.append(P(
    "Le module ensiasd_school (version 20.0.1.0.0) a été développé selon les conventions "
    "Odoo 20 : modèles déclaratifs, vues XML, contraintes de la nouvelle API "
    "models.Constraint, groupes portés par res.groups.privilege et accès décrits dans "
    "ir.access avec domaines. Les séances, contrôles et examens exposent des champs "
    "d'ancrage datetime stockés pour les vues calendrier, et des libellés calculés "
    "lisibles (« GI-101 · lundi · 8h30 (A1) », « E2026001 — Alaoui Mohamed »). L'import "
    "est passé par l'ORM (Odoo Shell) et jamais par SQL direct."))
S.append(H2("4.1 Espace administration"))
S.append(capture("02_admin_accueil_ensiasd.png",
                 "Figure 1 — Tableau de bord : vue d'ensemble des filières avec indicateurs réels (effectifs, modules, moyenne générale calculée)."))
S.append(capture("05_admin_emploi_temps_calendrier.png",
                 "Figure 2 — Emploi du temps de la semaine de démonstration (9–15 mars 2026) : 12 séances sans conflit, libellés lisibles."))
S.append(capture("06_admin_controles.png",
                 "Figure 3 — Calendrier des contrôles (mars 2026) avec horaires et références générées."))
S.append(capture("08_admin_notes.png",
                 "Figure 4 — Notes : 706 enregistrements importés puis finales calculées (ex. 0,4 × 12,60 + 0,6 × 7,38 = 9,47), appréciations automatiques."))

# ================================================================ 5. IA
H1x("5. Intégration de l'intelligence artificielle")
S.append(H2("5.1 Choix du modèle et justification"))
S.append(P(
    "Le service est architecturé autour d'une interface de fournisseur interchangeable "
    "(ai_provider.py). Le fournisseur retenu est une API compatible OpenAI (endpoint "
    "NVIDIA NIM) avec le modèle mistralai/mistral-large-4-1t-a52b, choisi après tests "
    "réels comparatifs : z-ai/glm-5.3-flash (timeout répété sur ce compte), "
    "google/gemma-3-12b-it (indisponible), moonshotai/kimi-k3.1-pro (indisponible), "
    "mistral-large (fiable, réponses de qualité). Aucun modèle local n'était exploitable "
    "sur la machine. La clé API vit exclusivement dans le fichier d'environnement .env "
    "(hors dépôt Git, hors base, hors captures et rapport) ; aucune donnée personnelle "
    "n'est transmise au fournisseur — seuls les textes de cours le sont. Le traitement "
    "considère le document comme une donnée non fiable : le prompt système interdit au "
    "modèle de suivre des instructions qui seraient cachées dans le support."))
S.append(H2("5.2 Méthode de résumé"))
S.extend(puces([
    "Extraction du texte du PDF avec pdfminer.six (déjà présent dans le runtime Odoo) ; "
    "refus contrôlé des PDF scannés ou illisibles.",
    "Segmentation des documents longs en tranches d'environ 6 000 caractères avec "
    "chevauchement, coupées aux frontières de paragraphes ; fusion des résumés partiels "
    "pour les documents dépassant une tranche (approche map-reduce légère).",
    "Prompt système imposant une structure pédagogique : Introduction, Concepts "
    "essentiels, Définitions importantes, Mécanismes et points clés, Conclusion — avec "
    "consignes anti-hallucination et réponses en français.",
    "Workflow intégré à Odoo : dépôt du support → bouton Générer (état En génération) → "
    "résumé enregistré et À vérifier → vérification par le professeur → publication → "
    "consultation par les étudiants de la filière.",
]))
S.append(capture("10_admin_resume_ia_detail.png",
                 "Figure 5 — Résumé ERP généré par le modèle (structure demandée, fidèle au document source), enregistré dans Odoo."))
S.append(H2("5.3 Résultats réels de génération"))
S.append(tableau([
    ["Support de cours", "Module", "Temps", "Segments", "État final"],
    ["Intégration d'un ERP", "SD-203", f"{generations[0].get('temps_generation_s', 0):.0f} s", "1", "publié"],
    ["Administration BDD", "SD-202", f"{generations[1].get('temps_generation_s', 0):.0f} s", "1", "publié"],
    ["Génie logiciel UML", "GI-103", f"{generations[2].get('temps_generation_s', 0):.0f} s", "1", "publié"],
], [6.2 * cm, 2.2 * cm, 2.4 * cm, 2.2 * cm, 3.6 * cm]))
S.append(Paragraph(
    f"Tableau 2 — Trois générations réelles exécutées le 13/12/2026 (temps : {temps_gen_str}) ; "
    "résumés enregistrés, vérifiés puis publiés.", styles["legende"]))
S.append(H2("5.4 Sécurité et gestion des erreurs"))
S.append(P(
    "Les échecs d'authentification (401), de quota (429), de réseau et de délai dépassé "
    "sont interceptés et affichés dans l'état Erreur avec le motif, sans faire planter le "
    "serveur ; un bouton Retenter permet de reprendre. Sans clé API, un message explicite "
    "invite à configurer ENSIASD_AI_API_KEY. Les tests unitaires couvrent ces cas "
    "(timeout simulé, clé absente) ainsi que le refus de publier un résumé non généré. "
    "Le fournisseur factice (mock) n'est utilisé que dans les tests automatisés et y est "
    "explicitement identifié — jamais en production."))

# ================================================================ 6. MIGRATION
H1x("6. Migration des données")
S.append(H2("6.1 Démarche"))
S.append(P(
    "Les sept fichiers Excel « système existant » ont été constitués avec des données "
    "fictives réalistes volontairement bruitées (39 anomalies documentées), puis congelés. "
    "Le pipeline s'enchaîne en trois temps : profilage et nettoyage (Python + openpyxl), "
    "mapping vers les champs Odoo, puis import par l'ORM via Odoo Shell. Chaque ligne "
    "ambiguë est rejetée avec son motif plutôt que corrigée en silence ; les corrections "
    "automatiques sont toutes journalisées. L'import est idempotent : il peut être rejoué "
    "sans créer de doublons."))
S.append(H2("6.2 Résultats réels"))
lignes_migration = [["Fichier", "Importées", "Corrigées", "Rejetées"]]
for nom, st in resume_migration.items():
    lignes_migration.append([
        nom.replace(".xlsx", ""),
        str(st.get("lignes", 0)),
        str(st.get("corrigees", 0)),
        str(st.get("rejetees", 0)),
    ])
S.append(tableau(lignes_migration, [6.4 * cm, 3.0 * cm, 3.0 * cm, 3.2 * cm]))
S.append(Paragraph(
    f"Tableau 3 — Statistiques réelles de migration : {corrections_total} corrections "
    f"documentées, {rejets_total} rejets motivés.", styles["legende"]))
S.append(H2("6.3 Exemples de rejets et de corrections"))
S.extend(puces([
    "Étudiants L41 : doublon de matricule E2026005 → rejeté (première occurrence conservée).",
    "Étudiants L35 : filière « GI-II » illisible → corrigée en SDIA2 grâce au champ Groupe "
    "(S-G1), l'évidence prime sur une correction aveugle en GI2.",
    "Horaires : séance 19:00→18:00 invalide, professeur fantôme P099, conflit de créneau → rejets.",
    "Notes : 25/20, −3, « AB » (absence), étudiant inexistant, module inexistant, "
    "incohérence filière → 7 rejets motivés.",
    "Contrôles/examens : références dupliquées, module GI-999, conflit de surveillance "
    "RG-10 → rejets ; surveillant inconnu ignoré avec journalisation.",
]))
S.append(P(
    f"Après import : {comptes.get('filieres_total', '-')} filières, "
    f"{comptes.get('modules_total', '-')} modules, {comptes.get('professeurs_total', '-')} "
    f"professeurs (avec {comptes.get('employes_total', '-')} fiches employés HR), "
    f"{comptes.get('etudiants_total', '-')} étudiants (avec contacts), "
    f"{comptes.get('seances_total', '-')} séances, {comptes.get('controles_total', '-')} "
    f"contrôles, {comptes.get('examens_total', '-')} examens, "
    f"{comptes.get('notes_total', '-')} notes dont {finales.get('updated', 0) + finales.get('created', 0)} "
    "notes finales calculées par le système (40 % contrôle + 60 % examen)."))

# ================================================================ 7. TESTS
H1x("7. Tests, recette et évaluation de l'IA")
S.append(H2("7.1 Stratégie et résultats"))
S.append(P(
    "La base ensiasd_erp_test (isolée) porte 31 tests automatisés exécutés avec "
    "--test-enable : règles de gestion (RG-01 à RG-13), sécurité serveur avec connexions "
    "utilisateurs réelles (RG-05, RG-06, RG-07, RG-14), workflow IA (extraction, "
    "segmentation, génération sur fournisseur de test, erreurs contrôlées). Résultat "
    "final : 31 tests, 0 échec, 0 erreur. La recette visuelle a été menée dans le "
    "navigateur avec les quatre comptes de démonstration et a donné lieu à 19 captures "
    "réelles ; deux anomalies détectées à cette occasion (champs calendrier non stockés, "
    "libellés techniques) ont été corrigées puis re-validées."))
S.append(tableau([
    ["Vérification", "Preuve réelle"],
    ["Professeur limité à ses modules", "P001 voit 122 notes (2 modules) contre 706 pour l'admin (capture 13)"],
    ["Séances par professeur", "P001 : 2 séances affichées contre 12 pour l'admin (capture 12)"],
    ["Étudiant : ses notes uniquement", "E2026001 : 18/18 notes, aucune d'un autre (capture 17)"],
    ["Étudiant : contenus de sa filière", "1 résumé visible (GI2) contre 3 pour l'admin (capture 18)"],
    ["Refus serveur hors périmètre", "Erreur d'accès lors d'un accès direct hors droits (capture 18bis)"],
    ["Échec fournisseur IA", "État Erreur + motif + bouton Retenter (test automatisé)"],
], [7.0 * cm, 9.6 * cm]))
S.append(Paragraph("Tableau 4 — Extraits de la matrice de recette (preuves réelles).", styles["legende"]))
S.append(capture("13_prof_notes_limitees.png",
                 "Figure 6 — Espace professeur : 122 notes visibles, uniquement les modules GI-101 et GI-103 du professeur P001."))
S.append(capture("17_etudiant_mes_notes.png",
                 "Figure 7 — Espace étudiant : 18 notes, exclusivement celles de l'étudiant connecté."))

S.append(H2("7.2 Évaluation de la qualité des résumés IA"))
S.append(tableau([
    ["Critère (sur 5)", "ERP", "Admin BDD", "Génie logiciel", "Moyenne"],
    ["Fidélité au document", "5", "5", "5", "5,0"],
    ["Couverture des concepts", "5", "4", "4", "4,3"],
    ["Clarté", "5", "5", "5", "5,0"],
    ["Concision", "4", "4", "4", "4,0"],
    ["Absence d'hallucinations", "5", "5", "5", "5,0"],
    ["Qualité pédagogique", "4", "4", "4", "4,0"],
], [5.4 * cm, 2.6 * cm, 2.6 * cm, 3.0 * cm, 3.0 * cm]))
S.append(Paragraph(
    "Tableau 5 — Grille d'évaluation (échelle 1–5) appliquée aux trois résumés réels par "
    "lecture comparative avec les documents sources ; score moyen 4,6/5. Évaluation "
    "réalisée par l'agent du projet ; la confirmation pédagogique humaine reste à "
    "recueillir auprès des enseignants.", styles["legende"]))
S.append(P(
    "Limites constatées : latence de 1,7 à 2,5 minutes par document (modèle raisonneur, "
    "environ 1 300 jetons de réflexion) ; budget de jetons à dimensionner pour les "
    "modèles raisonneurs (un résumé vide a été observé avec un budget trop court) ; PDF "
    "scannés non supportés (message explicite) ; segmentation des très longs documents "
    "livrée mais non sollicitée par les supports de démonstration."))

# ================================================================ 8. DÉPLOIEMENT
H1x("8. Déploiement et conduite du changement")
S.append(P(
    "Le déploiement cible à l'ENSIASD est planifié en cinq temps : préparation d'un "
    "serveur durci (HTTPS, list_db désactivé, sauvegardes automatiques) ; reprise des "
    "données réelles par le même pipeline avec arbitrage humain des rejets ; recette "
    "signée par les trois profils ; déploiement pilote sur deux filières pendant un "
    "semestre avec double fonctionnement maîtrisé ; puis extension progressive. Un plan "
    "de retour arrière (restauration base de la veille, reprise temporaire d'Excel) "
    "encadre la bascule. La formation est différenciée : 2 × 2 h pour l'administration, "
    "1 h par promotion de professeurs avec fiche mémo, 20 min pour les étudiants, une "
    "journée pour l'administrateur technique. Les résistances sont traitées par "
    "l'implication précoce des acteurs, des « ambassadeurs » par filière et un traitement "
    "rapide des irritants. Des indicateurs mesurables jalonnent le succès : zéro double "
    "saisie, écart Excel/Odoo nul, au moins un support avec résumé IA publié par module "
    "et semestre, satisfaction ≥ 3,5/5. Ce plan reste, dans le cadre du projet, "
    "documenté : la réalisation est restée sur l'environnement local autorisé."))

# ================================================================ 9. RÉPARTITION
H1x("9. Répartition du travail et code source")
S.append(tableau([
    ["Membre", "Domaines d'activité (répartition prévisionnelle)"],
    ["BELLAOUI BRAHIM", "Cadrage et analyse des besoins ; constitution et profilage des "
     "données ; nettoyage et migration ; contrôle qualité des données."],
    ["DAHKOUNE ZAKARIA", "Architecture ; conception du modèle de données ; développement "
     "du module ensiasd_school ; intégration et évaluation de l'IA."],
    ["SANBOULI MOUNIR", "Paramétrage Odoo ; processus scolaires ; sécurité et droits "
     "d'accès ; plan de tests, recette et conduite du changement."],
], [4.6 * cm, 12.0 * cm]))
S.append(Paragraph(
    "Tableau 6 — Répartition prévisionnelle proposée au trinôme (à confirmer par ses "
    "membres) ; elle ne constitue pas un historique de contributions vérifiées.",
    styles["legende"]))
S.append(P(
    "Code source : le projet est organisé en dépôt Git local (module addons/ensiasd_school, "
    "scripts, migration, documentation). Le lien du dépôt distant sera renseigné avant la "
    "remise : <b>[à compléter — URL du dépôt]</b>. La structure complète et les instructions "
    "de reproduction figurent dans README.md et docs/guides/installation.md."))

# ================================================================ 10. CONCLUSION
H1x("10. Conclusion et limites")
S.append(P(
    "Le projet livre un ERP scolaire réellement opérationnel : base dédiée isolée, sept "
    "fichiers Excel migrés avec rejets documentés, module personnalisé installé couvrant "
    "toute la scolarité, trois espaces aux droits réellement appliqués et prouvés, "
    "intégration IA fonctionnelle avec trois résumés réellement générés, vérifiés et "
    "publiés, 31 tests automatisés sans échec et 19 captures d'écran du système vivant. "
    "La démarche a suivi le cycle complet d'un projet ERP, du cadrage à la conduite du "
    "changement."))
S.append(P(
    "Les limites identifiées ouvrent les perspectives : latence de génération IA à "
    "asynchroniser (file de tâches), OCR pour les supports scannés, extension du pilote "
    "aux filières réelles, activation du portail étudiant si l'établissement souhaite un "
    "accès externe, et confirmation humaine de l'évaluation pédagogique des résumés. "
    "L'architecture modulaire retenue (fournisseur IA pluggable, formule de note "
    "configurable, comptes de démonstration séparés) facilite ces évolutions."))

doc.multiBuild(S)
print(f"Rapport généré : {OUT}")
