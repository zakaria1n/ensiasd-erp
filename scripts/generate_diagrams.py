# -*- coding: utf-8 -*-
"""Génère les 6 diagrammes vectoriels (SVG) et leurs rendus PNG dans docs/diagrams/.

Les flèches utilisent des polygones vectoriels explicites afin de garantir un
rendu fidèle aussi bien via insertion vectorielle SVG (svglib/ReportLab) que
via cairosvg (PNG haute résolution).
"""
from html import escape
import math
from pathlib import Path
import cairosvg

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "diagrams"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = "#17365D"
BLUE = "#2B5B84"
LIGHT_BLUE = "#EBF2F7"
BORDER_BLUE = "#8FB0CC"
TEAL = "#0F766E"
LIGHT_TEAL = "#CCFBF1"
AMBER = "#B45309"
LIGHT_AMBER = "#FEF3C7"
GREEN = "#15803D"
LIGHT_GREEN = "#DCFCE7"
BG = "#FFFFFF"
CARD_BG = "#F8FAFC"
TEXT = "#1E293B"
MUTED = "#475569"
FONT = "Segoe UI, Arial, Helvetica, sans-serif"


def svg_header(w, h, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
        f'<rect width="{w}" height="{h}" fill="{BG}"/>\n'
        f'<text x="{w/2}" y="28" text-anchor="middle" font-family="{FONT}" font-size="18" font-weight="bold" fill="{NAVY}">{escape(title)}</text>\n'
    )


def arrow_head(x1, y1, x2, y2, color=BLUE, size=8.5):
    ang = math.atan2(y2 - y1, x2 - x1)
    a1 = ang + math.radians(150)
    a2 = ang - math.radians(150)
    px1, py1 = x2 + size * math.cos(a1), y2 + size * math.sin(a1)
    px2, py2 = x2 + size * math.cos(a2), y2 + size * math.sin(a2)
    return f'<polygon points="{x2:.1f},{y2:.1f} {px1:.1f},{py1:.1f} {px2:.1f},{py2:.1f}" fill="{color}"/>\n'


def arrow_line(x1, y1, x2, y2, color=BLUE, width=1.8, dashed=False, head=True):
    dash = ' stroke-dasharray="5,3"' if dashed else ""
    ang = math.atan2(y2 - y1, x2 - x1)
    ex, ey = (x2 - 6 * math.cos(ang), y2 - 6 * math.sin(ang)) if head else (x2, y2)
    out = f'<line x1="{x1}" y1="{y1}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{color}" stroke-width="{width}"{dash}/>\n'
    if head:
        out += arrow_head(x1, y1, x2, y2, color=color, size=9 if width >= 2 else 7.5)
    return out


def box(x, y, w, h, title, lines=(), fill=CARD_BG, stroke=BORDER_BLUE, title_bg=NAVY, title_color="#FFFFFF", rx=8):
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>']
    if title_bg:
        parts.append(f'<path d="M {x+rx} {y} H {x+w-rx} Q {x+w} {y} {x+w} {y+rx} V {y+28} H {x} V {y+rx} Q {x} {y} {x+rx} {y} Z" fill="{title_bg}"/>')
        parts.append(f'<text x="{x + w/2}" y="{y + 19}" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="bold" fill="{title_color}">{escape(title)}</text>')
        ty = y + 46
    else:
        parts.append(f'<text x="{x + w/2}" y="{y + 21}" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="bold" fill="{NAVY}">{escape(title)}</text>')
        ty = y + 40
    for line in lines:
        parts.append(f'<text x="{x + 12}" y="{ty}" font-family="{FONT}" font-size="11" fill="{TEXT}">{escape(line)}</text>')
        ty += 17
    return "\n".join(parts) + "\n"


def save_diagram(name, svg_content):
    svg_path = OUT / f"{name}.svg"
    png_path = OUT / f"{name}.png"
    svg_path.write_text(svg_content, encoding="utf-8")
    cairosvg.svg2png(bytestring=svg_content.encode("utf-8"), write_to=str(png_path), scale=2.0)
    print("OK:", svg_path.name, "->", png_path.name)


# ------------------------------------------------------------ 1. AS-IS / TO-BE
def make_as_is_to_be():
    w, h = 980, 480
    s = svg_header(w, h, "Comparatif des processus : Situation initiale (AS-IS) vs Cible (TO-BE)")
    s += f'<rect x="25" y="48" width="405" height="408" rx="10" fill="#FFFBF5" stroke="{AMBER}" stroke-width="2"/>\n'
    s += f'<rect x="25" y="48" width="405" height="34" rx="10" fill="{AMBER}"/>\n'
    s += f'<text x="227" y="70" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="bold" fill="#FFF">SITUATION INITIALE (AS-IS — Excel dispersés)</text>\n'
    as_is_items = [
        ("1. Données dispersées", ["7 classeurs Excel séparés sans identifiant unique", "Doublons (E2026005, P002) et formats hétérogènes"]),
        ("2. Planification manuelle", ["Emplois du temps et surveillances saisis à la main", "Chevauchements de salles et de professeurs non bloqués"]),
        ("3. Notes et calculs fragiles", ["Aucune borne [0-20] ni traçabilité des absences", "Notes finales calculées manuellement (risque d'écart)"]),
        ("4. Droits et diffusion", ["Supports envoyés par courriel ou clé USB", "Aucun cloisonnement entre profils ni historique"]),
        ("5. Synthèse de cours", ["Aucun outil d'aide à la rédaction de résumés"]),
    ]
    y = 96
    for t, ls in as_is_items:
        s += box(40, y, 375, 62, t, ls, fill="#FFFFFF", stroke="#F59E0B", title_bg=None)
        y += 70

    s += arrow_line(440, 252, 536, 252, color=NAVY, width=3.0)
    s += f'<rect x="444" y="208" width="88" height="30" rx="6" fill="{NAVY}"/>\n'
    s += f'<text x="488" y="227" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="bold" fill="#FFF">Odoo 20</text>\n'
    s += f'<text x="488" y="274" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="bold" fill="{NAVY}">Migration &amp;</text>\n'
    s += f'<text x="488" y="288" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="bold" fill="{NAVY}">Intégration</text>\n'

    s += f'<rect x="548" y="48" width="407" height="408" rx="10" fill="#F0FDF9" stroke="{TEAL}" stroke-width="2"/>\n'
    s += f'<rect x="548" y="48" width="407" height="34" rx="10" fill="{TEAL}"/>\n'
    s += f'<text x="751" y="70" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="bold" fill="#FFF">SITUATION CIBLE (TO-BE — ERP ENSIASD)</text>\n'
    to_be_items = [
        ("1. Référentiel unique PostgreSQL", ["Fiches Contacts, Employés et Calendrier synchronisées", "Unicité garantie par contraintes SQL et ORM"]),
        ("2. Planification contrôlée", ["Séances et évaluations datées sur l'année 2026-2027", "Blocage automatique des conflits salle / prof / filière"]),
        ("3. Notes fiables et automatisées", ["Notes bornées [0-20], gestion explicite de l'absence (AB)", "Calcul 40 % contrôle + 60 % examen protégé par l'ERP"]),
        ("4. Sécurité à 3 profils", ["Administration, Professeur (ses modules), Portail Étudiant", "Règles serveur + domaines d'accès vérifiés par tests"]),
        ("5. Résumés IA intégrés", ["Dépôt PDF → génération asynchrone → validation → portail"]),
    ]
    y = 96
    for t, ls in to_be_items:
        s += box(563, y, 377, 62, t, ls, fill="#FFFFFF", stroke=TEAL, title_bg=None)
        y += 70

    s += "</svg>"
    save_diagram("01_as_is_to_be", s)


# ------------------------------------------------------------ 2. Architecture générale
def make_architecture():
    w, h = 960, 535
    s = svg_header(w, h, "Architecture générale du système ENSIASD-ERP")

    s += box(60, 52, 840, 88, "COUCHE PRÉSENTATION — Navigateurs Web", [
        "• Administration & Professeurs : Interface Odoo 20 + Tableaux de bord interactifs (indicateurs et graphiques)",
        "• Étudiants : Portail étudiant dédié /my (emploi du temps, notes, supports et résumés IA publiés)",
    ], fill=LIGHT_BLUE, stroke=BLUE, title_bg=NAVY)

    s += arrow_line(480, 140, 480, 184, color=BLUE, width=2.2)
    s += f'<rect x="330" y="148" width="300" height="22" rx="4" fill="#FFF"/>\n'
    s += f'<text x="480" y="163" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{NAVY}">HTTP local — Instance dédiée (port 8070, base isolée)</text>\n'

    s += f'<rect x="60" y="186" width="840" height="178" rx="10" fill="{CARD_BG}" stroke="{NAVY}" stroke-width="2"/>\n'
    s += f'<rect x="60" y="186" width="840" height="28" rx="8" fill="{NAVY}"/>\n'
    s += f'<text x="480" y="205" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="bold" fill="#FFF">SERVEUR APPLICATIF — Odoo 20 Community (Windows natif)</text>\n'

    s += box(80, 224, 240, 128, "Modules standard Odoo", [
        "• Contacts : fiches personnes",
        "• Calendrier : agenda évaluations",
        "• Employés : fiches enseignants",
        "• Portail & Mail : accès /my, suivi",
    ], fill="#FFFFFF", stroke=BORDER_BLUE, title_bg=BLUE)

    s += box(340, 224, 290, 128, "Module personnalisé (ensiasd_school)", [
        "• Gestion scolaire & notes (40/60)",
        "• Moteur unifié de conflits datés",
        "• Sécurité 3 profils (ACL + domaines)",
        "• Tableaux de bord & portail étudiant",
    ], fill="#F0FDF9", stroke=TEAL, title_bg=TEAL)

    s += box(650, 224, 230, 128, "Service IA & File asynchrone", [
        "• Extraction texte PDF",
        "• Segmentation documents longs",
        "• Tâche planifiée (file d'attente)",
        "• Interface fournisseur pluggable",
    ], fill="#EFF6FF", stroke=BLUE, title_bg=BLUE)

    s += arrow_line(270, 364, 270, 412, color=BLUE, width=2.2)
    s += arrow_line(740, 364, 740, 412, color=TEAL, width=2.2)

    s += box(60, 414, 420, 100, "COUCHE DONNÉES — PostgreSQL 16 + Filestore dédié", [
        "• Base unique isolée : ensiasd_erp (test : ensiasd_erp_test)",
        "• Filestore séparé pour les supports PDF déposés",
        "• Aucun impact sur les autres bases ni sur le port 8069",
    ], fill=CARD_BG, stroke=NAVY, title_bg=NAVY)

    s += box(520, 414, 380, 100, "FOURNISSEUR IA EXTERNE — API compatible OpenAI", [
        "• Modèle : Google Gemini (gemini-3.5-flash-lite)",
        "• Clé API dans variables d'environnement (.env hors code)",
        "• Confidentialité : texte de cours seul, aucun nom d'étudiant",
    ], fill="#F0FDF9", stroke=TEAL, title_bg=TEAL)

    s += "</svg>"
    save_diagram("02_architecture_generale", s)


# ------------------------------------------------------------ 3. Cas d'utilisation UML
def make_use_cases():
    w, h = 960, 560
    s = svg_header(w, h, "Diagramme de cas d'utilisation UML — ENSIASD-ERP")

    s += f'<rect x="175" y="52" width="605" height="456" rx="12" fill="#F8FAFC" stroke="{NAVY}" stroke-width="2"/>\n'
    s += f'<text x="477" y="76" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="bold" fill="{NAVY}">Système ENSIASD-ERP</text>\n'

    def actor(cx, cy, label):
        parts = [
            f'<circle cx="{cx}" cy="{cy}" r="16" fill="#FFFFFF" stroke="{NAVY}" stroke-width="2"/>',
            f'<line x1="{cx}" y1="{cy+16}" x2="{cx}" y2="{cy+54}" stroke="{NAVY}" stroke-width="2"/>',
            f'<line x1="{cx-22}" y1="{cy+30}" x2="{cx+22}" y2="{cy+30}" stroke="{NAVY}" stroke-width="2"/>',
            f'<line x1="{cx}" y1="{cy+54}" x2="{cx-16}" y2="{cy+80}" stroke="{NAVY}" stroke-width="2"/>',
            f'<line x1="{cx}" y1="{cy+54}" x2="{cx+16}" y2="{cy+80}" stroke="{NAVY}" stroke-width="2"/>',
            f'<text x="{cx}" y="{cy+99}" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="bold" fill="{NAVY}">{escape(label)}</text>',
        ]
        return "\n".join(parts) + "\n"

    def uc(cx, cy, rx, ry, label, fill="#FFFFFF", stroke=BLUE):
        return (
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>\n'
            f'<text x="{cx}" y="{cy+4}" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{TEXT}">{escape(label)}</text>\n'
        )

    s += actor(82, 140, "Administration")
    s += actor(82, 352, "Professeur")
    s += actor(878, 260, "Étudiant (Portail)")

    ucs = [
        (338, 108, 142, 21, "Gérer filières, modules, étudiants, profs", "#FFFFFF", BLUE),
        (338, 158, 142, 21, "Planifier séances et évaluations (sans conflit)", "#FFFFFF", BLUE),
        (338, 208, 142, 21, "Calculer les notes finales (40 % / 60 %)", "#FFFFFF", BLUE),
        (338, 258, 142, 21, "Consulter le tableau de bord scolarité", "#FFFFFF", BLUE),
        (338, 318, 142, 21, "Saisir les notes de ses modules", LIGHT_TEAL, TEAL),
        (338, 368, 142, 21, "Déposer un support pédagogique (PDF)", LIGHT_TEAL, TEAL),
        (338, 418, 142, 21, "Générer, relire et publier un résumé IA", LIGHT_TEAL, TEAL),
        (338, 468, 142, 21, "Consulter son emploi du temps & surveillances", LIGHT_TEAL, TEAL),
        (634, 295, 126, 21, "Consulter ses notes & moyenne", LIGHT_BLUE, BLUE),
        (634, 355, 126, 21, "Consulter son emploi du temps", LIGHT_BLUE, BLUE),
        (634, 415, 126, 21, "Télécharger supports & lire résumés IA", LIGHT_BLUE, BLUE),
    ]
    for cx, cy, rx, ry, lbl, fl, st in ucs:
        s += uc(cx, cy, rx, ry, lbl, fl, st)

    for ty in (108, 158, 208, 258):
        s += f'<line x1="108" y1="175" x2="196" y2="{ty}" stroke="{NAVY}" stroke-width="1.3"/>\n'
    for ty in (318, 368, 418, 468):
        s += f'<line x1="108" y1="388" x2="196" y2="{ty}" stroke="{TEAL}" stroke-width="1.3"/>\n'
    for ty in (295, 355, 415):
        s += f'<line x1="852" y1="295" x2="760" y2="{ty}" stroke="{BLUE}" stroke-width="1.3"/>\n'

    s += f'<text x="480" y="534" text-anchor="middle" font-family="{FONT}" font-size="10.8" font-style="italic" fill="{MUTED}">Périmètre vérifié côté serveur : administration complète / modules du professeur / filière et notes personnelles de l\'étudiant.</text>\n'
    s += "</svg>"
    save_diagram("03_cas_utilisation_uml", s)


# ------------------------------------------------------------ 4. Diagramme de classes / MCD UML
def make_mcd():
    w, h = 1020, 620
    s = svg_header(w, h, "Modèle conceptuel des données (Entités métier et liens UML)")

    s += box(30, 56, 200, 92, "Année universitaire", ["• Libellé (2026-2027)", "• Date début / Date fin", "• Année courante"], fill=CARD_BG, stroke=NAVY)
    s += box(280, 56, 210, 92, "Filière", ["• Code (MGSI, SDBDIA)", "• Intitulé, Niveau", "• Moyenne & taux réussite"], fill=CARD_BG, stroke=NAVY)
    s += box(540, 56, 220, 100, "Module", ["• Code (MGS-101, SDB-201…)", "• Intitulé, Coefficient", "• Volume horaire, Période"], fill=CARD_BG, stroke=NAVY)
    s += box(810, 56, 185, 100, "Professeur", ["• Identifiant (P001…)", "• Nom, Prénom, Grade", "• Email, Téléphone"], fill=LIGHT_TEAL, stroke=TEAL, title_bg=TEAL)

    s += box(280, 218, 210, 110, "Étudiant", ["• Matricule (E2026001…)", "• Nom, Prénom, Email", "• Naissance, Ville, Groupe", "• Moyenne générale"], fill=LIGHT_BLUE, stroke=BLUE, title_bg=BLUE)
    s += box(540, 218, 220, 110, "Note", ["• Type (Contrôle/Examen/Finale)", "• Session (Normale/Rattrapage)", "• Valeur (/20), Absence (AB)", "• Appréciation"], fill="#FFFFFF", stroke=NAVY)
    s += box(810, 218, 185, 110, "Séance", ["• Date de séance", "• Début / Fin, Salle", "• Type (Cours, TD, TP)", "• Contrôle conflits horaires"], fill="#FFFFFF", stroke=NAVY)

    s += box(540, 392, 220, 110, "Évaluation (Contrôle / Examen)", ["• Référence, Session", "• Date, Début, Durée, Salle", "• État (Planifié / Annulé)", "• Professeur responsable"], fill="#FFFFFF", stroke=NAVY)
    s += box(810, 392, 185, 110, "Surveillance", ["• Professeur surveillant", "• Type d'évaluation", "• Créneau sans chevauchement"], fill="#FFFFFF", stroke=NAVY)

    s += box(30, 392, 220, 110, "Support de cours", ["• Titre, Fichier PDF", "• État (Brouillon / Publié)", "• Dépôt par le professeur"], fill=LIGHT_TEAL, stroke=TEAL, title_bg=TEAL)
    s += box(280, 392, 215, 110, "Résumé IA", ["• Texte structuré HTML", "• État (5 étapes), Modèle", "• Durée, Segments, Vérifié par"], fill=LIGHT_TEAL, stroke=TEAL, title_bg=TEAL)

    s += box(30, 535, 965, 66, "LIENS AVEC LES MODULES STANDARD ODOO 20", [
        "• Contacts : 1 fiche contact partagée par étudiant et professeur  |  • Employés : 1 fiche RH + département disciplinaire par professeur",
        "• Calendrier : 1 événement d'agenda partagé par contrôle ou examen  |  • Portail : accès web étudiant sécurisé (/my)",
    ], fill="#F1F5F9", stroke=MUTED, title_bg=MUTED)

    def assoc(x1, y1, x2, y2, lbl, color=BLUE):
        out = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.6"/>\n'
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        bw = max(36, len(lbl) * 6.5 + 10)
        out += f'<rect x="{mx-bw/2:.1f}" y="{my-9:.1f}" width="{bw:.1f}" height="16" rx="3" fill="#FFF"/>\n'
        out += f'<text x="{mx:.1f}" y="{my+3:.1f}" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="bold" fill="{NAVY}">{lbl}</text>\n'
        return out

    s += assoc(230, 102, 280, 102, "1 → 0..*")
    s += assoc(490, 102, 540, 102, "1 → 0..*")
    s += assoc(760, 102, 810, 102, "* ↔ *")
    s += assoc(385, 148, 385, 218, "1 → 0..*")
    s += assoc(490, 273, 540, 273, "1 → 0..*")
    s += assoc(650, 156, 650, 218, "1 → 0..*")
    s += assoc(902, 156, 902, 218, "1 → 0..*")
    s += assoc(650, 328, 650, 392, "0..* ↔ 0..1")
    s += assoc(760, 447, 810, 447, "1 → 0..*")
    s += assoc(250, 447, 280, 447, "1 → 0..*")

    # Module -> Support (haut-gauche) et Module -> Séance (sans croisement)
    s += f'<path d="M 590 156 V 192 H 140 V 392" fill="none" stroke="{TEAL}" stroke-width="1.5" stroke-dasharray="5,3"/>\n'
    s += f'<rect x="190" y="184" width="52" height="16" rx="3" fill="#FFF"/>\n'
    s += f'<text x="216" y="196" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="bold" fill="{TEAL}">1 → 0..*</text>\n'

    s += f'<path d="M 730 156 V 192 H 845 V 218" fill="none" stroke="{BLUE}" stroke-width="1.4" stroke-dasharray="4,3"/>\n'
    s += f'<rect x="762" y="184" width="50" height="16" rx="3" fill="#FFF"/>\n'
    s += f'<text x="787" y="196" text-anchor="middle" font-family="{FONT}" font-size="9.2" font-weight="bold" fill="{NAVY}">1 → 0..*</text>\n'

    s += "</svg>"
    save_diagram("04_modele_donnees_mcd", s)


# ------------------------------------------------------------ 5. Séquence IA
def make_sequence_ia():
    w, h = 980, 560
    s = svg_header(w, h, "Diagramme de séquence — Génération asynchrone et publication du résumé IA")

    lifelines = [
        (100, "Professeur"),
        (300, "Odoo (Support & Résumé)"),
        (515, "File asynchrone (Cron)"),
        (730, "API Google Gemini"),
        (900, "Étudiant (Portail)"),
    ]
    for x, lbl in lifelines:
        s += f'<rect x="{x-78}" y="52" width="156" height="34" rx="6" fill="{NAVY}"/>\n'
        s += f'<text x="{x}" y="73" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="bold" fill="#FFF">{escape(lbl)}</text>\n'
        s += f'<line x1="{x}" y1="86" x2="{x}" y2="532" stroke="{BORDER_BLUE}" stroke-width="1.5" stroke-dasharray="5,4"/>\n'

    steps = [
        (120, 100, 300, "1. Dépose le support PDF et le publie", BLUE, False),
        (164, 100, 300, "2. Clique sur « Générer le résumé IA »", BLUE, False),
        (208, 300, 100, "3. Passe à l'état « En attente » (anti-doublon)", MUTED, True),
        (252, 300, 515, "4. Réveille immédiatement la file d'attente", TEAL, False),
        (296, 515, 515, "5. État « En cours », extrait et segmente le PDF", TEAL, False),
        (344, 515, 730, "6. Envoie le texte du cours (aucune donnée perso.)", BLUE, False),
        (388, 730, 515, "7. Retourne le résumé HTML structuré (ou erreur)", TEAL, True),
        (432, 515, 300, "8. Enregistre modèle, durée → état « À vérifier »", TEAL, False),
        (476, 100, 300, "9. Relit, valide (Vérifié par = Prof.) et publie", GREEN, False),
        (516, 900, 300, "10. Consulte le résumé IA publié de sa filière", NAVY, False),
    ]
    for y, x1, x2, lbl, col, dashed in steps:
        if x1 == x2:
            s += f'<path d="M {x1} {y-8} H {x1+45} V {y+10} H {x1+6}" fill="none" stroke="{col}" stroke-width="1.8"/>\n'
            s += arrow_head(x1 + 20, y + 10, x1, y + 10, color=col, size=7.5)
            s += f'<text x="{x1+52}" y="{y+4}" font-family="{FONT}" font-size="11" fill="{TEXT}">{escape(lbl)}</text>\n'
        else:
            s += arrow_line(x1, y, x2, y, color=col, width=1.8, dashed=dashed)
            tx = (x1 + x2) / 2
            s += f'<rect x="{tx-142}" y="{y-19}" width="284" height="15" fill="#FFF"/>\n'
            s += f'<text x="{tx}" y="{y-7}" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{TEXT}">{escape(lbl)}</text>\n'

    s += "</svg>"
    save_diagram("05_sequence_generation_ia", s)


# ------------------------------------------------------------ 6. Pipeline migration
def make_pipeline_migration():
    w, h = 980, 455
    s = svg_header(w, h, "Pipeline de migration Excel vers Odoo (données V2 vérifiées)")

    stages = [
        (30, 68, 210, 260, "1. Sources brutes (Excel)", [
            "• 7 fichiers (année 2026-2027)",
            "• 586 lignes brutes au total :",
            "  - Étudiants (41), Profs (11)",
            "  - Modules/Filières (13)",
            "  - Horaires (15)",
            "  - Contrôles (13), Examens (13)",
            "  - Notes (480)",
            "• 39 anomalies injectées",
        ], LIGHT_AMBER, AMBER, AMBER),
        (270, 68, 225, 260, "2. Profilage & Nettoyage", [
            "• Normalisation : dates, tél.,",
            "  casse, domaine .uiz.ac.ma",
            "• Note « AB » → absent = vrai",
            "• 6 corrections de cellules",
            "• 39 domaines email migrés",
            "• 16 lignes rejetées (CSV)",
            "• Registre de réconciliation",
            "  exhaustif : 62 décisions",
        ], LIGHT_BLUE, BLUE, BLUE),
        (525, 68, 215, 260, "3. Import ORM idempotent", [
            "• Ordre référentiel strict :",
            "  Filières (2) → Modules (12)",
            "  → Profs (10) → Étudiants (40)",
            "  → Évaluations (11 CT + 11 EX)",
            "  → Séances datées (12)",
            "  → Notes (438 importées)",
            "• 36 refus RG-18 sur notes",
            "  d'évaluations rejetées",
        ], LIGHT_TEAL, TEAL, TEAL),
        (770, 68, 185, 260, "4. Calculs & Contrôle", [
            "• Calcul 40 % CT + 60 % EX :",
            "  197 notes finales calculées",
            "  (23 ignorées dont AB)",
            "• 50 contacts créés",
            "• 10 fiches employés RH",
            "• 22 événements Calendrier",
            "• 42 surveillances miroirs",
            "• 2e passage = 0 création",
        ], LIGHT_GREEN, GREEN, GREEN),
    ]

    for x, y, bw, bh, title, lines, fl, st, tb in stages:
        s += box(x, y, bw, bh, title, lines, fill=fl, stroke=st, title_bg=tb)

    for ax1, ax2 in [(240, 270), (495, 525), (740, 770)]:
        s += arrow_line(ax1, 198, ax2, 198, color=NAVY, width=2.4)

    s += box(30, 352, 925, 76, "RÉCONCILIATION DES CHIFFRES DE MIGRATION", [
        "• 586 brutes − 16 rejets nettoyage = 570 nettoyées − 36 refus RG-18 = 534 lignes sources importées dans Odoo.",
        "• 438 notes importées (218 contrôles + 220 examens) + 197 notes finales calculées = 635 enregistrements de notes en base.",
    ], fill=CARD_BG, stroke=NAVY, title_bg=NAVY)

    s += "</svg>"
    save_diagram("06_pipeline_migration", s)


if __name__ == "__main__":
    make_as_is_to_be()
    make_architecture()
    make_use_cases()
    make_mcd()
    make_sequence_ia()
    make_pipeline_migration()
