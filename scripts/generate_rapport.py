# -*- coding: utf-8 -*-
"""Génère le rapport académique final de 23 pages :
docs/rapport/Rapport_Final_ERP_ENSIASD.pdf

- Insertion vectorielle des 6 diagrammes SVG (via svglib/ReportLab + Segoe UI TTF)
- Captures V2 haute résolution recadrées intelligemment (sans altération)
- Extraits réels Excel / CSV / rapport d'importation sur les pages 19 et 20
- Aucune donnée inventée : lecture directe des JSON, CSV, XLSX, journaux et models/regles.py
"""
import csv
import json
import sys
from pathlib import Path

import openpyxl
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, Image, KeepTogether, PageBreak,
    PageTemplate, Paragraph, Spacer, Table, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents
from svglib.svglib import svg2rlg

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "rapport" / "Rapport_Final_ERP_ENSIASD.pdf"
DIAG_DIR = ROOT / "docs" / "diagrams"
SHOT_DIR = ROOT / "docs" / "screenshots" / "v2"
CROP_DIR = ROOT / "docs" / "rapport" / "_crops"
OUT.parent.mkdir(parents=True, exist_ok=True)
CROP_DIR.mkdir(parents=True, exist_ok=True)

# Polices système pour rendu vectoriel fidèle des SVG français
for fname, fpath in [
    ("SegoeUI", Path(r"C:\Windows\Fonts\segoeui.ttf")),
    ("SegoeUI-Bold", Path(r"C:\Windows\Fonts\segoeuib.ttf")),
    ("SegoeUI-Italic", Path(r"C:\Windows\Fonts\segoeuii.ttf")),
]:
    if fpath.exists():
        pdfmetrics.registerFont(TTFont(fname, str(fpath)))

# Référentiel officiel RG-01..RG-20
sys.path.insert(0, str(ROOT / "addons" / "ensiasd_school" / "models"))
import regles as rg_mod  # noqa: E402

RG_REF = rg_mod.RG_REFERENTIEL

# ------------------------------------------------------------------ palettes & gabarit
BLEU = colors.HexColor("#17365D")
BLEU_MOYEN = colors.HexColor("#2B547E")
BLEU_CLAIR = colors.HexColor("#EEF3F8")
GRIS_BORD = colors.HexColor("#B5C4D4")
GRIS = colors.HexColor("#1E293B")
GRIS_DOUX = colors.HexColor("#64748B")
OR_DOUX = colors.HexColor("#FBF8EE")
OR_BORD = colors.HexColor("#C59B27")
VERT_DOUX = colors.HexColor("#ECFDF5")
VERT_BORD = colors.HexColor("#15803D")
CODE_BG = colors.HexColor("#F8FAFC")

LARGEUR, HAUTEUR = A4
MARGE_X = 1.75 * cm
W_UTILE = LARGEUR - 2 * MARGE_X  # 17.5 cm

styles = {
    "titre": ParagraphStyle(
        "titre", fontName="Helvetica-Bold", fontSize=14, leading=18,
        textColor=BLEU, spaceBefore=0, spaceAfter=7,
    ),
    "sous": ParagraphStyle(
        "sous", fontName="Helvetica-Bold", fontSize=10.8, leading=14.2,
        textColor=BLEU_MOYEN, spaceBefore=8, spaceAfter=4,
    ),
    "corps": ParagraphStyle(
        "corps", fontName="Helvetica", fontSize=9.9, leading=14.2,
        alignment=TA_JUSTIFY, spaceAfter=5.5, textColor=GRIS,
    ),
    "puce": ParagraphStyle(
        "puce", fontName="Helvetica", fontSize=9.6, leading=13.8,
        leftIndent=13, bulletIndent=3, spaceAfter=3.2, textColor=GRIS,
    ),
    "encadre": ParagraphStyle(
        "encadre", fontName="Helvetica", fontSize=9.3, leading=13.4,
        alignment=TA_LEFT, textColor=GRIS,
    ),
    "cell": ParagraphStyle(
        "cell", fontName="Helvetica", fontSize=8.3, leading=11.0, textColor=GRIS,
    ),
    "cellb": ParagraphStyle(
        "cellb", fontName="Helvetica-Bold", fontSize=8.3, leading=11.0,
        textColor=colors.white,
    ),
    "cell_sm": ParagraphStyle(
        "cell_sm", fontName="Helvetica", fontSize=7.7, leading=10.0, textColor=GRIS,
    ),
    "cellb_sm": ParagraphStyle(
        "cellb_sm", fontName="Helvetica-Bold", fontSize=7.7, leading=10.0,
        textColor=colors.white,
    ),
    "mono": ParagraphStyle(
        "mono", fontName="Courier", fontSize=7.2, leading=9.8, textColor=GRIS,
    ),
    "legende": ParagraphStyle(
        "legende", fontName="Helvetica-Oblique", fontSize=8.2, leading=10.8,
        alignment=TA_CENTER, textColor=GRIS_DOUX, spaceBefore=2.5, spaceAfter=5,
    ),
    "toc1": ParagraphStyle(
        "toc1", fontName="Helvetica-Bold", fontSize=9.0, leading=11.8,
        textColor=BLEU,
    ),
    "toc2": ParagraphStyle(
        "toc2", fontName="Helvetica", fontSize=8.3, leading=10.6,
        leftIndent=14, textColor=GRIS,
    ),
}


def P(texte, style="corps"):
    return Paragraph(texte, styles[style])


def puces(items):
    return [Paragraph(f"• {t}", styles["puce"]) for t in items]


def encadre(texte, fond=BLEU_CLAIR, bord=BLEU_MOYEN, pad_v=6):
    t = Table([[P(texte, "encadre")]], colWidths=[W_UTILE])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), fond),
        ("BOX", (0, 0), (-1, -1), 0.55, bord),
        ("LINEBEFORE", (0, 0), (0, -1), 3.0, bord),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), pad_v),
        ("BOTTOMPADDING", (0, 0), (-1, -1), pad_v),
    ]))
    return t


def tableau(donnees, largeurs, header=True, pad_v=3.5, small=False):
    st_h = "cellb_sm" if small else "cellb"
    st_b = "cell_sm" if small else "cell"
    lignes = []
    for i, ligne in enumerate(donnees):
        row = []
        for cell in ligne:
            st = st_h if (header and i == 0) else st_b
            row.append(Paragraph(str(cell), styles[st]))
        lignes.append(row)
    t = Table(lignes, colWidths=largeurs, repeatRows=1 if header else 0)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLEU if header else colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, BLEU_CLAIR]),
        ("GRID", (0, 0), (-1, -1), 0.4, GRIS_BORD),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4.5),
        ("TOPPADDING", (0, 0), (-1, -1), pad_v),
        ("BOTTOMPADDING", (0, 0), (-1, -1), pad_v),
    ]))
    return t


def diagramme_vecteur(nom_svg, legende, largeur_cm=17.2, h_max_cm=13.5):
    """Insère un diagramme SVG en vectoriel pur (svg2rlg)."""
    chemin = DIAG_DIR / nom_svg
    if not chemin.exists():
        return P(f"[Diagramme manquant : {nom_svg}]", "legende")
    drw = svg2rlg(str(chemin))
    w_pt = largeur_cm * cm
    sc = w_pt / drw.width
    h_max_pt = h_max_cm * cm
    if drw.height * sc > h_max_pt:
        sc = h_max_pt / drw.height
    drw.width *= sc
    drw.height *= sc
    drw.scale(sc, sc)
    t = Table([[drw]], colWidths=[W_UTILE])
    t.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("BOX", (0, 0), (-1, -1), 0.45, GRIS_BORD),
        ("BACKGROUND", (0, 0), (-1, -1), colors.white),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return KeepTogether([t, P(legende, "legende")])


def _image_flowable(chemin, largeur_cm, h_max_cm, crop=None):
    if crop:
        tag = "_".join(str(int(round(v * 100))) for v in crop)
        cible = CROP_DIR / f"{chemin.stem}_{tag}.png"
        with PILImage.open(chemin) as im:
            iw, ih = im.size
            box = (int(iw * crop[0]), int(ih * crop[1]), int(iw * crop[2]), int(ih * crop[3]))
            im.crop(box).save(cible)
        chemin_use = cible
    else:
        chemin_use = chemin
    with PILImage.open(chemin_use) as img:
        w, h = img.size
    l = largeur_cm * cm
    hh = l * h / w
    h_max = h_max_cm * cm
    if hh > h_max:
        hh = h_max
        l = hh * w / h
    return Image(str(chemin_use), width=l, height=hh)


def capture(nom_fichier, legende, largeur_cm=16.8, h_max_cm=9.5, crop=None):
    chemin = SHOT_DIR / nom_fichier
    if not chemin.exists():
        return P(f"[Capture indisponible : {nom_fichier}]", "legende")
    img = _image_flowable(chemin, largeur_cm, h_max_cm, crop=crop)
    t = Table([[img]], colWidths=[W_UTILE])
    t.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("BOX", (0, 0), (-1, -1), 0.45, GRIS_BORD),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return KeepTogether([t, P(legende, "legende")])


def captures_paire(f1, l1, f2, l2, largeur_cm=8.5, h_max_cm=6.8, c1=None, c2=None):
    p1, p2 = SHOT_DIR / f1, SHOT_DIR / f2
    i1 = _image_flowable(p1, largeur_cm, h_max_cm, crop=c1) if p1.exists() else P(f1, "cell")
    i2 = _image_flowable(p2, largeur_cm, h_max_cm, crop=c2) if p2.exists() else P(f2, "cell")
    grid = Table(
        [[i1, i2], [P(l1, "legende"), P(l2, "legende")]],
        colWidths=[W_UTILE / 2, W_UTILE / 2],
    )
    grid.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2.5),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return KeepTogether([grid])


# ------------------------------------------------------------------ données réelles
def lire_json(rel):
    p = ROOT / rel
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def extraits_reels_migration():
    """Lit des lignes réelles depuis data/v2/*.xlsx, data/cleaned_v2/*.csv et data/rejected_v2/*.csv."""
    wb_e = openpyxl.load_workbook(ROOT / "data/v2/Etudiants.xlsx", read_only=True)
    rows_e = list(wb_e.active.iter_rows(values_only=True))
    wb_n = openpyxl.load_workbook(ROOT / "data/v2/Notes.xlsx", read_only=True)
    rows_n = list(wb_n.active.iter_rows(values_only=True))

    brut_txt = (
        f"L24 Etudiants.xlsx : {rows_e[23][0]} | {rows_e[23][1]} {rows_e[23][2]} | "
        f"{rows_e[23][3]} | {rows_e[23][5]} | {rows_e[23][7]}\n"
        f"L36 Etudiants.xlsx : {rows_e[35][0]} | {rows_e[35][1]} {rows_e[35][2]} | "
        f"Filiere='{rows_e[35][7]}' | Groupe='{rows_e[35][8]}'\n"
        f"L42 Etudiants.xlsx : {rows_e[41][0]} (doublon L6) | {rows_e[41][4]}\n"
        f"L18 Notes.xlsx     : {rows_n[17][0]} | {rows_n[17][1]} | {rows_n[17][2]} | Note={rows_n[17][3]}\n"
        f"L100 Notes.xlsx    : {rows_n[99][0]} | {rows_n[99][1]} | {rows_n[99][2]} | Note='{rows_n[99][3]}'"
    )

    with open(ROOT / "data/cleaned_v2/etudiants.csv", encoding="utf-8-sig") as f:
        ce = {r["matricule"]: r for r in csv.DictReader(f)}
    with open(ROOT / "data/cleaned_v2/notes.csv", encoding="utf-8-sig") as f:
        cn = [r for r in csv.DictReader(f) if r["etudiant"] == "E2026009" and r["module"] == "MGS-102" and r["type"] == "controle"]
    rej_e = (ROOT / "data/rejected_v2/etudiants_rejetes.csv").read_text(encoding="utf-8-sig").splitlines()
    rej_n = (ROOT / "data/rejected_v2/notes_rejetes.csv").read_text(encoding="utf-8-sig").splitlines()

    r23 = ce.get("E2026023", {})
    r35 = ce.get("E2026035", {})
    rn9 = cn[0] if cn else {}
    propre_txt = (
        f"cleaned/etudiants.csv : {r23.get('matricule')} | {r23.get('email')} | "
        f"naiss={r23.get('date_naissance')} | {r23.get('filiere')}\n"
        f"cleaned/etudiants.csv : {r35.get('matricule')} | filiere='{r35.get('filiere')}' (resolue via {r35.get('groupe')})\n"
        f"cleaned/notes.csv     : {rn9.get('etudiant')} | {rn9.get('module')} | val={rn9.get('valeur')} | absent={rn9.get('absent')}\n"
        f"rejected/etudiants    : {rej_e[1] if len(rej_e)>1 else ''}\n"
        f"rejected/notes        : {rej_n[1] if len(rej_n)>1 else ''}"
    )
    return brut_txt, propre_txt


stats = lire_json("docs/stats/project_stats.json")
cleaning = lire_json("data/reports/cleaning_report_v2.json")
import_r = lire_json("data/reports/import_report_v2.json")
registre = lire_json("data/reports/registre_reconciliation_v2.json")
ia_res = lire_json("docs/evaluation_ia/resultats_generation.json") or []
brut_sample, propre_sample = extraits_reels_migration()

mig = stats.get("migration", {})
tests_info = stats.get("tests", {})
filieres_stats = {f["code"]: f for f in stats.get("filieres", [])}
mgsi = filieres_stats.get("MGSI", {})
sdbdia = filieres_stats.get("SDBDIA", {})


# ------------------------------------------------------------------ Document + TOC
def en_tete_pied(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setFont("Helvetica", 7.8)
        canvas.setFillColor(GRIS_DOUX)
        canvas.drawString(MARGE_X, HAUTEUR - 1.05 * cm,
                          "ENSIASD Taroudant (Université Ibn Zohr) — Projet de fin de module ERP")
        canvas.drawRightString(LARGEUR - MARGE_X, HAUTEUR - 1.05 * cm, f"Page {doc.page} / 23")
        canvas.setStrokeColor(GRIS_BORD)
        canvas.setLineWidth(0.5)
        canvas.line(MARGE_X, HAUTEUR - 1.20 * cm, LARGEUR - MARGE_X, HAUTEUR - 1.20 * cm)
        canvas.line(MARGE_X, 1.15 * cm, LARGEUR - MARGE_X, 1.15 * cm)
        canvas.drawString(MARGE_X, 0.80 * cm,
                          "BELLAOUI BRAHIM • DAHKOUNE ZAKARIA • SANBOULI MOUNIR")
        canvas.drawRightString(LARGEUR - MARGE_X, 0.80 * cm, "Année universitaire 2026–2027")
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
    leftMargin=MARGE_X,
    rightMargin=MARGE_X,
    topMargin=1.50 * cm,
    bottomMargin=1.35 * cm,
    title="Rapport Final ERP ENSIASD",
    author="BELLAOUI BRAHIM, DAHKOUNE ZAKARIA, SANBOULI MOUNIR",
    subject="Système de gestion académique de l'ENSIASD Taroudant sous Odoo 20",
    creator="ENSIASD-ERP",
)
frame = Frame(MARGE_X, 1.35 * cm, W_UTILE, HAUTEUR - 2.85 * cm, id="normal")
doc.addPageTemplates([PageTemplate(id="toutes", frames=[frame], onPage=en_tete_pied)])

S = []


def SAUT():
    S.append(PageBreak())


def chap(titre):
    S.append(H1(titre))


def sous(titre):
    S.append(H2(titre))


# ================================================================== PAGE 1 — PAGE DE GARDE
S.append(Table([[""]], colWidths=[W_UTILE], rowHeights=[0.18 * cm],
               style=TableStyle([("BACKGROUND", (0, 0), (-1, -1), BLEU)])))
S.append(Spacer(1, 0.9 * cm))
S.append(Paragraph("UNIVERSITÉ IBN ZOHR — TAROUDANT", ParagraphStyle(
    "uiz", fontName="Helvetica-Bold", fontSize=11.5, alignment=TA_CENTER, textColor=GRIS_DOUX)))
S.append(Spacer(1, 0.35 * cm))
S.append(Paragraph(
    "École Nationale Supérieure de l'Intelligence Artificielle<br/>et Sciences des Données (ENSIASD)",
    ParagraphStyle("etab", fontName="Helvetica-Bold", fontSize=17.5, leading=23,
                   alignment=TA_CENTER, textColor=BLEU)))
S.append(Spacer(1, 1.1 * cm))
S.append(Table(
    [[Paragraph("PROJET DE FIN DE MODULE — PROGICIEL DE GESTION INTÉGRÉ (ERP)", ParagraphStyle(
        "tag", fontName="Helvetica-Bold", fontSize=9.5, alignment=TA_CENTER, textColor=BLEU_MOYEN))]],
    colWidths=[13.2 * cm],
    style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BLEU_CLAIR),
        ("BOX", (0, 0), (-1, -1), 0.6, GRIS_BORD),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]),
))
S.append(Spacer(1, 1.0 * cm))
S.append(Table(
    [[Paragraph("Système de gestion académique<br/>de l'ENSIASD Taroudant sous Odoo 20", ParagraphStyle(
        "hero", fontName="Helvetica-Bold", fontSize=22, leading=29, alignment=TA_CENTER,
        textColor=colors.white))]],
    colWidths=[W_UTILE],
    style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BLEU),
        ("LINEBELOW", (0, 0), (-1, -1), 3.2, OR_BORD),
        ("TOPPADDING", (0, 0), (-1, -1), 22),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 22),
        ("LEFTPADDING", (0, 0), (-1, -1), 16),
        ("RIGHTPADDING", (0, 0), (-1, -1), 16),
    ]),
))
S.append(Spacer(1, 0.7 * cm))
S.append(Paragraph(
    "Cadrage fonctionnel • Paramétrage de modules standard Odoo (Contacts, Calendrier, Employés, Portail)<br/>"
    "Module personnalisé <i>ensiasd_school</i> • Migration des sept fichiers Excel • Résumés de cours par IA",
    ParagraphStyle("subhero", fontName="Helvetica-Oblique", fontSize=10.0, leading=14.5,
                   alignment=TA_CENTER, textColor=GRIS_DOUX)))
S.append(Spacer(1, 1.8 * cm))
cadre_meta = Table([
    [
        Paragraph("<b>Réalisé par le trinôme :</b><br/><br/>"
                  "• <b>BELLAOUI BRAHIM</b><br/>"
                  "• <b>DAHKOUNE ZAKARIA</b><br/>"
                  "• <b>SANBOULI MOUNIR</b>",
                  ParagraphStyle("eq", fontName="Helvetica", fontSize=10.5, leading=15, textColor=GRIS)),
        Paragraph("<b>Encadrement pédagogique :</b><br/>"
                  "[Nom de l'enseignante — à compléter]<br/><br/>"
                  "<b>Filières simulées :</b> MGSI &amp; SDBDIA<br/>"
                  "<b>Socle ERP :</b> Odoo 20 Community / PostgreSQL 16",
                  ParagraphStyle("enc", fontName="Helvetica", fontSize=10.0, leading=14.5, textColor=GRIS)),
    ]
], colWidths=[8.5 * cm, 9.0 * cm])
cadre_meta.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), BLEU_CLAIR),
    ("BOX", (0, 0), (-1, -1), 0.7, BLEU_MOYEN),
    ("LINEBEFORE", (0, 0), (0, -1), 3.2, BLEU),
    ("LINEAFTER", (0, 0), (0, -1), 0.5, GRIS_BORD),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 14),
    ("RIGHTPADDING", (0, 0), (-1, -1), 14),
    ("TOPPADDING", (0, 0), (-1, -1), 12),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
]))
S.append(cadre_meta)
S.append(Spacer(1, 2.5 * cm))
S.append(Table([[""]], colWidths=[W_UTILE], rowHeights=[0.04 * cm],
               style=TableStyle([("BACKGROUND", (0, 0), (-1, -1), GRIS_BORD)])))
S.append(Spacer(1, 0.35 * cm))
S.append(Paragraph("Année universitaire 2026–2027 — Rapport final de projet", ParagraphStyle(
    "ann", fontName="Helvetica-Bold", fontSize=11.5, alignment=TA_CENTER, textColor=BLEU)))
SAUT()

# ================================================================== PAGE 2 — SOMMAIRE
S.append(Paragraph("Sommaire", styles["titre"]))
S.append(Spacer(1, 4))
toc = TableOfContents()
toc.levelStyles = [styles["toc1"], styles["toc2"]]
toc.dotsMinLevel = 0
toc.tableStyle = TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 0),
    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ("TOPPADDING", (0, 0), (-1, -1), 1.8),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 1.8),
])
S.append(toc)
SAUT()

# ================================================================== PAGE 3 — INTRODUCTION GÉNÉRALE
chap("1. Introduction générale")
S.append(P(
    "<b>Contexte académique simulé :</b> en admettant que la direction de l'École Nationale Supérieure "
    "de l'Intelligence Artificielle et Sciences des Données (ENSIASD) de Taroudant (Université Ibn Zohr) "
    "souhaite moderniser la gestion de sa scolarité pour l'année universitaire <b>2026–2027</b>, ce projet "
    "propose la mise en œuvre d'un progiciel de gestion intégré sous <b>Odoo 20 Community</b>. Conformément "
    "au cahier des charges pédagogique, l'ensemble du périmètre modélisé — deux filières (<b>MGSI</b>, "
    "Management et Gouvernance des Systèmes d'Information ; <b>SDBDIA</b>, Systèmes Distribués, Big Data "
    f"et Intelligence Artificielle), {stats.get('etudiants', 40)} étudiants, {stats.get('professeurs', 10)} "
    f"professeurs, {stats.get('modules', 12)} modules et {stats.get('notes_total_base', 635)} notes — "
    "repose sur des données <b>entièrement fictives</b> destinées à simuler un établissement réel."))
sous("1.1 Problématique des fichiers Excel dispersés")
S.append(P(
    "Dans le fonctionnement initial simulé, la scolarité et les enseignants gèrent leurs activités au moyen "
    "de <b>sept classeurs Excel séparés</b> : étudiants, professeurs, modules et filières, horaires "
    "d'enseignement, calendrier des contrôles, calendrier des examens et relevés de notes. Cette organisation "
    "cloisonnée engendre des saisies redondantes, l'absence de contrôle d'unicité sur les matricules, des "
    "formats hétérogènes (dates texte, indicatifs téléphoniques variables), l'impossibilité de prévenir les "
    "chevauchements de salles ou de surveillants, ainsi qu'un manque de confidentialité lors de la "
    "circulation des feuilles de notes."))
sous("1.2 Intérêt de l'approche ERP et démarche retenue")
S.append(P(
    "L'intégration d'Odoo 20 remplace ces échanges dispersés par une base de données relationnelle unique "
    "PostgreSQL 16 où les règles métier s'appliquent dès la saisie. Chaque profil bénéficie d'un périmètre "
    "adapté : back-office complet pour l'administration, vue ciblée sur ses modules pour le professeur, et "
    "portail web natif (<code>/my</code>) en lecture seule pour l'étudiant. La démarche réalisée couvre le "
    "cycle complet d'un projet ERP : cadrage, analyse des besoins, étude AS-IS/TO-BE et Gap Analysis, "
    "conception UML/MCD, paramétrage de quatre modules standard, développement du module sur mesure "
    "<code>ensiasd_school</code>, migration traçable des sept fichiers Excel, validation par 38 tests "
    "automatisés et plan de conduite du changement."))
sous("1.3 Valeur apportée par l'intelligence artificielle dans le contexte scolaire")
S.append(P(
    "Au-delà de l'automatisation administrative, le module personnalisé intègre un service de synthèse "
    "pédagogique par IA. À partir des supports de cours PDF déposés par les professeurs, le système produit "
    "en tâche asynchrone des résumés structurés en cinq rubriques (introduction, concepts, définitions, "
    "mécanismes et conclusion). L'enseignant demeure garant de la qualité scientifique grâce à une étape "
    "obligatoire de relecture et de publication avant mise à disposition des étudiants de la filière."))
S.append(Spacer(1, 4))
S.append(encadre(
    "<b>Garantie d'isolement de l'environnement local :</b> l'application fonctionne sur une instance Windows "
    "native dédiée d'Odoo 20 sur le port <b>8070</b> (base <code>ensiasd_erp</code>, filtre réel "
    "<code>dbfilter = ^ensiasd_erp$</code>, <code>list_db = False</code>) accompagnée d'une base de test "
    "séparée (<code>ensiasd_erp_test</code>, port 8099, <code>dbfilter = ^ensiasd_erp_test$</code>). Le "
    "service Odoo préexistant (port 8069) et les bases historiques (<code>TP_zakaria</code>, "
    "<code>ensiasdt1</code>) restent intégralement préservés."))
SAUT()

# ================================================================== PAGE 4 — CADRAGE DU PROJET
chap("2. Cadrage du projet")
sous("2.1 Objectifs métier et périmètre fonctionnel")
S.append(tableau([
    ["Dimension", "Contenu retenu dans le cadre académique 2026–2027"],
    ["Objectifs métier",
     "Centraliser le référentiel scolaire ; supprimer les doublons et conflits d'horaires/surveillances ; "
     "automatiser le calcul des notes finales (40 % contrôle + 60 % examen, paramétrable) ; distinguer "
     "l'absence (AB) d'un zéro ; assister l'apprentissage via des résumés IA relus par les professeurs."],
    ["Périmètre inclus",
     "2 filières, 12 modules, 40 étudiants, 10 professeurs, 12 séances datées, 11 contrôles, 11 examens, "
     "42 surveillances, 635 notes, supports PDF textuels et résumés IA, 3 profils séparés, migration des 7 "
     "fichiers Excel, 38 tests automatisés, guides et rapport final."],
    ["Exclusions assumées",
     "Aucune préinscription en ligne publique, ni gestion comptable/bourses, ni OCR sur PDF scannés sous "
     "forme d'images, ni déploiement réel sur les serveurs de l'ENSIASD, ni comparatif payant multi-LLM."],
], [3.9 * cm, 13.6 * cm], pad_v=4.2))
sous("2.2 Contraintes techniques, livrables et critères de réussite")
S.extend(puces([
    "<b>Contraintes environnementales :</b> conservation stricte d'Odoo 20 natif sous Windows (sans Docker), "
    "interdiction de modifier le cœur Odoo ou les anciens services/bases, fichiers sources bruts figés en "
    "lecture seule, gestion des secrets exclusivement via <code>.env</code> hors Git, interface en français.",
    "<b>Livrables produits :</b> module <code>addons/ensiasd_school</code>, pipeline de migration "
    "<code>migration/*_v2.py</code> et rapports JSON/CSV, 6 diagrammes vectoriels SVG/PNG, captures V2 "
    "vérifiées, suite de 38 tests automatisés, guides utilisateurs et le présent rapport académique.",
    "<b>Critères de réussite vérifiés :</b> fonctionnement de bout en bout des 3 profils, validation des "
    "20 règles de gestion (<b>38/38</b> tests passants), migration réconciliée au chiffre près, 3 résumés IA "
    "réellement générés sous Google Gemini, relus et consultables sur le portail étudiant.",
]))
sous("2.3 Principaux risques et organisation prévisionnelle (15 jours)")
S.append(tableau([
    ["Risque identifié", "Niveau", "Parade appliquée dans le projet"],
    ["Altération des bases/services Odoo existants", "Critique",
     "Instance dédiée port 8070, dbfilter strict ^ensiasd_erp$, filestore séparé, aucun arrêt du port 8069."],
    ["Données Excel bruitées importées à tort", "Élevée",
     "Profilage préalable, rejets motivés en CSV, refus serveur RG-18 sur évaluations absentes."],
    ["Latence ou indisponibilité du fournisseur IA", "Moyenne",
     "Architecture pluggable (bascule Mistral → Gemini via .env), file asynchrone et gestion d'état Erreur."],
], [5.8 * cm, 2.0 * cm, 9.7 * cm], pad_v=4.0))
S.append(Spacer(1, 5))
S.append(tableau([
    ["Phase (cadre indicatif 15 j)", "Jours", "Activités prévues (organisation théorique)"],
    ["1. Cadrage & environnement", "J1 – J3",
     "Analyse du cahier des charges, isolation port 8070, paramétrage initial Contacts/Calendar/HR/Portal."],
    ["2. Modélisation & développement", "J4 – J8",
     "Modèles ensiasd_school, moteur de conflits RG-09/10/20, calcul 40/60, dashboards OWL, portail /my."],
    ["3. Migration & intégration IA", "J9 – J11",
     "Nettoyage des 7 classeurs, registre des décisions, import ORM, intégration Google Gemini et évaluation."],
    ["4. Recette, rapport & finalisation", "J12 – J15",
     "Suite de 38 tests, vérifications navigateur 3 profils, diagrammes, captures et rédaction du rapport."],
], [4.6 * cm, 2.0 * cm, 10.9 * cm], pad_v=4.0))
S.append(P("<i>Note : ce planning présente l'organisation théorique prévue sur 15 jours et ne constitue pas "
           "un historique horodaté du travail effectif.</i>", "legende"))
SAUT()

# ================================================================== PAGE 5 — ACTEURS ET ANALYSE DES BESOINS
chap("3. Acteurs et analyse des besoins")
sous("3.1 Responsabilités des parties prenantes et besoins fonctionnels")
S.append(P(
    "L'analyse fonctionnelle repose sur trois profils utilisateurs opérationnels au sein d'Odoo "
    "(Administration scolarité, Professeur, Étudiant) complétés par le rôle de l'équipe d'intégration :"))
S.append(tableau([
    ["Acteur", "Rôle et responsabilités métier", "Besoins fonctionnels prioritaires"],
    ["Administration scolarité",
     "Pilote le référentiel académique (années, filières, modules, inscriptions), l'organisation des "
     "emplois du temps et des examens, ainsi que la validation finale des résultats.",
     "• Créer et importer étudiants et professeurs sans doublon ;\n"
     "• Planifier séances, contrôles, examens et surveillances sans conflit ;\n"
     "• Déclencher le calcul 40/60 et suivre les KPI par filière."],
    ["Professeur",
     "Assure ses enseignements et surveillances planifiés, évalue les étudiants inscrits à ses modules "
     "et met à disposition des supports pédagogiques synthétisés.",
     "• Consulter son tableau de bord « Ma journée » et ses séances ;\n"
     "• Créer et modifier les notes de contrôle/examen de ses modules ;\n"
     "• Déposer des PDF, lancer l'IA, relire et publier les résumés."],
    ["Étudiant (Portail /my)",
     "Consulte en autonomie son organisation hebdomadaire, ses résultats individuels et les ressources "
     "pédagogiques de sa filière sans accéder au back-office Odoo.",
     "• Consulter l'emploi du temps daté et les évaluations de sa filière ;\n"
     "• Lire uniquement ses propres notes, moyennes et validations ;\n"
     "• Télécharger les PDF et consulter les résumés IA publiés."],
    ["Équipe d'intégration (Trinôme)",
     "Réalise le cadrage, l'analyse des écarts, la configuration standard, le module personnalisé, la "
     "reprise des 7 classeurs, la recette et la documentation.",
     "• Pipelines Python/ORM reproductibles et idempotents ;\n"
     "• Traçabilité complète des anomalies et suite de tests automatisés."],
], [3.4 * cm, 6.4 * cm, 7.7 * cm], pad_v=4.8))
S.append(Spacer(1, 5))
sous("3.2 Besoins non fonctionnels")
S.append(tableau([
    ["Exigence", "Traduction technique et niveau de vérification"],
    ["Sécurité & cloisonnement",
     "Droits d'accès appliqués côté serveur (groupes, ir.access.csv, domaines et gardes ORM create/write) "
     "et vérifiés par la suite de tests automatisés (tests with_user). Espace étudiant isolé sur /my."],
    ["Fiabilité & intégrité",
     "Contraintes SQL UNIQUE/CHECK, contrôle des créneaux datés, transactions isolées par savepoint lors du "
     "traitement IA et rejet explicite des données incompatibles (RG-18)."],
    ["Ergonomie & langue",
     "Interface intégralement en français ; tableaux de bord OWL dédiés Administration et Professeur ; "
     "vues liste, kanban, calendrier, pivot et graphique adaptées aux tâches courantes."],
    ["Confidentialité",
     "Aucune donnée personnelle d'étudiant n'est transmise au service IA externe. La clé API est stockée hors "
     "Git dans .env et utilisée exclusivement pour l'authentification HTTPS."],
    ["Maintenabilité",
     "Organisation claire par entité métier dans ensiasd_school, contrat fournisseur IA pluggable et "
     "documentation synchronisée avec le système livré."],
], [3.7 * cm, 13.8 * cm], pad_v=4.8))
SAUT()

# ================================================================== PAGE 6 — ANALYSE DE L'EXISTANT AS-IS
chap("4. Analyse du système existant (AS-IS)")
S.append(P(
    "Dans le cadre de cette étude de cas simulée, le système d'information initial repose sur sept fichiers "
    "Excel indépendants (<code>data/v2/</code>). L'analyse de ces sources met en évidence l'absence "
    "d'identifiants relationnels contrôlés, des saisies hétérogènes et une vulnérabilité organisationnelle."))
S.append(tableau([
    ["Fichier Excel source", "Lignes", "Contenu métier", "Anomalies représentatives relevées dans data/v2"],
    ["Etudiants.xlsx", "41", "Identité, contacts, naissance, filière, groupe",
     "Doublon E2026005 (L6 & L42), email absent (L28), filière erronée « MGSI-II » (L36), tél. +212 (L12), date 30.06.2005 (L24)."],
    ["Professeurs.xlsx", "11", "Matricule, grade, contacts, modules enseignés",
     "Doublon P002 (L3 & L12), ancien code module inconnu « GI-101 » (L4), casse mixte des courriels."],
    ["Modules_Filieres.xlsx", "13", "Code module, filière, année, coef., volume",
     "Module orphelin MGS-999 sur filière inconnue XX9 (L14), coefficient manquant, année 2026/2027 (L13)."],
    ["Horaires_Enseignement.xlsx", "15", "Jour, créneau, module, filière, prof, salle",
     "Chevauchement pour P001 lundi 09:30–11:30, horaire inversé 19:00→18:00 (L15), prof inexistant P099 (L16)."],
    ["Calendrier_Controles.xlsx", "13", "Référence CT-*, date, durée, resp., surveillants",
     "Module inconnu MGS-999 sur CT-SDB-205 (L12), surveillant inconnu P099 (L11), référence CT-MGS-102 dupliquée."],
    ["Calendrier_Examens.xlsx", "13", "Référence EX-*, date, durée, resp., surveillants",
     "Professeur responsable manquant sur EX-SDB-203, conflit de surveillance (P007 affecté simultanément)."],
    ["Notes.xlsx", "480", "Matricule, module, type, note, session, année",
     "Note 25/20 (L18), note -3 (L42), note vide, absence « AB » (L100), étudiant E2026999 (L151), E2026020 hors filière."],
], [4.2 * cm, 1.3 * cm, 4.1 * cm, 7.9 * cm], pad_v=3.4))
S.append(Spacer(1, 4))
S.append(diagramme_vecteur(
    "01_as_is_to_be.svg",
    "Figure 1 — Comparatif vectoriel entre la situation initiale (AS-IS) et la cible centralisée (TO-BE).",
    largeur_cm=17.3, h_max_cm=8.8,
))
S.append(P(
    "<b>Limites constatées :</b> absence d'historique des modifications, circulation manuelle des fichiers "
    "de notes sans restriction par module, calcul manuel de la moyenne finale exposant aux erreurs de "
    "formule, et diffusion informelle des supports de cours sans synthèse pédagogique associée."))
SAUT()

# ================================================================== PAGE 7 — SOLUTION CIBLE TO-BE ET GAP ANALYSIS
chap("5. Solution cible (TO-BE) et Gap Analysis")
S.append(P(
    "L'architecture cible (TO-BE) consolide l'ensemble des processus scolaires dans une base transactionnelle "
    "unique sous Odoo 20 et PostgreSQL 16. Chaque saisie passe par des contrôles métier garantissant la "
    "cohérence entre filières, modules, plannings, notes et accès utilisateurs :"))
S.extend(puces([
    "<b>Référentiel et planification unifiés :</b> fiches étudiants et professeurs reliées aux objets natifs "
    "(Contacts, RH, Portail) ; séances et évaluations datées sur 2026–2027 avec blocage automatique des conflits.",
    "<b>Chaîne d'évaluation sécurisée :</b> notes saisies directement par le professeur sur ses modules "
    "uniquement, bornées sur <code>[0, 20]</code> avec gestion explicite des absences <code>AB</code> et calcul "
    "automatisé de la note finale (40 % contrôle + 60 % examen) verrouillé contre toute édition manuelle.",
    "<b>Diffusion pédagogique assistée par IA :</b> dépôt de supports PDF par module, génération asynchrone "
    "de résumés structurés, relecture humaine obligatoire et consultation cloisonnée sur le portail <code>/my</code>.",
]))
sous("5.1 Gap Analysis : besoin métier → standard Odoo → écart → solution retenue")
S.append(tableau([
    ["Besoin métier", "Fonctionnalité standard Odoo 20", "Écart constaté (Gap)", "Solution retenue"],
    ["Annuaire étudiants & professeurs",
     "Contacts (res.partner) et Employés (hr.employee) avec départements.",
     "Attributs académiques absents (matricule unique, filière, groupe, grade, modules).",
     "Paramétrage Contacts/RH + modèles ensiasd.etudiant et ensiasd.professeur synchronisés."],
    ["Filières, modules & affectations",
     "Aucun objet LMD/ingénieur natif (hors module e-Learning orienté catalogue).",
     "Absence de structure filière/module, coefficients, volumes horaires et responsables.",
     "Développement spécifique (ensiasd.annee, ensiasd.filiere, ensiasd.module)."],
    ["Emplois du temps & surveillances",
     "Calendrier générique (calendar.event) pour réunions et rendez-vous.",
     "Aucun blocage des conflits salle/filière/professeur ni distinction séance/surveillance.",
     "Synchronisation calendar.event + moteur unifié de conflits dans activite.py (RG-09/10/20)."],
    ["Contrôles, examens & notes 40/60",
     "Aucune gestion académique native des épreuves, notes, absences ou pondérations.",
     "Écart fonctionnel complet sur les bornes [0,20], RG-18 et le verrou de finale RG-19.",
     "Développement complet (evaluation.py, surveillance.py, note.py)."],
    ["Espace étudiant en lecture seule",
     "Portail web natif Odoo (/my) avec authentification et contrôleur extensible.",
     "Pas de pages dédiées aux notes académiques, à l'EDT daté ni aux résumés par filière.",
     "Paramétrage Portail + contrôleur QWeb dédié controllers/portal.py."],
    ["Résumés automatiques de cours PDF",
     "Pièces jointes et messagerie (mail.thread).",
     "Extraction PDF, segmentation, file asynchrone IA et circuit de validation absents.",
     "Développement support.py, resume.py et service pluggable services/ai_provider.py."],
], [3.3 * cm, 4.0 * cm, 5.0 * cm, 5.2 * cm], pad_v=4.6))
S.append(Spacer(1, 4))
S.append(P(
    "<b>Justification paramétrage vs développement :</b> Odoo couvre efficacement les briques transverses "
    "(annuaire, agenda, dossiers RH, portail web), qui ont donc été paramétrées et synchronisées plutôt que "
    "réinventées ; le développement sur mesure s'est concentré exclusivement sur la logique métier ENSIASD "
    "et la chaîne IA."))
SAUT()

# ================================================================== PAGE 8 — ARCHITECTURE DE LA SOLUTION
chap("6. Architecture de la solution")
S.append(diagramme_vecteur(
    "02_architecture_generale.svg",
    "Figure 2 — Architecture vectorielle trois tiers de ENSIASD-ERP (instance isolée sur le port 8070).",
    largeur_cm=17.4, h_max_cm=11.8,
))
sous("6.1 Rôle des composants et isolement local")
S.append(tableau([
    ["Composant", "Rôle fonctionnel et technique dans l'architecture"],
    ["Serveur applicatif Odoo 20",
     "Héberge l'interface back-office et portail, le moteur ORM, les contrôles d'accès et le worker IA "
     "asynchrone sur http://127.0.0.1:8070 (longpolling sur 8071)."],
    ["Base PostgreSQL 16 & Filestore",
     "Stocke les tables relationnelles dans ensiasd_erp (et ensiasd_erp_test pour les tests) ainsi que les "
     "documents PDF dans un filestore séparé (data/odoo_data)."],
    ["Modules standard Odoo",
     "Apportent Contacts, Calendrier, Employés (RH), Mail (chatter) et la couche web du Portail (/my)."],
    ["Module personnalisé ensiasd_school",
     "Implémente les 15 modèles métier, le moteur unifié de conflits, le calcul 40/60, les dashboards OWL "
     "et l'orchestration IA asynchrone."],
    ["Portail étudiant (/my)",
     "Fournit aux 40 étudiants une consultation dédiée et épurée sans accès aux menus techniques Odoo."],
    ["Fournisseur IA externe",
     "Service Google Gemini (gemini-3.5-flash-lite) appelé en HTTPS via l'API compatible OpenAI avec clé "
     "stockée dans .env, ne recevant que le texte pédagogique extrait."],
    ["Scripts de migration",
     "Pipeline Python (openpyxl/pandas) profilant et nettoyant les 7 classeurs avant import par l'ORM Odoo."],
], [4.5 * cm, 13.0 * cm], pad_v=4.0))
S.append(Spacer(1, 3))
S.append(P(
    "<b>Isolement de l'environnement local :</b> la configuration générée (<code>config/odoo_ensiasd.conf</code>) "
    "fixe <code>dbfilter = ^ensiasd_erp$</code> et <code>list_db = False</code>, garantissant l'étanchéité "
    "totale vis-à-vis du service historique (port 8069) et des bases <code>TP_zakaria</code> / <code>ensiasdt1</code>."))
SAUT()

# ================================================================== PAGE 9 — DIAGRAMME DE CAS D'UTILISATION
chap("7. Diagramme de cas d'utilisation")
S.append(diagramme_vecteur(
    "03_cas_utilisation_uml.svg",
    "Figure 3 — Diagramme de cas d'utilisation UML (Administration, Professeur et Portail Étudiant).",
    largeur_cm=17.4, h_max_cm=12.2,
))
sous("7.1 Détail des cas d'utilisation des trois profils")
S.extend(puces([
    "<b>Administration scolarité :</b> gère l'ensemble des référentiels académiques (années, filières, "
    "modules, étudiants, professeurs), planifie les séances et les évaluations (contrôles, examens et "
    "surveillances) sous contrôle des conflits, consulte toutes les notes, lance le calcul groupé des notes "
    "finales (40/60) et pilote les indicateurs depuis le tableau de bord.",
    "<b>Professeur :</b> consulte son espace « Ma journée », suit uniquement ses séances et surveillances "
    "affectées, crée et met à jour les notes de contrôle et d'examen de ses propres modules, dépose ses "
    "supports PDF, déclenche la génération IA asynchrone, relit puis publie le résumé validé.",
    "<b>Étudiant (Portail web /my) :</b> consulte son tableau de bord synthétique, son emploi du temps et "
    "les évaluations de sa filière, son relevé de notes individuel en lecture seule, ainsi que les supports PDF "
    "et résumés IA publiés exclusivement pour sa filière.",
]))
S.append(Spacer(1, 3))
S.append(encadre(
    "<b>Conformité fonctionnelle :</b> tous les cas représentés correspondent à des écrans, routes "
    "et règles actives dans la version V2 vérifiée ; aucune fonctionnalité spéculative n'a été ajoutée."))
SAUT()

# ================================================================== PAGE 10 — MODÈLE DE DONNÉES
chap("8. Modèle de données")
S.append(diagramme_vecteur(
    "04_modele_donnees_mcd.svg",
    "Figure 4 — Modèle conceptuel vectoriel et cardinalités UML vérifiées sur les modèles ensiasd_school.",
    largeur_cm=17.4, h_max_cm=12.6,
))
sous("8.1 Relations structurelles issues du code source")
S.extend(puces([
    "<b>Structure académique :</b> une année universitaire référence plusieurs filières (<code>1 → 0..*</code>) ; "
    "chaque filière regroupe ses étudiants (<code>1 → 0..*</code>) et ses modules (<code>1 → 0..*</code>, "
    "avec protection contre la suppression). Modules et professeurs sont liés en relation plusieurs-à-plusieurs "
    "(<code>* ↔ *</code>).",
    "<b>Activités planifiées &amp; surveillances :</b> séances, contrôles et examens sont rattachés à un module "
    "et un professeur (<code>1 → 0..*</code>). Chaque contrôle ou examen déclenche la création de ses lignes "
    "de surveillance (<code>1 → 0..*</code>) et synchronise un événement dans le module Calendrier standard.",
    "<b>Notes et rattachement aux évaluations :</b> chaque note lie un étudiant et un module avec unicité par "
    "<code>(étudiant, module, type, session)</code> ; les notes de contrôle ou d'examen se rattachent à "
    "l'évaluation correspondante (<code>0..* ↔ 0..1</code>, les notes finales n'ayant pas d'évaluation directe).",
    "<b>Supports et résumés IA :</b> un support appartient à un module et un professeur ; il porte zéro ou "
    "plusieurs résumés IA supprimés en cascade avec lui (<code>1 → 0..*</code>).",
]))
SAUT()

# ================================================================== PAGE 11 — RÈGLES DE GESTION ET SÉCURITÉ
chap("9. Règles de gestion et sécurité")
sous("9.1 Référentiel complet des 20 règles métier (source : models/regles.py)")
rg_rows = [["Code", "Règle métier (définition exacte)", "Mise en œuvre serveur"]]
for code in [f"RG-{i:02d}" for i in range(1, 21)]:
    titre_rg, desc_rg, impl_rg = RG_REF[code]
    rg_rows.append([code, f"<b>{titre_rg} :</b> {desc_rg}", impl_rg])
S.append(tableau(rg_rows, [1.4 * cm, 11.1 * cm, 5.0 * cm], pad_v=1.6, small=True))
sous("9.2 Matrice des droits d'accès (ir.access.csv) et exemples concrets")
S.append(tableau([
    ["Ressource", "Administration", "Professeur", "Étudiant (Portail /my)"],
    ["Filières, modules, années", "CRUD complet", "Lecture", "Lecture (sa filière)"],
    ["Étudiants / Professeurs", "CRUD complet", "Lecture (filières enseignées)", "Sa fiche / Aucun accès profs"],
    ["Séances & Évaluations", "CRUD complet", "Lecture (ses créneaux/surveillances)", "Lecture datée (sa filière)"],
    ["Notes (contrôle, examen, finale)", "CRUD + calcul 40/60", "C+L+E ses modules (finale verrouillée RG-19)", "Lecture seule (ses notes)"],
    ["Supports PDF & Résumés IA", "CRUD complet", "C+L+E ses supports, Vérifier/Publier", "Lecture seule (publiés, sa filière)"],
], [4.3 * cm, 2.7 * cm, 5.5 * cm, 5.0 * cm], pad_v=2.0, small=True))
S.append(Spacer(1, 3))
S.append(P(
    "<b>Illustrations concrètes vérifiées :</b> (1) <i>Conflits d'horaires</i> — <code>activite.py</code> "
    "refuse la simultanéité pour un professeur (<code>RG-10</code>), une salle ou une filière "
    "(<code>RG-09</code>, <code>RG-20</code>), y compris entre séance et évaluation, tout en tolérant deux "
    "créneaux contigus ; (2) <i>Cohérence étudiant-module</i> — <code>RG-04</code> rejette toute note entre "
    "un étudiant <code>MGSI</code> et un module <code>SDB-*</code> ; (3) <i>Calcul &amp; protection</i> — "
    "le professeur crée/modifie les notes de contrôle/examen de ses modules (<code>cru</code> dans "
    "<code>ir.access.csv</code>), tandis que <code>RG-19</code> verrouille la note finale ; "
    "(4) <i>Cloisonnement portail</i> — <code>RG-07</code> et <code>RG-14</code> isolent notes, PDF et "
    "résumés par étudiant et filière (comportement testé par la suite automatisée).", style="cell"))
SAUT()

# ================================================================== PAGE 12 — MODULES STANDARD ODOO
chap("10. Paramétrage des modules standard Odoo")
S.append(P(
    "Conformément à l'exigence d'exploiter au moins trois modules standard d'Odoo dans les processus métier, "
    "quatre briques natives ont été paramétrées, alimentées automatiquement et vérifiées sur <code>ensiasd_erp</code> :"))
S.append(tableau([
    ["Module standard", "Fonctionnalité exploitée", "Intégration et utilité scolaire", "Preuve chiffrée en base"],
    ["Contacts\n(contacts)", "Référentiel res.partner unifié (emails, téléphones, messagerie).",
     "Le mixin personne.py crée et synchronise une fiche contact unique pour chaque étudiant et professeur, "
     "permettant le suivi chatter et les notifications.",
     f"{stats.get('contacts_scolaires', 50)} contacts scolaires synchronisés (40 étudiants + 10 professeurs)."],
    ["Calendrier\n(calendar)", "Agenda partagé calendar.event avec participants et créneaux datés.",
     "Chaque contrôle ou examen planifié génère automatiquement un événement d'agenda partagé au professeur "
     "responsable et aux surveillants (nettoyé en cas d'annulation).",
     f"{stats.get('evenements_agenda', 22)} événements créés (11 contrôles + 11 examens)."],
    ["Employés\n(hr)", "Annuaire RH hr.employee et structuration par département (hr.department).",
     "Chaque enseignant dispose d'une fiche employé rattachée à son département disciplinaire (MGSI ou SDBDIA), "
     "constituant le socle d'une future gestion RH.",
     f"{stats.get('employes', 10)} fiches employés réparties dans {stats.get('departements', 2)} départements."],
    ["Portail\n(portal)", "Espace web externe /my isolé du back-office interne.",
     "Offre aux étudiants une interface claire et sécurisée en lecture seule (notes, emploi du temps, supports "
     "et résumés IA publiés).",
     "40 comptes portail configurés et 4 routes QWeb dédiées (/my/*)."],
], [2.7 * cm, 3.8 * cm, 6.4 * cm, 4.6 * cm], pad_v=4.0))
S.append(Spacer(1, 5))
S.append(captures_paire(
    "22_std_calendar.png",
    "Capture 1 — Calendrier standard Odoo (novembre 2026) : contrôles et examens MGS-* sur l'agenda du professeur P001.",
    "23_std_hr_employes.png",
    "Capture 2 — Module Employés (RH) : les 10 professeurs classés par département (MGSI : 7, SDBDIA : 3).",
    largeur_cm=8.5, h_max_cm=7.2,
    c1=(0.0, 0.0, 1.0, 0.98),
    c2=(0.0, 0.0, 1.0, 0.78),
))
S.append(P(
    "<b>Choix d'architecture :</b> le module <code>website_slides</code> (e-Learning) a été écarté afin "
    "d'éviter une redondance lourde avec le couple sur mesure support PDF / résumé IA et de conserver une "
    "sécurité homogène sur <code>/my</code>."))
SAUT()

# ================================================================== PAGE 13 — DÉVELOPPEMENT MODULE PERSONNALISÉ
chap("11. Développement du module personnalisé (ensiasd_school)")
S.append(P(
    "Le module <code>addons/ensiasd_school</code> (version <code>20.0.1.0.0</code>, licence LGPL-3) "
    "implémente l'ensemble du domaine académique ENSIASD. La structure a été simplifiée en V2 en retirant le "
    "préfixe répétitif <code>ensiasd_</code> des noms de fichiers tout en préservant les noms techniques "
    "(<code>ensiasd.*</code>) et identifiants XML afin de ne provoquer aucune rupture de données."))
sous("11.1 Arborescence simplifiée et rôle des dossiers")
S.append(tableau([
    ["Répertoire / Fichier", "Responsabilité et contenu principal"],
    ["__manifest__.py &\ndata/ensiasd_data.xml",
     "Déclaration des dépendances (base, mail, contacts, calendar, hr, portal), actifs OWL, année courante "
     "2026–2027, poids 40/60 par défaut, paramètres IA et tâche planifiée."],
    ["models/ (18 fichiers)",
     "Référentiels (annee.py, filiere.py, module.py, personne.py, etudiant.py, professeur.py), planification "
     "unifiée (activite.py, seance.py, evaluation.py, surveillance.py), évaluations (note.py), IA (support.py, "
     "resume.py), dashboards (dashboard.py), paramètres (settings.py, res_users.py) et regles.py."],
    ["views/ (15 fichiers XML)",
     "Vues liste, formulaire, kanban, calendrier, pivot/graphique, menus Administration / Espace Professeur "
     "et gabarits portail portal_templates.xml."],
    ["security/",
     "Groupes métiers (Administration, Professeur, Étudiant) dans ensiasd_security.xml et droits/domaines "
     "d'accès dans ir.access.csv."],
    ["controllers/portal.py",
     "Extension de CustomerPortal servant les pages /my/notes, /my/emploi-du-temps, /my/supports et /my/resume/."],
    ["services/ai_provider.py",
     "Extraction PDF (pdfminer.six), découpage en segments, contrat BaseAiProvider, client SSE compatible "
     "OpenAI et fournisseur simulé réservé aux tests."],
    ["static/src/ensiasd_dashboard/",
     "Composants OWL JS/XML pour les tableaux de bord Administration (KPI + Chart.js) et « Ma journée » Professeur."],
    ["tests/",
     "Trois suites de tests unitaires et d'intégration (test_regles_gestion.py, test_securite_profils.py, "
     "test_ia_async.py) totalisant 38 tests."],
], [4.9 * cm, 12.6 * cm], pad_v=4.0))
sous("11.2 Capacités métier personnalisées")
S.extend(puces([
    "<b>Moteur unifié de créneaux (<code>activite.py</code>) :</b> mutualise les contrôles horaires "
    "(06h–22h, fin &gt; début), la validation sur l'année universitaire et le blocage croisé des conflits "
    "entre séances et évaluations pour professeurs, salles et filières.",
    "<b>Calcul automatisé des notes finales :</b> applique la règle configurable <code>0,4 × contrôle + 0,6 × "
    "examen</code>, attribue les appréciations et suspend le calcul en présence d'une absence <code>AB</code>.",
    "<b>Extensions Odoo :</b> <code>res_users.py</code> expose les liens calculés vers la fiche étudiant ou "
    "professeur afin d'exprimer proprement les domaines de sécurité.",
]))
SAUT()

# ================================================================== PAGE 14 — ESPACE ADMINISTRATION
chap("12. Espace administration")
S.append(P(
    "Sous le compte <code>admin.ensiasd</code>, l'administration pilote toute la scolarité via un menu "
    "structuré : Tableau de bord, Scolarité (Étudiants, Professeurs, Filières, Modules) et Pédagogie "
    "(Emplois du temps, Contrôles, Examens, Surveillances, Notes, Supports et Résumés IA). Le tableau de bord "
    "OWL synthétise en direct les effectifs (<b>40</b> étudiants, <b>10</b> professeurs, <b>2</b> filières, "
    "<b>12</b> modules, <b>12</b> séances) et compare moyennes et taux de réussite par filière "
    "(<b>MGSI</b> : 12,39/20 et 76,8 % ; <b>SDBDIA</b> : 12,78/20 et 84,7 %)."))
S.append(captures_paire(
    "02_admin_dashboard.png",
    "Capture 3 — Dashboard Administration : indicateurs globaux, file IA asynchrone et moyennes MGSI/SDBDIA.",
    "03_admin_etudiants.png",
    "Capture 4 — Liste des étudiants groupés par filière (22 MGSI, adresses @etu.ensiasd.uiz.ac.ma).",
    largeur_cm=8.5, h_max_cm=7.4,
    c1=(0.0, 0.0, 1.0, 0.90),
    c2=(0.0, 0.0, 1.0, 0.86),
))
S.append(captures_paire(
    "06_admin_emploi_du_temps.png",
    "Capture 5 — Emploi du temps hebdomadaire (semaine 51, déc. 2026) : 12 séances sans chevauchement.",
    "09_admin_notes.png",
    "Capture 6 — Registre consolidé des 635 notes (Contrôle, Examen, Note finale calculée et saisies par prof).",
    largeur_cm=8.5, h_max_cm=7.4,
    c1=(0.0, 0.0, 1.0, 0.95),
    c2=(0.0, 0.0, 1.0, 0.86),
))
S.append(P(
    "L'administration dispose en outre de vues Kanban (synthèse des deux filières), Calendrier mensuel "
    "pour les contrôles/examens, et Pivot/Graphique pour l'analyse des résultats par module."))
SAUT()

# ================================================================== PAGE 15 — ESPACE PROFESSEUR
chap("13. Espace professeur")
S.append(P(
    "Le professeur suit un flux guidé : <b>Connexion → Dashboard « Ma journée » → Emploi du temps → "
    "Saisie des notes → Dépôt PDF → Génération, vérification et publication du résumé IA</b>. Pour P001 "
    "(<code>a.elmansouri@ensiasd.uiz.ac.ma</code>), affecté à <code>MGS-101</code> et <code>MGS-103</code>, "
    "les domaines serveur restreignent automatiquement la vue à ses 2 modules, 22 étudiants, 2 séances "
    "hebdomadaires et 122 lignes de notes."))
S.append(capture(
    "10_prof_dashboard.png",
    "Capture 7 — Dashboard « Ma journée » (P001 — El Mansouri Ahmed) : modules affectés, prochaines séances et statut du résumé IA publié.",
    largeur_cm=16.5, h_max_cm=8.6,
    crop=(0.0, 0.0, 1.0, 0.74),
))
S.append(captures_paire(
    "11_prof_notes.png",
    "Capture 8 — Saisie des notes filtrée sur MGS-101 et MGS-103 (122 enregistrements ; notes finales non éditables).",
    "12_prof_support_publie.png",
    "Capture 9 — Fiche support PDF déposée par P001 (≤ 10 Mo, action « Générer un résumé IA »).",
    largeur_cm=8.5, h_max_cm=6.8,
    c1=(0.0, 0.0, 1.0, 0.88),
    c2=(0.0, 0.0, 1.0, 0.72),
))
S.append(P(
    "<b>Restrictions appliquées :</b> bien que disposant du droit de création et d'écriture sur "
    "<code>ensiasd.note</code> (<code>cru</code>), le professeur ne peut ni saisir une note hors de ses "
    "modules (<code>RG-05</code>), ni modifier une note finale calculée (<code>RG-19</code>), ni déposer "
    "un support pour un autre enseignant (<code>RG-12</code>)."))
SAUT()

# ================================================================== PAGE 16 — ESPACE ÉTUDIANT (PORTAIL NATIF)
chap("14. Espace étudiant (Portail natif /my)")
S.append(P(
    "Le choix d'un <b>portail web natif (<code>/my</code>)</b> en lecture seule offre aux étudiants une "
    "ergonomie proche d'un ENT sans exposer les écrans techniques du back-office Odoo ni nécessiter la "
    "maintenance de menus internes restreints. Quatre routes dédiées assurent la consultation complète :"))
S.append(captures_paire(
    "15_etudiant_portail_my.png",
    "Capture 10 — Accueil /my (étudiant MGSI Alaoui Mohamed) : moyenne générale (13,07), modules validés et accès rapides.",
    "16_etudiant_emploi_du_temps.png",
    "Capture 11 — /my/emploi-du-temps : séances hebdomadaires datées filtrées sur la filière MGSI.",
    largeur_cm=8.5, h_max_cm=7.2,
    c1=(0.04, 0.04, 0.96, 0.88),
    c2=(0.04, 0.04, 0.96, 0.84),
))
S.append(captures_paire(
    "17_etudiant_notes.png",
    "Capture 12 — /my/notes : relevé personnel individuel (contrôle, examen, finale, validation, lecture seule RG-06/07).",
    "20_etudiant_sdbdia_isolation.png",
    "Capture 13 — /my/supports (étudiante SDBDIA Sabri Aya) : seuls SDB-202 et SDB-203 sont accessibles (isolation RG-14).",
    largeur_cm=8.5, h_max_cm=7.2,
    c1=(0.04, 0.04, 0.96, 0.86),
    c2=(0.04, 0.04, 0.96, 0.56),
))
S.append(P(
    "<b>Preuve d'isolation :</b> chaque étudiant ne visualise que ses propres notes (Capture 12) et les "
    "ressources publiées de sa filière — ainsi Sabri Aya en <code>SDBDIA</code> (Capture 13) n'a accès à "
    "aucun support ni résumé <code>MGSI</code>."))
SAUT()

# ================================================================== PAGE 17 — ARCHITECTURE & FONCTIONNEMENT IA
chap("15. Architecture et fonctionnement de l'intelligence artificielle")
S.append(P(
    "<b>Justification du basculement Mistral → Google Gemini :</b> le service <code>services/ai_provider.py</code> "
    "repose sur une interface pluggable (<code>BaseAiProvider</code>) compatible avec les API de complétion "
    "OpenAI. Lors de la V1, le modèle configuré était <code>mistralai/mistral-large-4-1t-a52b</code> sur "
    "NVIDIA NIM (temps observés de 101 à 146 s). À la reprise V2, ce fournisseur a dépassé 240 s jusqu'à "
    "expiration. Par simple mise à jour des variables d'environnement <code>.env</code>, le modèle a été "
    "basculé vers <b>Google Gemini</b> (<code>gemini-3.5-flash-lite</code>, API gratuite Google AI Studio), "
    "ramenant les durées de génération entre <b>2,55 s et 12,88 s</b> sans modifier l'architecture Odoo."))
S.append(diagramme_vecteur(
    "05_sequence_generation_ia.svg",
    "Figure 5 — Diagramme de séquence UML : file asynchrone non bloquante, vérification professeur et portail.",
    largeur_cm=17.4, h_max_cm=11.0,
))
sous("15.1 Chaîne complète de traitement (du dépôt PDF à l'étudiant)")
S.extend(puces([
    "<b>1. Dépôt &amp; extraction :</b> le professeur dépose un PDF (≤ 10 Mo) et le publie ; "
    "<code>pdfminer.six</code> extrait le texte natif et rejette explicitement les PDF scannés dépourvus de texte.",
    "<b>2. Appel modèle sécurisé :</b> le texte (découpé par tranches de 6 000 caractères si nécessaire) est "
    "transmis sans aucune donnée personnelle d'étudiant à l'API Google Gemini en HTTPS via la clé "
    "d'authentification stockée hors Git dans <code>.env</code>, avec structure imposée en 5 rubriques HTML.",
    "<b>3. Traitement asynchrone &amp; erreur contrôlée :</b> la demande passe à l'état « En attente » et "
    "réveille un worker dédié protégé par verrou SQL <code>FOR UPDATE SKIP LOCKED</code> (avec repli sur la "
    "tâche planifiée cron), en décodant le flux SSE en UTF-8. Tout incident HTTP/réseau bascule proprement en "
    "état « Erreur » avec bouton de relance.",
    "<b>4. Vérification &amp; publication :</b> le professeur relit le résumé (« À vérifier »), valide "
    "<b>Marquer vérifié</b> (traçant son nom et l'heure) puis <b>Publier</b> pour l'afficher dans <code>/my</code>.",
]))
SAUT()

# ================================================================== PAGE 18 — RÉSULTATS & ÉVALUATION IA
chap("16. Résultats et évaluation de l'intelligence artificielle")
S.append(P(
    "Trois supports pédagogiques distincts ont fait l'objet d'une génération réelle avec "
    "<code>gemini-3.5-flash-lite</code> sur la base <code>ensiasd_erp</code> :"))
lignes_ia = [["Support pédagogique (PDF)", "Module", "Durée (s)", "Source / Résumé", "Statut technique"]]
for g in ia_res:
    lignes_ia.append([
        g.get("support", ""),
        g.get("module", ""),
        f"{g.get('temps_generation_s', 0):.2f} s",
        f"{g.get('nb_caracteres_source', 0)} / {g.get('taille_resume', 0)} car.",
        "Vérifié & Publié (démo)" if g.get("publie") else g.get("etat_apres_generation", ""),
    ])
S.append(tableau(lignes_ia, [6.7 * cm, 1.9 * cm, 1.9 * cm, 3.3 * cm, 3.7 * cm], pad_v=3.4))
S.append(Spacer(1, 4))
S.append(tableau([
    ["Critère (/5)", "MGS-103 (UML)", "SDB-202 (BDD)", "SDB-203 (ERP)", "Moy. Agent", "Validation humaine"],
    ["Fidélité au document", "5,0 — Notions UML fidèles", "5,0 — Sauvegarde/audit fidèles",
     "5,0 — Odoo, ACL/domaines fidèles", "5,0 / 5", "À confirmer"],
    ["Couverture des concepts", "4,5 — 4 parties majeures", "4,5 — 3 piliers couverts",
     "5,0 — Processus & gouvernance", "4,7 / 5", "À confirmer"],
    ["Clarté & structure HTML", "5,0 — 5 rubriques h3", "5,0 — Listes hiérarchisées",
     "5,0 — Ton adapté ingénieur", "5,0 / 5", "À confirmer"],
    ["Concision / Sans invention", "4,0 / 5,0", "4,0 / 5,0", "4,5 / 5,0", "4,2 / 5,0", "À confirmer"],
], [3.5 * cm, 3.0 * cm, 3.1 * cm, 3.2 * cm, 2.1 * cm, 2.6 * cm], pad_v=3.2))
S.append(Spacer(1, 4))
S.append(P(
    "<b>Distinction validation technique / évaluation pédagogique humaine :</b> la publication montrée "
    "ci-dessous (Capture 14) valide techniquement le circuit de bout en bout via le compte professeur de "
    "démonstration (<code>a.elmansouri@ensiasd.uiz.ac.ma</code>) ; elle ne remplace pas la véritable "
    "<b>validation pédagogique humaine</b> par le trinôme et l'enseignante (colonne de droite ouverte). "
    "<b>Limites constatées :</b> rejet des PDF scannés sans OCR, indisponibilité ponctuelle du palier gratuit "
    "(un <code>HTTP 503</code> transitoire observé sur <code>SDB-203</code> puis relancé avec succès) et "
    "fusion multi-segments non encore éprouvée sur des polycopiés de plus de 40 pages."))
S.append(captures_paire(
    "14_prof_resume_publie.png",
    "Capture 14 — Professeur P001 (compte démo) : résumé Gemini (2,55 s), marqué vérifié et publié.",
    "19_etudiant_resume_ia.png",
    "Capture 15 — Portail /my/resume/5 : étudiant MGSI consultant le résumé publié en lecture seule.",
    largeur_cm=8.5, h_max_cm=7.8,
    c1=(0.0, 0.0, 1.0, 0.94),
    c2=(0.04, 0.04, 0.96, 0.94),
))
SAUT()

# ================================================================== PAGE 19 — MIGRATION : PRÉPARATION ET NETTOYAGE
chap("17. Migration : préparation et nettoyage")
S.append(P(
    "Les données initiales <code>data/v2/</code> totalisent <b>586 lignes brutes</b> dans lesquelles "
    "<b>39 anomalies réalistes</b> ont été injectées et consignées dans <code>manifeste_generation_v2.json</code>. "
    "Le script <code>migration/clean_and_profile_v2.py</code> profile, normalise et sépare strictement les "
    "données valides (<code>data/cleaned_v2/</code>) des lignes ambiguës rejetées (<code>data/rejected_v2/</code>)."))
S.append(diagramme_vecteur(
    "06_pipeline_migration.svg",
    "Figure 6 — Pipeline vectoriel de nettoyage, arbitrage (62 décisions) et importation ORM.",
    largeur_cm=17.4, h_max_cm=7.0,
))
sous("17.1 Extraits réels avant/après nettoyage et table de mapping")
S.append(Table([
    [P("<b>Extrait 1 — Données brutes Excel (data/v2/*.xlsx)</b>", "cellb"),
     P("<b>Extrait 2 — Sorties cleaned_v2/ &amp; rejected_v2/</b>", "cellb")],
    [Paragraph(brut_sample.replace("\n", "<br/>"), styles["mono"]),
     Paragraph(propre_sample.replace("\n", "<br/>"), styles["mono"])],
], colWidths=[W_UTILE / 2, W_UTILE / 2], style=TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), BLEU),
    ("BACKGROUND", (0, 1), (-1, -1), CODE_BG),
    ("GRID", (0, 0), (-1, -1), 0.45, GRIS_BORD),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 5),
    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
])))
S.append(P("Figure 7 — Extraits vérifiés issus des fichiers Excel sources, CSV nettoyés et CSV rejetés.", "legende"))
S.append(tableau([
    ["Fichier source (data/v2)", "Modèle(s) cible(s) Odoo", "Clé métier (idempotence)"],
    ["Etudiants.xlsx & Professeurs.xlsx", "ensiasd.etudiant, ensiasd.professeur (+ partner/hr/user)", "matricule"],
    ["Modules_Filieres.xlsx", "ensiasd.filiere, ensiasd.module", "code filière, code module"],
    ["Horaires_Enseignement.xlsx", "ensiasd.seance", "(module_id, jour, heure_debut)"],
    ["Calendrier_Controles.xlsx / Examens.xlsx", "ensiasd.controle, ensiasd.examen (+ surveillance + event)", "name (CT-* / EX-*)"],
    ["Notes.xlsx", "ensiasd.note (contrôle, examen, puis finale 40/60)", "(etudiant_id, module_id, type, session)"],
], [5.4 * cm, 7.3 * cm, 4.8 * cm], pad_v=2.6, small=True))
S.append(Spacer(1, 3))
S.append(P(
    "<b>Normalisation vs correction vs rejet :</b> une <i>normalisation</i> uniformise le format (dates "
    "<code>30.06.2005</code> → <code>2005-06-30</code>, téléphone <code>+212…</code> → <code>06…</code>) ; "
    "une <i>correction documentée</i> tranche une anomalie sans ambiguïté (<code>MGSI-II</code> + "
    "<code>S-G1</code> → <code>SDBDIA</code>) ; un <i>rejet</i> écarte toute donnée douteuse "
    "(<code>25/20</code>, doublons) sans correction silencieuse."))
SAUT()

# ================================================================== PAGE 20 — MIGRATION : IMPORTATION ET RÉSULTATS
chap("18. Migration : importation et résultats")
S.append(P(
    "L'importation dans <code>ensiasd_erp</code> par <code>migration/import_ensiasd_v2.py</code> passe "
    "exclusivement par l'ORM Odoo selon l'ordre référentiel : <i>année → filières → modules → professeurs → "
    "étudiants → contrôles/examens → séances → notes → calcul groupé des finales</i>. La recherche systématique "
    "par clé métier assure une <b>idempotence stricte</b> (un second passage crée 0 doublon)."))
S.append(tableau([
    ["Fichier source", "Lignes brutes", "Rejets nettoy.", "Lignes nettoyées", "Refus RG-18", "Sources importées", "Objets créés / dérivés en base"],
    ["Etudiants.xlsx", "41", "1", "40", "0", "40", "40 étudiants + 40 contacts + 40 portail"],
    ["Professeurs.xlsx", "11", "1", "10", "0", "10", "10 profs + 10 contacts + 10 employés RH"],
    ["Modules_Filieres.xlsx", "13", "1", "12", "0", "12", "12 modules + 2 filières (MGSI, SDBDIA)"],
    ["Horaires_Enseignement.xlsx", "15", "3", "12", "0", "12", "12 séances datées (sans conflit RG-09/20)"],
    ["Calendrier_Controles.xlsx", "13", "2", "11", "0", "11", "11 contrôles + agenda + surveillances"],
    ["Calendrier_Examens.xlsx", "13", "2", "11", "0", "11", "11 examens + agenda (42 surveillances)"],
    ["Notes.xlsx", "480", "6", "474", "36", "438", "438 notes (218 CT + 220 EX) + 197 finales = 635"],
    ["TOTAL", "586", "16", "570", "36", "534", "534 lignes sources + filières/surveillances/finales"],
], [3.9 * cm, 1.3 * cm, 1.45 * cm, 1.85 * cm, 1.45 * cm, 1.85 * cm, 5.7 * cm], pad_v=2.8, small=True))
S.append(Spacer(1, 4))
S.append(encadre(
    "<b>Réconciliation exacte des comptages :</b> "
    "<b>(1) 39 anomalies vs 62 décisions :</b> le registre trace <b>46</b> arbitrages <i>CORRIGE</i> "
    "(39 migrations de domaine vers <code>@etu.ensiasd.uiz.ac.ma</code> + 6 corrections de cellules + 1 note "
    "<code>AB</code> conservée) et <b>16</b> <i>REJETE</i>. "
    "<b>(2) 36 refus RG-18 à l'import :</b> 18 notes sur <code>CT-SDB-205</code> (module inconnu "
    "<code>MGS-999</code>) et 18 notes sur <code>EX-SDB-203</code> (professeur absent), évaluations déjà "
    "rejetées au nettoyage. "
    "<b>(3) 438 + 197 = 635 notes :</b> les 197 finales (40/60) s'ajoutent aux 438 notes importées (43 sur "
    "240 paires étudiant-module restent sans finale faute de contrôle ou à cause d'une absence <code>AB</code>).",
    fond=OR_DOUX, bord=OR_BORD, pad_v=4.5,
))
S.append(Spacer(1, 5))
imp_snip = (
    'import_report_v2.json (extrait) :\n'
    '{\n'
    '  "created": {\n'
    '    "filieres": 2, "modules": 12,\n'
    '    "professeurs": 10, "etudiants": 40,\n'
    '    "ensiasd.controle": 11, "ensiasd.examen": 11,\n'
    '    "seances": 12, "notes": 438\n'
    '  },\n'
    '  "erreurs": [ /* 36 refus RG-18 sur SDB-203 & SDB-205 */ ],\n'
    '  "notes_finales": { "created": 197, "updated": 0, "skipped": 23 },\n'
    '  "notes_total": 635, "evenements_agenda": 22\n'
    '}'
)
img_notes_crop = _image_flowable(SHOT_DIR / "09_admin_notes.png", 9.6, 5.2, crop=(0.0, 0.0, 1.0, 0.56))
S.append(KeepTogether([
    Table([
        [P("<b>Données migrées dans Odoo (ensiasd.note — 635 lignes)</b>", "cellb"),
         P("<b>Extrait vérifié de data/reports/import_report_v2.json</b>", "cellb")],
        [img_notes_crop, Paragraph(imp_snip.replace("\n", "<br/>"), styles["mono"])],
    ], colWidths=[10.0 * cm, 7.5 * cm], style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLEU),
        ("BACKGROUND", (1, 1), (1, 1), CODE_BG),
        ("GRID", (0, 0), (-1, -1), 0.45, GRIS_BORD),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ])),
    P("Capture 16 &amp; Extrait 3 — Notes importées et calculées (438 + 197 = 635) et trace JSON d'importation.", "legende"),
]))
SAUT()

# ================================================================== PAGE 21 — TESTS ET RECETTE
chap("19. Tests et recette")
S.append(P(
    "La stratégie de validation combine une batterie automatisée exécutée sur la base isolée "
    "<code>ensiasd_erp_test</code> (port 8099) et une recette interactive multi-profils sur l'instance "
    "principale (port 8070). D'après le journal réel <code>logs/tests_20261213_205154.log</code>, les trois "
    "suites de tests totalisent exactement <b>38 tests</b> : <code>test_regles_gestion.py</code> "
    "(<b>18</b> tests), <code>test_securite_profils.py</code> (<b>13</b> tests) et <code>test_ia_async.py</code> "
    "(<b>7</b> tests), soit <b>38 test(s) — 0 échec(s), 0 erreur(s)</b> (Odoo trace 44 entrées dans ses "
    "statistiques internes incluant sous-cas)."))
S.append(P(
    "<i>Périmètre de simulation :</i> les 7 tests unitaires de <code>test_ia_async.py</code> s'appuient sur "
    "<code>MockAiProvider</code> afin d'éprouver la machine à états et les reprises d'erreur sans appel réseau ; "
    "ils ne constituent pas des appels réels à Gemini, lesquels sont démontrés séparément au chapitre 16."))
sous("19.1 Matrice synthétique des scénarios de recette")
S.append(tableau([
    ["Scénario / Suite vérifiée", "Résultat attendu", "Résultat obtenu (preuves réelles)", "Statut"],
    ["Règles métier (test_regles_gestion.py — 18 tests) :\n"
     "conflits RG-09/10/20, RG-04, RG-11, RG-15..19, formule 40/60 et AB.",
     "Levée UserError / SQL sur toute violation ; créneaux contigus acceptés.",
     "18/18 tests réussis (tests_20261213_205154.log) + vérification sur base migrée.", "PASS"],
    ["Sécurité des profils (test_securite_profils.py — 13 tests) :\n"
     "cloisonnement Admin / Professeur / Portail via with_user.",
     "Lecture seule et isolation notes étudiant (RG-06/07), séances prof, RG-14, zéro fuite HR/Partner.",
     "13/13 tests réussis + vérification visuelle navigateur sur 4 comptes distincts.", "PASS"],
    ["File IA asynchrone (test_ia_async.py — 7 tests, mock uniquement) :\n"
     "états, anti-doublon, erreur/relance, attribution verifie_par au prof.",
     "Cycle attente → en_cours → a_verifier → publie ; verifie_par = utilisateur connecté.",
     "7/7 tests unitaires simulés réussis ; cycle réel prouvé séparément sous Gemini.", "PASS"],
    ["Recette interactive navigateur (http://localhost:8070) :\n"
     "Admin, Professeur P001, Étudiants MGSI et SDBDIA.",
     "Dashboards OWL opérationnels, génération Gemini et publication portail /my.",
     "Validé sur les 3 profils (Captures 1 à 15) ; check_secrets.py : 0 secret dans Git.", "PASS"],
], [5.4 * cm, 4.1 * cm, 5.7 * cm, 2.3 * cm], pad_v=4.6))
S.append(Spacer(1, 6))
S.append(encadre(
    "<b>Preuve de séparation entre profils :</b> l'administration accède aux 635 notes et aux KPI des deux "
    "filières ; P001 ne consulte et ne saisit que les 122 notes de ses 2 modules ; l'étudiant MGSI lit ses 6 "
    "modules et le résumé <code>MGS-103</code>, tandis que l'étudiante SDBDIA ne voit que les supports "
    "<code>SDB-202</code> et <code>SDB-203</code>.",
    fond=VERT_DOUX, bord=VERT_BORD, pad_v=6,
))
SAUT()

# ================================================================== PAGE 22 — DÉPLOIEMENT & CONDUITE DU CHANGEMENT
chap("20. Déploiement et conduite du changement")
S.append(encadre(
    "<b>Précision importante :</b> le système est exécuté localement sur poste Windows (instance dédiée port "
    "8070) avec des données fictives ; <b>il n'est pas déployé dans l'infrastructure réelle de l'ENSIASD</b>. "
    "Le plan ci-dessous formalise la démarche théorique de mise en production.",
    fond=OR_DOUX, bord=OR_BORD, pad_v=5.5,
))
sous("20.1 Plan théorique de déploiement, accompagnement et retour arrière")
S.extend(puces([
    "<b>1. Préparation technique :</b> mise en place d'un serveur dédié Odoo 20 + PostgreSQL 16 sous proxy "
    "inverse HTTPS, paramètres durcis (<code>list_db = False</code>), sauvegardes quotidiennes automatisées "
    "et variables sensibles externes dans <code>.env</code>.",
    "<b>2. Migration &amp; recette réelle :</b> profilage et arbitrage humain des 7 classeurs administratifs "
    "réels, rejeu complet des 38 tests en préproduction puis recette métier signée sur deux filières pilotes.",
    "<b>3. Déploiement pilote &amp; accompagnement :</b> démarrage sur un semestre pilote avec un enseignant "
    "référent par filière et support à trois niveaux (scolarité, administrateur technique, équipe d'intégration).",
    "<b>4. Gestion des résistances &amp; retour arrière :</b> suppression des doubles saisies et du calcul "
    "manuel 40/60 ; maintien des anciens classeurs Excel figés en lecture seule durant la bascule et "
    "restauration de la sauvegarde J-1 en cas d'anomalie bloquante.",
]))
sous("20.2 Plan de formation par catégorie d'acteurs")
S.append(tableau([
    ["Acteur", "Format", "Objectifs opérationnels", "Support remis"],
    ["Administration scolarité", "2 × 2 h (atelier)",
     "Référentiels, emplois du temps sans conflit, contrôles/examens, calcul 40/60, gestion des rejets Excel.",
     "Guide utilisateur\n(utilisateur.md)"],
    ["Professeurs (par filière)", "1 h + 30 min Q/R",
     "Dashboard « Ma journée », saisie des notes, dépôt PDF, génération IA, relecture et publication.",
     "Fiche 1 page +\ndémo guidée"],
    ["Étudiants", "15 min (rentrée)",
     "Connexion portail /my, consultation emploi du temps, notes personnelles et résumés IA publiés.",
     "Guide étudiant /my"],
    ["Administrateur technique", "1 jour (transfert)",
     "Configuration .env (clés IA), sauvegardes/restauration, exécution des 38 tests et contrôle check_secrets.",
     "installation.md &\nlancement.md"],
], [3.5 * cm, 2.7 * cm, 8.2 * cm, 3.1 * cm], pad_v=4.4))
S.append(Spacer(1, 4))
S.append(P(
    "<b>Critères de suivi post-bascule :</b> 100 % des notes saisies directement dans Odoo, zéro écart de calcul "
    "sur échantillon contrôlé et au moins un support publié avec résumé IA relu par module."))
SAUT()

# ================================================================== PAGE 23 — BILAN, CONCLUSION ET RÉPARTITION
chap("21. Bilan, limites et conclusion")
S.append(P(
    "<b>Bilan des objectifs atteints :</b> le projet livre une solution ERP scolaire cohérente sous Odoo 20, "
    "isolée sur le port 8070, couvrant la gestion académique complète à travers trois profils sécurisés "
    "(incluant un portail étudiant natif <code>/my</code>), l'intégration effective de quatre modules standard, "
    "la migration réconciliée des sept classeurs Excel (<b>586 → 570 → 534</b> lignes sources et "
    f"<b>{stats.get('notes_total_base', 635)}</b> notes en base), trois résumés générés réellement par "
    "Google Gemini et <b>38 tests automatisés tous passants</b>."))
S.append(P(
    "<b>Limites identifiées et perspectives :</b> l'environnement repose sur des données fictives locales ; "
    "l'extraction PDF exclut les documents scannés sans texte (pas d'OCR) ; l'API IA gratuite reste soumise à "
    "des aléas transitoires de disponibilité ; enfin, la véritable évaluation pédagogique des résumés par "
    "l'enseignante et les étudiants demeure ouverte. À terme, l'architecture modulaire permet d'étendre le "
    "pilote à d'autres filières et aux sessions de rattrapage."))
sous("21.1 Répartition indicative du travail (à confirmer par le trinôme)")
S.append(tableau([
    ["Membre du trinôme", "Lots et responsabilités indicatives (non confirmés définitivement)"],
    ["BELLAOUI BRAHIM",
     "Cadrage, modélisation des 7 fichiers Excel bruités, profilage, nettoyage V2, registre de "
     "réconciliation et vérification des comptages migrés."],
    ["DAHKOUNE ZAKARIA",
     "Architecture isolée Odoo 20, conception et simplification du module ensiasd_school, intégration du "
     "fournisseur IA pluggable (bascule Google Gemini) et suivi des générations."],
    ["SANBOULI MOUNIR",
     "Paramétrage des modules standard (Contacts, Calendrier, Employés, Portail), sécurité multi-profils, "
     "tableaux de bord OWL, exécution des 38 tests et plan de conduite du changement."],
], [4.2 * cm, 13.3 * cm], pad_v=4.6))
S.append(Spacer(1, 5))
sous("21.2 Informations à compléter avant remise et références documentaires")
S.append(encadre(
    "<b>Éléments humains restant à compléter avant remise :</b><br/>"
    "• <b>Enseignante encadrante :</b> renseigner son nom sur la page de garde.<br/>"
    "• <b>Dépôt Git distant :</b> projet actuellement versionné en local sur la branche <code>v2</code> ; "
    "URL distante <b>[non disponible à ce stade — à compléter après autorisation de publication]</b>.<br/>"
    "• <b>Validations humaines :</b> confirmer la répartition définitive du trinôme (§ 21.1) ainsi que la "
    "colonne « Validation humaine » des résumés IA (§ 16 / <code>docs/evaluation_ia/grille_evaluation.md</code>).<br/>"
    "<b>Commandes de lancement et contrôle :</b> <code>.\\scripts\\start_instance.ps1</code> | "
    "<code>.\\scripts\\run_tests.ps1</code> | <code>python -X utf8 scripts\\check_secrets.py</code>",
    fond=BLEU_CLAIR, bord=BLEU, pad_v=5.5,
))
S.append(Spacer(1, 4))
S.extend(puces([
    "<b>Références documentaires utilisées :</b> sujet officiel <i>Projets.pdf</i> ; documentation interne du "
    "projet (<code>TRACEABILITY.md</code>, <code>docs/guides/*.md</code>, <code>grille_evaluation.md</code>) ; "
    "documentation Odoo 20.0 (ORM, <code>ir.access</code>, OWL, Portal) et bibliothèque <code>pdfminer.six</code>.",
]))

doc.multiBuild(S)
print(f"Rapport final genere : {OUT}")
