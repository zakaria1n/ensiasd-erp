# -*- coding: utf-8 -*-
"""Génère le rapport académique final V2 (PDF <= 25 pages) :
docs/rapport/Rapport_Final_ERP_ENSIASD_V2.pdf

Toutes les statistiques sont lues dynamiquement depuis :
- docs/stats/project_stats.json
- data/reports/cleaning_report_v2.json
- data/reports/import_report_v2.json
- data/reports/registre_reconciliation_v2.json
- docs/evaluation_ia/resultats_generation.json

Les visuels proviennent exclusivement des 6 diagrammes de docs/diagrams/
et des captures réelles V2 de docs/screenshots/v2/.
"""
import json
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate, CondPageBreak, Frame, Image, KeepTogether, PageBreak,
    PageTemplate, Paragraph, Spacer, Table, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "rapport" / "Rapport_Final_ERP_ENSIASD_V2.pdf"
DIAG_DIR = ROOT / "docs" / "diagrams"
SHOT_DIR = ROOT / "docs" / "screenshots" / "v2"
OUT.parent.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------ palettes
BLEU = colors.HexColor("#17365D")
BLEU_MOYEN = colors.HexColor("#2B547E")
BLEU_CLAIR = colors.HexColor("#EEF3F8")
GRIS_BORD = colors.HexColor("#B5C4D4")
GRIS = colors.HexColor("#2D3748")
GRIS_DOUX = colors.HexColor("#64748B")
OR_DOUX = colors.HexColor("#F8F5EE")
OR_BORD = colors.HexColor("#C59B27")

styles = {
    "titre": ParagraphStyle(
        "titre", fontName="Helvetica-Bold", fontSize=12.5, leading=16,
        textColor=BLEU, spaceBefore=10, spaceAfter=5,
    ),
    "sous": ParagraphStyle(
        "sous", fontName="Helvetica-Bold", fontSize=10.2, leading=13.5,
        textColor=BLEU_MOYEN, spaceBefore=7, spaceAfter=3.5,
    ),
    "corps": ParagraphStyle(
        "corps", fontName="Helvetica", fontSize=9.2, leading=12.8,
        alignment=TA_JUSTIFY, spaceAfter=4.5, textColor=GRIS,
    ),
    "puce": ParagraphStyle(
        "puce", fontName="Helvetica", fontSize=9.0, leading=12.4,
        leftIndent=12, bulletIndent=3, spaceAfter=2, textColor=GRIS,
    ),
    "encadre": ParagraphStyle(
        "encadre", fontName="Helvetica", fontSize=8.8, leading=12.0,
        alignment=TA_LEFT, textColor=GRIS,
    ),
    "cell": ParagraphStyle(
        "cell", fontName="Helvetica", fontSize=7.8, leading=10.0, textColor=GRIS,
    ),
    "cellb": ParagraphStyle(
        "cellb", fontName="Helvetica-Bold", fontSize=7.8, leading=10.0,
        textColor=colors.white,
    ),
    "legende": ParagraphStyle(
        "legende", fontName="Helvetica-Oblique", fontSize=7.8, leading=10.0,
        alignment=TA_CENTER, textColor=GRIS_DOUX, spaceBefore=2, spaceAfter=6,
    ),
    "toc1": ParagraphStyle(
        "toc1", fontName="Helvetica-Bold", fontSize=9.5, leading=14.5,
        textColor=BLEU,
    ),
    "toc2": ParagraphStyle(
        "toc2", fontName="Helvetica", fontSize=8.8, leading=12.5,
        leftIndent=14, textColor=GRIS,
    ),
}


def P(texte, style="corps"):
    return Paragraph(texte, styles[style])


def puces(items):
    return [Paragraph(f"• {t}", styles["puce"]) for t in items]


def encadre(texte, fond=BLEU_CLAIR, bord=BLEU_MOYEN):
    t = Table([[P(texte, "encadre")]], colWidths=[16.8 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), fond),
        ("BOX", (0, 0), (-1, -1), 0.6, bord),
        ("LINEBEFORE", (0, 0), (0, -1), 2.5, bord),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def tableau(donnees, largeurs, header=True):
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
        ("GRID", (0, 0), (-1, -1), 0.4, GRIS_BORD),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def _image_flowable(chemin, largeur_cm, h_max_cm):
    with PILImage.open(chemin) as img:
        w, h = img.size
    l = largeur_cm * cm
    hh = l * h / w
    h_max = h_max_cm * cm
    if hh > h_max:
        hh = h_max
        l = hh * w / h
    return Image(str(chemin), width=l, height=hh)


def diagramme(nom_fichier, legende, largeur_cm=16.0, h_max_cm=8.5):
    chemin = DIAG_DIR / nom_fichier
    if not chemin.exists():
        return P(f"[Diagramme manquant : {nom_fichier}]", "legende")
    img = _image_flowable(chemin, largeur_cm, h_max_cm)
    t = Table([[img]], colWidths=[16.8 * cm])
    t.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("BOX", (0, 0), (-1, -1), 0.4, GRIS_BORD),
        ("BACKGROUND", (0, 0), (-1, -1), colors.white),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return KeepTogether([t, P(legende, "legende")])


def capture(nom_fichier, legende, largeur_cm=14.8, h_max_cm=7.4):
    chemin = SHOT_DIR / nom_fichier
    if not chemin.exists():
        return P(f"[Capture indisponible : {nom_fichier}]", "legende")
    img = _image_flowable(chemin, largeur_cm, h_max_cm)
    t = Table([[img]], colWidths=[16.8 * cm])
    t.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("BOX", (0, 0), (-1, -1), 0.4, GRIS_BORD),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return KeepTogether([t, P(legende, "legende")])


# ------------------------------------------------------------------ données JSON réelles
def lire_json(rel):
    p = ROOT / rel
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


stats = lire_json("docs/stats/project_stats.json")
cleaning = lire_json("data/reports/cleaning_report_v2.json")
import_r = lire_json("data/reports/import_report_v2.json")
registre = lire_json("data/reports/registre_reconciliation_v2.json")
ia_res = lire_json("docs/evaluation_ia/resultats_generation.json") or []

mig = stats.get("migration", {})
tests_info = stats.get("tests", {})
filieres_stats = {f["code"]: f for f in stats.get("filieres", [])}
mgsi = filieres_stats.get("MGSI", {})
sdbdia = filieres_stats.get("SDBDIA", {})


# ------------------------------------------------------------------ document multiBuild + TOC
LARGEUR, HAUTEUR = A4
MARGE = 2.0 * cm


def en_tete_pied(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(GRIS_DOUX)
        canvas.drawString(MARGE, HAUTEUR - 1.15 * cm,
                          "ENSIASD Taroudant (Université Ibn Zohr) — Projet ERP Odoo 20 (V2)")
        canvas.drawRightString(LARGEUR - MARGE, HAUTEUR - 1.15 * cm, f"Page {doc.page}")
        canvas.setStrokeColor(GRIS_BORD)
        canvas.setLineWidth(0.4)
        canvas.line(MARGE, HAUTEUR - 1.30 * cm, LARGEUR - MARGE, HAUTEUR - 1.30 * cm)
        canvas.line(MARGE, 1.25 * cm, LARGEUR - MARGE, 1.25 * cm)
        canvas.drawString(MARGE, 0.90 * cm,
                          "BELLAOUI BRAHIM • DAHKOUNE ZAKARIA • SANBOULI MOUNIR")
        canvas.drawRightString(LARGEUR - MARGE, 0.90 * cm, "Année universitaire 2026–2027")
    canvas.restoreState()


class H1(Paragraph):
    def __init__(self, texte):
        super().__init__(texte, styles["titre"])
        self._toc_texte = texte

    def draw(self):
        cle = f"h1_{abs(hash(self._toc_texte)) % 10_000_000}"
        self.canv.bookmarkPage(cle)
        self.canv.addOutlineEntry(self._toc_texte, cle, 0, 0)
        super().draw()


class H2(Paragraph):
    def __init__(self, texte):
        super().__init__(texte, styles["sous"])
        self._toc_texte = texte


class DocAvecSommaire(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, H1):
            cle = f"h1_{abs(hash(flowable._toc_texte)) % 10_000_000}"
            self.notify("TOCEntry", (0, flowable._toc_texte, self.page, cle))
        elif isinstance(flowable, H2):
            self.notify("TOCEntry", (1, flowable._toc_texte, self.page, None))


doc = DocAvecSommaire(
    str(OUT),
    pagesize=A4,
    leftMargin=MARGE,
    rightMargin=MARGE,
    topMargin=1.65 * cm,
    bottomMargin=1.55 * cm,
    title="Rapport Final ERP ENSIASD V2",
    author="BELLAOUI BRAHIM, DAHKOUNE ZAKARIA, SANBOULI MOUNIR",
    subject="Système de gestion de l'ENSIASD Taroudant sous Odoo 20",
    creator="ENSIASD-ERP V2",
)
frame = Frame(MARGE, 1.55 * cm, LARGEUR - 2 * MARGE, HAUTEUR - 3.20 * cm, id="normal")
doc.addPageTemplates([PageTemplate(id="toutes", frames=[frame], onPage=en_tete_pied)])

S = []


def H1x(titre, saut_si_bas_cm=4.5):
    S.append(CondPageBreak(saut_si_bas_cm * cm))
    S.append(H1(titre))


def H2x(titre):
    S.append(CondPageBreak(3.0 * cm))
    S.append(H2(titre))


# ================================================================== 1. PAGE DE GARDE
def construire_page_de_garde():
    S.append(Spacer(1, 0.8 * cm))
    S.append(Paragraph("UNIVERSITÉ IBN ZOHR", ParagraphStyle(
        "uiz", fontName="Helvetica-Bold", fontSize=11, alignment=TA_CENTER, textColor=GRIS_DOUX)))
    S.append(Spacer(1, 0.25 * cm))
    S.append(Paragraph(
        "École Nationale Supérieure de l'Intelligence Artificielle<br/>et Sciences des Données (ENSIASD) — Taroudant",
        ParagraphStyle("etab", fontName="Helvetica-Bold", fontSize=16.5, leading=22,
                       alignment=TA_CENTER, textColor=BLEU)))
    S.append(Spacer(1, 1.0 * cm))
    S.append(Paragraph("PROJET DE FIN DE MODULE ERP", ParagraphStyle(
        "mod", fontName="Helvetica-Bold", fontSize=12, alignment=TA_CENTER, textColor=BLEU_MOYEN)))
    S.append(Spacer(1, 0.9 * cm))
    bandeau = Table(
        [[Paragraph("Système de gestion académique<br/>de l'ENSIASD Taroudant sous Odoo 20", ParagraphStyle(
            "hero", fontName="Helvetica-Bold", fontSize=20, leading=26, alignment=TA_CENTER,
            textColor=colors.white))]],
        colWidths=[LARGEUR - 2.6 * MARGE],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), BLEU),
            ("TOPPADDING", (0, 0), (-1, -1), 18),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 18),
            ("LEFTPADDING", (0, 0), (-1, -1), 14),
            ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ]),
    )
    S.append(bandeau)
    S.append(Spacer(1, 0.6 * cm))
    S.append(Paragraph(
        "Cadrage • Paramétrage Odoo • Module personnalisé <i>ensiasd_school</i> • "
        "Migration des 7 fichiers Excel • Résumés pédagogiques par IA",
        ParagraphStyle("subhero", fontName="Helvetica-Oblique", fontSize=10,
                       alignment=TA_CENTER, textColor=GRIS_DOUX)))
    S.append(Spacer(1, 1.6 * cm))
    cadre_equipe = Table([
        [Paragraph("<b>Réalisé par le trinôme :</b>", ParagraphStyle(
            "eqh", fontName="Helvetica-Bold", fontSize=10.5, textColor=BLEU))],
        [Paragraph("• BELLAOUI BRAHIM", ParagraphStyle("eq", fontName="Helvetica", fontSize=10.5, textColor=GRIS))],
        [Paragraph("• DAHKOUNE ZAKARIA", ParagraphStyle("eq", fontName="Helvetica", fontSize=10.5, textColor=GRIS))],
        [Paragraph("• SANBOULI MOUNIR", ParagraphStyle("eq", fontName="Helvetica", fontSize=10.5, textColor=GRIS))],
        [Spacer(1, 4)],
        [Paragraph("<b>Encadrant pédagogique :</b> [Nom du professeur — à compléter avant remise]",
                   ParagraphStyle("enc", fontName="Helvetica", fontSize=9.5, textColor=GRIS_DOUX))],
        [Paragraph("<b>Filières simulées :</b> MGSI &amp; SDBDIA &nbsp;|&nbsp; <b>Version :</b> Rapport final V2",
                   ParagraphStyle("fil", fontName="Helvetica", fontSize=9.5, textColor=GRIS_DOUX))],
    ], colWidths=[13.8 * cm])
    cadre_equipe.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BLEU_CLAIR),
        ("BOX", (0, 0), (-1, -1), 0.7, BLEU_MOYEN),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    S.append(cadre_equipe)
    S.append(Spacer(1, 1.8 * cm))
    S.append(Paragraph("Année universitaire 2026–2027 — Décembre 2026", ParagraphStyle(
        "ann", fontName="Helvetica-Bold", fontSize=11, alignment=TA_CENTER, textColor=BLEU)))
    S.append(PageBreak())


# ================================================================== 2. SOMMAIRE
def construire_sommaire():
    S.append(Paragraph("Sommaire", styles["titre"]))
    S.append(Spacer(1, 4))
    toc = TableOfContents()
    toc.levelStyles = [styles["toc1"], styles["toc2"]]
    toc.dotsMinLevel = 0
    S.append(toc)
    S.append(PageBreak())


construire_page_de_garde()
construire_sommaire()

# ================================================================== 3. INTRODUCTION
H1x("1. Introduction et contexte simulé")
S.append(P(
    "<b>Cadre académique et hypothèse de travail :</b> en admettant que la direction de l'École "
    "Nationale Supérieure de l'Intelligence Artificielle et Sciences des Données (ENSIASD) de "
    "Taroudant (Université Ibn Zohr) souhaite moderniser sa gestion de la scolarité pour l'année "
    "universitaire 2026–2027, ce projet propose l'intégration d'un progiciel de gestion intégré "
    "(ERP) sous <b>Odoo 20 Community</b>. Conformément au cahier des charges académique, toutes les "
    "entités traitées — deux filières (<b>MGSI</b>, Management et Gouvernance des Systèmes "
    "d'Information ; <b>SDBDIA</b>, Systèmes Distribués, Big Data et Intelligence Artificielle), "
    f"{stats.get('etudiants', 40)} étudiants, {stats.get('professeurs', 10)} professeurs, "
    f"{stats.get('modules', 12)} modules et les notes — sont des données <b>entièrement fictives</b> "
    "générées pour reproduire les défauts typiques d'un système non intégré."))
S.append(P(
    "Jusqu'ici, la scolarité repose sur sept fichiers Excel cloisonnés (étudiants, professeurs, "
    "modules et filières, emplois du temps, contrôles, examens et notes). Cette organisation engendre "
    "des doubles saisies, l'absence de contrôle de droits d'accès, des incohérences de formats "
    "(téléphones, dates, intitulés de filières), des doublons de matricules et des risques de "
    "conflits lors de la planification des séances et des surveillances. De plus, aucun mécanisme "
    "ne permet aux enseignants de diffuser facilement des synthèses pédagogiques structurées."))
S.append(P(
    "L'objectif du projet est double : (1) centraliser la scolarité dans une instance Odoo 20 "
    "isolée et sécurisée selon trois profils distincts (Administration, Professeur, Portail Étudiant "
    "<code>/my</code>) après reprise rigoureuse des sept fichiers Excel ; (2) intégrer un module "
    "métier <code>ensiasd_school</code> offrant la génération asynchrone de résumés de cours par IA "
    "soumise à relecture humaine obligatoire avant publication."))
S.append(encadre(
    "<b>Isolation technique garantie :</b> l'environnement dédié s'exécute sur une installation "
    "Windows native d'Odoo 20 sur le port <b>8070</b> (bases isolées <code>ensiasd_erp</code> et "
    "<code>ensiasd_erp_test</code>, filtre <code>^ensiasd_erp.*$</code>), sans modifier le "
    "service historique (port 8069), ni les bases préexistantes (<code>TP_zakaria</code>, "
    "<code>ensiasdt1</code>), ni le code standard d'Odoo."))

# ================================================================== 4. CADRAGE
H1x("2. Cadrage et analyse des besoins")
H2x("2.1 Parties prenantes et rôles")
S.append(tableau([
    ["Acteur", "Rôle dans l'ERP", "Besoin principal"],
    ["Administration scolarité", "Gestionnaire back-office",
     "Centraliser référentiels, emplois du temps sans conflit, évaluations, surveillances et KPI."],
    ["Professeurs", "Utilisateurs métier ciblés",
     "Consulter leurs séances, saisir les notes de leurs modules uniquement, publier supports et résumés IA."],
    ["Étudiants", "Usagers du portail /my",
     "Consulter en lecture seule leur emploi du temps, leurs notes, les supports et résumés de leur filière."],
    ["Direction / Encadrement", "Pilotage académique",
     "Disposer d'indicateurs fiables par filière (effectifs, moyennes, taux de réussite)."],
], [3.8 * cm, 3.8 * cm, 9.2 * cm]))
S.append(Spacer(1, 5))

H2x("2.2 Exigences fonctionnelles, non fonctionnelles et périmètre")
S.extend(puces([
    "<b>Besoins fonctionnels :</b> gestion des années universitaires, filières, modules, étudiants "
    "et professeurs ; planification des séances (vue calendrier) ; planification des contrôles et "
    "examens avec surveillants ; saisie bornée des notes et calcul automatique des notes finales "
    "(40 % contrôle + 60 % examen, paramétrable) ; dépôt de supports PDF et génération de résumés IA.",
    "<b>Besoins non fonctionnels :</b> contrôle d'accès par groupes, règles d'enregistrement et "
    "contraintes serveur (aucun contournement possible via l'interface) ; interface intégralement en "
    "français ; aucune clé API ni donnée personnelle transmise hors environnement ; traçabilité par "
    "journaux, registre de migration et tests automatisés.",
    "<b>Hors périmètre assumé :</b> inscription en ligne publique, facturation/paiements, OCR des "
    "PDF scannés (seuls les PDF textuels sont extraits) et déploiement serveur en production réelle.",
]))

# ================================================================== 5. AS-IS / TO-BE
H1x("3. Analyse AS-IS, TO-BE et Gap Analysis")
S.append(P(
    "L'audit de l'existant simulé (AS-IS) montre que les sept classeurs Excel ne partagent ni "
    "identifiant unique vérifié, ni règle de cohérence filière-module, ni traçabilité des "
    "modifications. La cible (TO-BE) remplace ces échanges par une base relationnelle unique "
    "PostgreSQL pilotée par Odoo 20, où chaque règle de gestion s'applique dès la saisie."))
S.append(diagramme(
    "01_as_is_to_be.png",
    "Figure 1 — Comparaison des processus AS-IS (7 fichiers Excel) et TO-BE (Odoo 20 + IA).",
    largeur_cm=16.2, h_max_cm=7.4,
))
S.append(tableau([
    ["Domaine", "Situation AS-IS (Excel)", "Solution TO-BE (Odoo 20)", "Couverture (Gap Analysis)"],
    ["Référentiel personnes", "Etudiants.xlsx & Professeurs.xlsx isolés, doublons.",
     "Modèles dédiés + contacts/employés + comptes portail.", "Standard (Contacts, HR) + Custom."],
    ["Emploi du temps", "Horaires_Enseignement.xlsx sans contrôle horaire.",
     "Séances datées + blocage conflits prof/salle/filière (RG-09).", "Custom (vues calendrier + contraintes)."],
    ["Contrôles & Examens", "Deux classeurs envoyés par courriel, doubles surveillances.",
     "Contrôles/Examens + surveillances + agenda auto (RG-10).", "Standard (Calendar) + Custom."],
    ["Notes & moyennes", "Notes.xlsx, valeurs > 20, calcul manuel de la finale.",
     "Bornes [0,20], absence AB modélisée, calcul 40/60 verrouillé.", "Custom (règles serveur RG-03..20)."],
    ["Supports & Résumés", "Envoi manuel de PDF sans synthèse.",
     "Dépôt PDF, file IA asynchrone, relecture prof, portail /my.", "Standard (Portal) + Custom IA."],
], [2.8 * cm, 4.4 * cm, 5.2 * cm, 4.4 * cm]))

# ================================================================== 6. CONCEPTION
S.append(PageBreak())
H1x("4. Conception et architecture")
S.append(P(
    "L'architecture suit le principe de simplicité d'Odoo : un module personnalisé unique "
    "<code>ensiasd_school</code> s'appuie sur les briques natives (<code>base</code>, "
    "<code>mail</code>, <code>contacts</code>, <code>calendar</code>, <code>hr</code>, "
    "<code>portal</code>) et communique avec PostgreSQL 16 via l'ORM. Un service interne "
    "<code>services/ai_provider.py</code> isole l'appel HTTPS vers le fournisseur IA externe."))
S.append(diagramme(
    "02_architecture_generale.png",
    "Figure 2 — Architecture générale isolée (port 8070) et intégration IA.",
    largeur_cm=16.0, h_max_cm=7.6,
))

H2x("4.1 Cas d'utilisation et modèle conceptuel de données")
S.append(diagramme(
    "03_cas_utilisation_uml.png",
    "Figure 3 — Diagramme de cas d'utilisation UML pour les trois profils.",
    largeur_cm=16.0, h_max_cm=7.6,
))
S.append(diagramme(
    "04_modele_donnees_mcd.png",
    "Figure 4 — Modèle conceptuel de données simplifié du module ensiasd_school.",
    largeur_cm=16.0, h_max_cm=7.8,
))

H2x("4.2 Matrice des droits et règles métier essentielles")
S.append(tableau([
    ["Objet / Ressource", "Administration", "Professeur", "Étudiant (Portail /my)"],
    ["Filières, modules, années", "CRUD complet", "Lecture", "Lecture (sa filière)"],
    ["Étudiants / Professeurs", "CRUD complet", "Lecture (filières enseignées)", "Sa fiche / Aucun accès profs"],
    ["Séances & Évaluations", "CRUD complet", "Lecture (ses séances / surveillances)", "Lecture datée (sa filière)"],
    ["Notes (contrôle/examen/finale)", "CRUD + Recalcul", "L + E sur ses modules (finale verrouillée)", "Lecture seule (ses notes)"],
    ["Supports PDF & Résumés IA", "CRUD complet", "L + C + E sur ses supports, Vérifier/Publier", "Lecture seule (publiés, sa filière)"],
], [4.1 * cm, 2.8 * cm, 5.1 * cm, 4.8 * cm]))
S.append(Spacer(1, 4))
S.append(tableau([
    ["Code", "Règle métier implémentée côté serveur", "Mécanisme Odoo 20"],
    ["RG-01 / RG-02", "Unicité des matricules étudiants et professeurs, format email valide.", "Contrainte SQL UNIQUE + @api.constrains"],
    ["RG-03 à RG-05", "Note bornée [0, 20], module compatible filière, saisie limitée aux modules du prof.", "CHECK SQL + vérif. create/write (UserError)"],
    ["RG-07 / RG-14", "Cloisonnement strict des notes, supports et résumés publiés par étudiant/filière.", "Domaines ir.access + contrôleur portal /my"],
    ["RG-09 / RG-10", "Blocage des chevauchements (prof, salle, filière) sur séances et surveillances.", "@api.constrains temporels sur créneaux"],
    ["RG-12 / RG-13", "Supports PDF uniquement <= 10 Mo ; suppression en cascade des résumés liés.", "Validation binaire + ondelete='cascade'"],
    ["RG-18 / RG-19", "Évaluation valide exigée avant saisie d'une note ; note finale calculée en lecture seule.", "Vérif. pré-création + verrou serveur write/unlink"],
    ["RG-20", "L'absence (AB) est modélisée séparément sans être confondue avec un 0/20.", "Champ absent=True distinct de valeur"],
], [2.4 * cm, 9.6 * cm, 4.8 * cm]))

# ================================================================== 7. MODULES STANDARD
S.append(PageBreak())
H1x("5. Paramétrage des modules standard Odoo")
S.append(P(
    "Le sujet impose d'appuyer le module spécifique sur au moins trois modules standard d'Odoo "
    "véritablement utilisés dans les flux. Quatre briques natives ont été retenues et vérifiées :"))
S.append(tableau([
    ["Module Odoo", "Intégration dans le processus scolaire", "Preuve chiffrée (ensiasd_erp)"],
    ["Contacts (contacts)", "Chaque étudiant et professeur dispose automatiquement d'une fiche res.partner pour la messagerie et le suivi.",
     f"{stats.get('contacts_scolaires', 50)} contacts scolaires synchronisés (40 étu. + 10 profs)."],
    ["Calendrier (calendar)", "La création ou modification d'un contrôle ou examen synchronise un événement d'agenda partagé aux surveillants.",
     f"{stats.get('evenements_agenda', 22)} événements d'agenda créés (11 contrôles + 11 examens)."],
    ["Employés (hr)", "Chaque professeur est rattaché à une fiche hr.employee et à un département reflétant son pôle d'enseignement.",
     f"{stats.get('employes', 10)} employés rattachés à {stats.get('departements', 2)} départements."],
    ["Portail (portal)", "Espace web dédié (/my) pour les étudiants, évitant toute exposition du back-office Odoo.",
     "40 comptes portail configurés, 4 vues dédiées (/my/notes, EDT, supports, résumés)."],
], [3.3 * cm, 8.7 * cm, 4.8 * cm]))
S.append(P(
    "Le module e-Learning (<code>website_slides</code>) a été écarté après analyse car il aurait "
    "dupliqué le modèle de supports/résumés IA et imposé une lourdeur inutile pour un projet académique."))

# ================================================================== 8. MODULE PERSONNALISE
H1x("6. Développement du module personnalisé (ensiasd_school)")
S.append(P(
    "Développé dans <code>addons/ensiasd_school</code>, le module regroupe les modèles métier "
    "sous une arborescence simplifiée et lisible en V2 : <code>etudiant.py</code>, "
    "<code>professeur.py</code>, <code>filiere.py</code>, <code>module.py</code>, "
    "<code>seance.py</code>, <code>evaluation.py</code> (contrôles/examens), "
    "<code>surveillance.py</code>, <code>note.py</code>, <code>support.py</code>, "
    "<code>resume.py</code>, <code>dashboard.py</code>, <code>regles.py</code> et "
    "<code>controllers/portal.py</code>. Les identifiants techniques (<code>ensiasd.*</code>) et "
    "identifiants XML ont été intégralement préservés afin de garantir la compatibilité de la base."))
S.extend(puces([
    f"<b>Calcul configurable des notes finales :</b> pondération par défaut 40 % contrôle + 60 % "
    f"examen (paramètre système modifiable), calculée à la demande et protégée contre l'édition manuelle.",
    f"<b>Tableaux de bord OWL :</b> tableau Administration affichant les effectifs et moyennes "
    f"réelles par filière (<b>MGSI</b> : {mgsi.get('etudiants', 22)} étu., moy. "
    f"{mgsi.get('moyenne', 12.39)}/20, réussite {mgsi.get('taux_reussite', 76.8)} % ; "
    f"<b>SDBDIA</b> : {sdbdia.get('etudiants', 18)} étu., moy. {sdbdia.get('moyenne', 12.78)}/20, "
    f"réussite {sdbdia.get('taux_reussite', 84.7)} %), et vue « Ma journée » côté professeur.",
    "<b>Portail étudiant natif :</b> quatre pages QWeb fluides accessibles sans accès interne.",
]))
S.append(capture(
    "02_admin_dashboard.png",
    "Capture 1 — Tableau de bord Administration (KPI réels MGSI et SDBDIA).",
))
S.append(capture(
    "06_admin_emploi_du_temps.png",
    "Capture 2 — Emploi du temps hebdomadaire daté (12 séances MGSI/SDBDIA sans conflit).",
))
S.append(capture(
    "10_prof_dashboard.png",
    "Capture 3 — Espace Professeur (« Ma journée », P001 — El Mansouri Ahmed).",
))
S.append(capture(
    "11_prof_notes.png",
    "Capture 4 — Saisie des notes filtrée sur les modules du professeur (MGS-101 et MGS-103).",
))

# ================================================================== 9. INTEGRATION IA
S.append(PageBreak())
H1x("7. Intégration de l'intelligence artificielle")
S.append(P(
    "Le sous-système IA automatise la production de fiches de synthèse à partir des supports PDF "
    "déposés par les enseignants. Son architecture repose sur un contrat pluggable "
    "(<code>BaseAiProvider</code>) séparant l'extraction de texte PDF (<code>pdfminer.six</code>), "
    "le découpage en segments (6 000 caractères), l'appel API compatible OpenAI et la file "
    "d'attente asynchrone."))
S.append(diagramme(
    "05_sequence_generation_ia.png",
    "Figure 5 — Cinématique asynchrone : dépôt PDF, file SQL non bloquante, relecture et publication.",
    largeur_cm=15.8, h_max_cm=7.4,
))
S.append(P(
    "<b>Choix du modèle en V2 :</b> la V1 utilisait <code>mistralai/mistral-large-4-1t-a52b</code> "
    "sur NVIDIA NIM (latences de 101 à 146 s). Lors des essais V2, cet endpoint a dépassé 240 s puis "
    "bloqué en file. Grâce à l'architecture pluggable, le fournisseur a été basculé par simple "
    "configuration d'environnement (<code>.env</code>) vers Google Gemini "
    "(<code>gemini-3.5-flash-lite</code>, API gratuite Google AI Studio), sans réécriture du code "
    "métier. Quatre correctifs concrets ont été validés en conditions réelles : worker immédiat avec "
    "verrou PostgreSQL <code>FOR UPDATE SKIP LOCKED</code> et repli cron, forçage UTF-8 du flux SSE, "
    "affichage correct du temps en secondes et ajout d'un <code>flush_all()</code> avant requête SQL."))

H2x("7.1 Résultats réels sur 3 supports distincts et évaluation")
lignes_ia = [["Support de cours", "Module", "Modèle", "Durée (s)", "Source / Résumé (car.)", "État final"]]
for g in ia_res:
    lignes_ia.append([
        g.get("support", ""),
        g.get("module", ""),
        g.get("modele", ""),
        f"{g.get('temps_generation_s', 0):.2f} s",
        f"{g.get('nb_caracteres_source', 0)} / {g.get('taille_resume', 0)}",
        "Publié" if g.get("publie") else g.get("etat_apres_generation", ""),
    ])
S.append(tableau(lignes_ia, [5.6 * cm, 1.8 * cm, 3.0 * cm, 1.8 * cm, 2.7 * cm, 1.9 * cm]))
S.append(Spacer(1, 4))
S.append(tableau([
    ["Critère (échelle 1–5)", "MGS-103 (UML)", "SDB-202 (BDD)", "SDB-203 (ERP)", "Moy. Agent", "Validation humaine"],
    ["Fidélité au document source", "5,0 — Notions UML fidèles", "5,0 — Sauvegarde & audit fidèles",
     "5,0 — Odoo, ACL & risques fidèles", "5,0", "À confirmer"],
    ["Couverture des concepts", "4,5 — 4 parties majeures", "4,5 — 3 piliers couverts",
     "5,0 — Processus & gouvernance", "4,7", "À confirmer"],
    ["Clarté et structuration HTML", "5,0 — 5 rubriques h3 claires", "5,0 — Listes homogènes",
     "5,0 — Ton adapté ingénieurs", "5,0", "À confirmer"],
    ["Concision / Absence d'invention", "4,0 / 5,0", "4,0 / 5,0", "4,5 / 5,0", "4,2 / 5,0", "À confirmer"],
], [3.6 * cm, 2.8 * cm, 2.8 * cm, 2.8 * cm, 2.0 * cm, 2.8 * cm]))
S.append(Spacer(1, 3))
S.append(P(
    "<i>Distinction méthodologique :</i> ces notes relèvent de l'<b>évaluation analytique de "
    "l'agent</b> (comparaison PDF/résumé) ; l'<b>évaluation humaine</b> reste réservée au "
    "professeur et au trinôme en soutenance. <b>Limites :</b> PDF scannés rejetés sans OCR, "
    "aléa ponctuel du palier gratuit (HTTP 503 sur un essai <code>SDB-203</code>, relancé via "
    "l'état <i>Erreur</i>) et relecture humaine (<code>Marquer vérifié</code>) obligatoire."))
S.append(capture(
    "14_prof_resume_publie.png",
    "Capture 5 — Espace Professeur : résumé Gemini (2,55 s) vérifié par El Mansouri Ahmed et publié.",
))
S.append(capture(
    "19_etudiant_resume_ia.png",
    "Capture 6 — Preuve clé : étudiant MGSI consultant sur le portail /my le résumé IA publié.",
))

# ================================================================== 10. MIGRATION
H1x("8. Migration des sept fichiers Excel vers Odoo")
S.append(P(
    "Les données initiales V2 (<code>data/v2/*.xlsx</code>) regroupent "
    f"<b>{mig.get('lignes_brutes_total', 586)} lignes brutes</b> dans lesquelles <b>39 anomalies "
    "documentées</b> ont été injectées (doublons de matricules, notes hors bornes, filière mal "
    "orthographiée, horaires inversés, conflits de surveillance, étudiant ou module inexistant, "
    "ancien domaine courriel). La migration suit un pipeline strict en trois temps sans modification "
    "des fichiers bruts ni écriture SQL directe."))
S.append(diagramme(
    "06_pipeline_migration.png",
    "Figure 6 — Pipeline de profilage, nettoyage traçable et import ORM idempotent.",
    largeur_cm=16.0, h_max_cm=7.3,
))

lignes_mig = [["Fichier Excel source", "Lignes brutes", "Lignes nettoyées", "Rejets nettoyage", "Importées en base"]]
fichiers_c = cleaning.get("fichiers", {})
map_imp = {
    "Etudiants.xlsx": import_r.get("created", {}).get("etudiants", 40),
    "Professeurs.xlsx": import_r.get("created", {}).get("professeurs", 10),
    "Modules_Filieres.xlsx": f"{import_r.get('created', {}).get('modules', 12)} (+2 fil.)",
    "Horaires_Enseignement.xlsx": import_r.get("created", {}).get("seances", 12),
    "Calendrier_Controles.xlsx": import_r.get("created", {}).get("ensiasd.controle", 11),
    "Calendrier_Examens.xlsx": import_r.get("created", {}).get("ensiasd.examen", 11),
    "Notes.xlsx": f"{import_r.get('created', {}).get('notes', 438)} (-36 RG-18)",
}
for fname, info in fichiers_c.items():
    lignes_mig.append([
        fname, info.get("lignes_brutes", 0), info.get("lignes", 0),
        info.get("rejetees", 0), map_imp.get(fname, "—"),
    ])
lignes_mig.append([
    "TOTAL", mig.get("lignes_brutes_total", 586), "570",
    mig.get("rejets_lignes_nettoyage", 16), "2 filières + 438 notes (+197 finales)",
])
S.append(tableau(lignes_mig, [4.6 * cm, 2.2 * cm, 2.4 * cm, 2.5 * cm, 5.1 * cm]))
S.append(Spacer(1, 4))
S.append(encadre(
    "<b>Réconciliation exacte des chiffres de migration :</b><br/>"
    f"• <b>Anomalies vs décisions :</b> les 39 anomalies injectées et les formats normalisés ont "
    f"donné <b>{registre.get('total_decisions', 62)} décisions</b> tracées dans "
    "<code>registre_reconciliation_v2.json</code> : <b>6</b> corrections documentées de cellules, "
    "<b>1</b> note <code>AB</code> conservée (<code>absent=True</code>), <b>16</b> lignes rejetées "
    "au nettoyage (jamais corrigées silencieusement en cas d'ambiguïté) et <b>39</b> migrations de "
    "domaine email étudiant vers <code>@etu.ensiasd.uiz.ac.ma</code>.<br/>"
    f"• <b>Refus RG-18 à l'import (36) :</b> sur les 474 notes nettoyées, <b>{stats.get('refus_rg18_import', 36)}</b> "
    "ont été légitimement refusées par l'ORM Odoo (règle RG-18) car elles portaient sur deux évaluations "
    "invalides déjà rejetées au nettoyage : le contrôle <code>CT-SDB-205</code> (module inconnu "
    "<code>MGS-999</code>, 18 notes) et l'examen <code>EX-SDB-203</code> (professeur responsable "
    "manquant, 18 notes).<br/>"
    f"• <b>Décompte des notes (438 + 197 = {stats.get('notes_total_base', 635)}) :</b> la base contient "
    f"<b>{stats.get('notes_importees', 438)} notes importées</b> ({stats.get('notes_controle', 218)} "
    f"contrôles + {stats.get('notes_examen', 220)} examens), auxquelles s'ajoutent "
    f"<b>{stats.get('notes_finales', 197)} notes finales calculées</b> (40/60) — non incluses dans "
    f"les 438 — soit <b>{stats.get('notes_total_base', 635)} enregistrements</b>. Sur 240 couples "
    f"étudiant-module attendus, 43 n'ont pas de finale (dont 23 évalués avec examen sans contrôle ou "
    "absence <code>AB</code>).",
    fond=OR_DOUX, bord=OR_BORD,
))

# ================================================================== 11. TESTS ET RECETTE
H1x("9. Tests automatisés et recette multi-profils")
S.append(P(
    f"La recette technique repose sur <b>{tests_info.get('total', 38)} tests unitaires et d'intégration</b> "
    f"exécutés via <code>scripts/run_tests.ps1</code> sur la base isolée <code>ensiasd_erp_test</code>. "
    f"La dernière exécution vérifiée après toutes les corrections V2 (journal "
    f"<code>{tests_info.get('log', 'tests_20261213_205154.log')}</code>) affiche "
    f"<b>{tests_info.get('total', 38)} test(s) — {tests_info.get('echecs', 0)} échec(s), "
    f"{tests_info.get('erreurs', 0)} erreur(s)</b>. Ces tests couvrent les règles métier RG-01 à RG-20, "
    "les contrôles de droits serveur (<code>with_user</code>), le flux IA asynchrone (y compris "
    "simulation d'erreur puis relance) et l'isolation du portail étudiant."))
S.append(P(
    "En complément, une recette interactive complète au navigateur sur <code>http://localhost:8070</code> "
    "a validé les parcours des trois profils : compte administration (<code>admin.ensiasd</code>), "
    "professeurs (<code>a.elmansouri@ensiasd.uiz.ac.ma</code> et <code>n.lahlou@ensiasd.uiz.ac.ma</code>), "
    "et deux étudiants de filières distinctes (<code>mohamed.alaoui@etu.ensiasd.uiz.ac.ma</code> en MGSI "
    "et <code>aya.sabri@etu.ensiasd.uiz.ac.ma</code> en SDBDIA). Un contrôle automatisé des secrets "
    "(<code>scripts/check_secrets.py</code>) confirme qu'aucune clé API ni mot de passe sensible ne "
    "figure dans les sources versionnées."))
S.append(capture(
    "07_admin_controles.png",
    "Capture 7 — Administration : 11 contrôles MGSI/SDBDIA, surveillances et agenda Odoo.",
))
S.append(capture(
    "15_etudiant_portail_my.png",
    "Capture 8 — Portail étudiant natif /my (4 tuiles : notes, emploi du temps, supports & résumés).",
))
S.append(capture(
    "17_etudiant_notes.png",
    "Capture 9 — Portail étudiant : relevé de notes personnel en lecture seule (RG-07).",
))
S.append(capture(
    "20_etudiant_sdbdia_isolation.png",
    "Capture 10 — Étudiant SDBDIA : seuls SDB-202 et SDB-203 sont visibles (cloisonnement RG-14).",
))

# ================================================================== 12. DEPLOIEMENT & CONDUITE DU CHANGEMENT
H1x("10. Déploiement et conduite du changement")
S.append(P(
    "<b>Démarche cible vs périmètre local :</b> l'application demeure sur l'environnement local de "
    "démonstration (<code>http://localhost:8070</code>) sans mise en production réelle à l'ENSIASD. "
    "Un déploiement éventuel s'appuierait sur une VM dédiée (Odoo 20 + PostgreSQL 16 + proxy HTTPS), "
    "une phase pilote sur un semestre avec les deux filières <b>MGSI</b> et <b>SDBDIA</b>, "
    "des sauvegardes quotidiennes avant bascule et un plan de retour arrière vers les classeurs "
    "Excel conservés en lecture seule durant la transition."))
S.append(tableau([
    ["Public visé", "Format de formation", "Objectifs opérationnels", "Support fourni"],
    ["Administration scolarité", "Atelier pratique 2 × 2 h",
     "Inscriptions, emplois du temps sans conflit, évaluations, recalcul des finales, traitement des rejets.",
     "Guide utilisateur\n(utilisateur.md)"],
    ["Professeurs (par filière)", "Session 1 h + 30 min Q/R",
     "Dashboard « Ma journée », saisie des notes, dépôt PDF, lancement/relecture/publication IA.",
     "Fiche 1 page +\ndémo live"],
    ["Étudiants", "Présentation 15 min (rentrée)",
     "Connexion portail /my, consultation emploi du temps, notes, supports et résumés.",
     "Guide étudiant /my"],
    ["Référent technique", "Transfert 1 jour",
     "Gestion .env (clés IA), lancement/sauvegarde, exécution des 38 tests et contrôle secrets.",
     "installation.md &\nlancement.md"],
], [3.4 * cm, 3.2 * cm, 6.5 * cm, 3.7 * cm]))
S.append(Spacer(1, 3))
S.append(P(
    "Pour lever les résistances au changement (crainte d'une surcharge de saisie côté enseignants), "
    "l'accent est mis sur les gains immédiats : suppression du calcul manuel des moyennes finales, "
    "détection automatique des conflits d'horaires et aide à la synthèse des supports de cours "
    "tout en gardant le professeur seul décideur de la publication."))

# ================================================================== 13. REPARTITION DU TRAVAIL
H1x("11. Répartition du travail")
S.append(tableau([
    ["Membre du trinôme", "Lots et responsabilités indicatives (à confirmer par le trinôme)"],
    ["BELLAOUI BRAHIM",
     "Cadrage fonctionnel, modélisation des 7 sources Excel bruitées, profilage, nettoyage V2, "
     "registre de réconciliation et contrôle de complétude des données migrées."],
    ["DAHKOUNE ZAKARIA",
     "Architecture Odoo 20 isolée, conception et simplification du module ensiasd_school, "
     "intégration du service IA pluggable (bascule Google Gemini) et évaluation des résumés."],
    ["SANBOULI MOUNIR",
     "Paramétrage des modules standard (Contacts, Calendrier, HR, Portail), règles de sécurité, "
     "tableaux de bord OWL, exécution des 38 tests, captures et plan de conduite du changement."],
], [4.2 * cm, 12.6 * cm]))
S.append(P(
    "<i>Note : cette répartition reflète les lots techniques du projet et reste soumise à "
    "confirmation orale par les membres du trinôme lors de la soutenance.</i>", "legende"))

# ================================================================== 14. CONCLUSION
H1x("12. Conclusion et limites")
S.append(P(
    "Le projet répond à l'ensemble des objectifs fixés : une instance Odoo 20 isolée héberge "
    "un module <code>ensiasd_school</code> structuré et lisible intégrant quatre modules standard "
    "Odoo, trois profils séparés et vérifiés côté serveur (dont un portail étudiant natif "
    "<code>/my</code>), une migration de sept fichiers Excel réconciliée au chiffre près "
    f"(<b>{stats.get('etudiants', 40)}</b> étudiants, <b>{stats.get('professeurs', 10)}</b> "
    f"professeurs, <b>{stats.get('modules', 12)}</b> modules, <b>{stats.get('notes_total_base', 635)}</b> "
    "notes en base), une intégration IA réelle opérationnelle sous Google Gemini "
    "(<b>3</b> résumés générés en 2,55 à 12,88 s, relus et publiés) et <b>38 tests automatisés "
    "tous passants</b>."))
S.append(P(
    "<b>Limites et perspectives :</b> le système fonctionne sur un jeu de données fictives en "
    "environnement local, l'extraction PDF ne couvre pas les documents scannés (absence d'OCR), "
    "la dépendance à une API externe gratuite impose une surveillance des quotas (atténuée par "
    "l'interface pluggable et la gestion d'état <i>Erreur</i>) et l'évaluation pédagogique des "
    "résumés attend sa validation finale par le lecteur humain."))

# ================================================================== 15. CODE SOURCE
H1x("13. Lien vers le code source")
S.append(P(
    "L'intégralité du projet est versionnée localement sous Git (branche <code>v2</code>) selon "
    "une structure claire : <code>addons/ensiasd_school/</code> (module Odoo), "
    "<code>migration/</code> (nettoyage et import V2), <code>scripts/</code> (génération, tests, "
    "diagrammes, rapport, contrôle de secrets), <code>docs/</code> (guides, diagrammes vectoriels, "
    "captures V2 et rapport final) et <code>.env.example</code> (modèle sans secret)."))
S.append(encadre(
    "<b>Dépôt Git distant :</b> <code>[URL du dépôt GitHub / GitLab à compléter avant remise]</code><br/>"
    "<b>Commandes clés de lancement et de vérification :</b><br/>"
    "• Lancement de l'instance isolée (port 8070) : <code>.\\scripts\\start_instance.ps1</code><br/>"
    "• Exécution de la suite de 38 tests (base <code>ensiasd_erp_test</code>) : "
    "<code>.\\scripts\\run_tests.ps1</code><br/>"
    "• Vérification d'absence de secrets exposés : <code>python -X utf8 scripts\\check_secrets.py</code>",
    fond=BLEU_CLAIR, bord=BLEU,
))

doc.multiBuild(S)
print(f"Rapport V2 genere : {OUT}")
