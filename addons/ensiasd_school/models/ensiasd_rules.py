# -*- coding: utf-8 -*-
"""Référentiel unique des règles de gestion (RG) du module ENSIASD Scolarité.

Source de vérité partagée par le code (messages d'erreur), les tests et la documentation :
le tableau des règles du rapport et de TRACEABILITY.md est généré à partir de ce fichier.
"""

# id -> (intitulé court, description métier, mise en œuvre)
RG_REFERENTIEL = {
    "RG-01": ("Matricule étudiant unique",
              "Chaque étudiant possède un matricule unique dans toute la base.",
              "Contrainte SQL UNIQUE"),
    "RG-02": ("Identifiant professeur unique",
              "Chaque professeur possède un identifiant (matricule) unique.",
              "Contrainte SQL UNIQUE"),
    "RG-03": ("Note comprise entre 0 et 20",
              "Une note est comprise entre 0 et 20 ; une absence est signalée explicitement et ne vaut pas zéro.",
              "Contrainte SQL CHECK + validation Python"),
    "RG-04": ("Étudiant et module de la même filière",
              "Une note ne peut concerner qu'un étudiant inscrit dans la filière du module.",
              "Contrainte métier (création et modification)"),
    "RG-05": ("Professeur limité à ses modules pour les notes",
              "Un professeur ne saisit ou ne modifie que les notes des modules qui lui sont affectés.",
              "Domaine de sécurité + contrôle serveur dans create/write"),
    "RG-06": ("Un étudiant ne peut ni créer, ni modifier, ni supprimer de note",
              "L'étudiant accède à ses notes en lecture seule.",
              "Droit de lecture seul (ir.access)"),
    "RG-07": ("Un étudiant ne consulte que ses propres notes",
              "Aucun étudiant ne peut lire la note d'un autre étudiant.",
              "Domaine de sécurité sur ensiasd.note"),
    "RG-08": ("Intégrité référentielle des objets scolaires",
              "Les filières, modules, personnes, évaluations et notes restent cohérents entre eux.",
              "Champs requis, ondelete restrict/cascade, champs calculés"),
    "RG-09": ("Emploi du temps sans conflit (professeur, salle, filière)",
              "Deux séances ne se chevauchent ni pour un professeur, ni dans une salle, ni pour une filière.",
              "Contrainte métier (création et modification)"),
    "RG-10": ("Un professeur n'est jamais affecté à deux activités simultanées",
              "Enseignements, responsabilités et surveillances d'un même professeur ne se chevauchent pas.",
              "Contrainte métier unifiée sur séances et évaluations"),
    "RG-11": ("Heure de fin postérieure à l'heure de début",
              "Une séance ou une évaluation se termine après avoir commencé.",
              "Contrainte métier + contrôle de durée"),
    "RG-12": ("Un support pédagogique est rattaché à un module enseigné par son déposant",
              "Le professeur ne dépose des supports que pour ses modules.",
              "Champ requis + contrôle serveur"),
    "RG-13": ("Un résumé IA reste lié à son document source",
              "Un résumé est toujours rattaché au support à partir duquel il a été généré.",
              "Relation obligatoire (suppression en cascade)"),
    "RG-14": ("Un étudiant n'accède qu'aux contenus publiés de sa filière",
              "Les supports et résumés ne sont visibles des étudiants que lorsqu'ils sont publiés et concernent leur filière.",
              "Domaines de sécurité sur support et résumé"),
    "RG-15": ("Une seule note par étudiant, module, type et session",
              "La double saisie d'une même note est impossible.",
              "Contrainte SQL UNIQUE"),
    "RG-16": ("Un professeur n'enseigne que les modules qui lui sont affectés",
              "Une séance ou une évaluation ne peut être confiée qu'à un professeur du module.",
              "Contrainte métier"),
    "RG-17": ("Les dates des séances et évaluations appartiennent à la période académique",
              "Aucune séance ni évaluation n'est planifiée hors de l'année universitaire.",
              "Contrainte métier"),
    "RG-18": ("Une note n'est saisie que pour une évaluation passée et non annulée",
              "La note est automatiquement rattachée à l'évaluation correspondante.",
              "Champ calculé + contrôle serveur"),
    "RG-19": ("La note finale est calculée par le système et n'est pas modifiable manuellement",
              "Seul le moteur de calcul écrit les notes finales (formule configurable).",
              "Contrôle serveur dans create/write"),
    "RG-20": ("Aucune salle ni filière concernée par deux activités simultanées",
              "Une salle n'accueille pas deux activités à la fois ; une filière n'a pas deux activités en même temps.",
              "Contrainte métier unifiée sur séances et évaluations"),
}

# Hypothèses du projet (choix de simulation, non issues d'un règlement officiel de l'établissement)
HYPOTHESES = {
    "formule_note_finale": "Note finale = 40 % × note de contrôle + 60 % × note d'examen (poids configurable).",
    "validation_module": "Un module est considéré validé lorsque la note finale est supérieure ou égale à 10/20.",
    "moyenne": "La moyenne d'un étudiant est la moyenne de ses notes finales pondérée par les coefficients des modules ; "
               "elle n'est calculée que sur les modules disposant d'une note finale.",
    "absence": "Une absence (note signalée « AB ») ne vaut pas zéro : aucune note finale n'est calculée pour le module "
               "tant que la situation n'a pas été régularisée (rattrapage ou décision du jury).",
    "horaires": "Toutes les activités scolaires (séances, évaluations) se déroulent entre 06h00 et 22h00.",
}

# Messages d'erreur normalisés (placeholders nommés)
MESSAGES = {
    "RG-03": "la note doit être comprise entre 0 et 20 (ou l'absence doit être signalée).",
    "RG-04": "%(etudiant)s est inscrit(e) en %(filiere_etu)s mais le module %(module)s appartient à la filière %(filiere_mod)s.",
    "RG-05": "vous ne pouvez saisir ou modifier des notes que pour les modules qui vous sont affectés.",
    "RG-09": "%(cible)s est déjà occupé(e) par %(autre)s (%(creneau)s).",
    "RG-10": "le professeur %(prof)s est déjà affecté à %(autre)s (%(creneau)s).",
    "RG-11": "l'heure de fin doit être postérieure à l'heure de début.",
    "RG-12": "vous ne pouvez déposer des supports que pour les modules qui vous sont affectés.",
    "RG-15": "une note existe déjà pour cet étudiant, ce module et cette session.",
    "RG-16": "le professeur %(prof)s n'est pas affecté au module %(module)s.",
    "RG-17": "la date du %(date)s est hors de la période académique %(annee)s (%(periode)s).",
    "RG-18": "une note ne peut être saisie que pour une évaluation passée et non annulée de ce module.",
    "RG-19": "la note finale est calculée automatiquement par le système et ne peut pas être saisie ou modifiée manuellement.",
    "RG-20": "%(cible)s est déjà concerné(e) par %(autre)s (%(creneau)s).",
}


def erreur(rg_id, **kwargs):
    """Message d'erreur normalisé « RG-xx — Intitulé : détail ». """
    if kwargs:
        try:
            detail = MESSAGES[rg_id] % kwargs
        except (KeyError, TypeError, ValueError):
            detail = MESSAGES[rg_id]
    else:
        detail = MESSAGES[rg_id]
    return "%s — %s : %s" % (rg_id, RG_REFERENTIEL[rg_id][0], detail)


def creneau(debut_utc, fin_utc):
    """Libellé lisible d'un intervalle (dates UTC stockées → heure locale)."""
    from datetime import timezone
    try:
        from zoneinfo import ZoneInfo
        locale = ZoneInfo("Africa/Casablanca")
    except Exception:  # noqa: BLE001
        locale = timezone.utc
    debut = debut_utc.replace(tzinfo=timezone.utc).astimezone(locale)
    fin = fin_utc.replace(tzinfo=timezone.utc).astimezone(locale)
    jours = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]
    return "%s %02d/%02d %02d:%02d–%02d:%02d" % (
        jours[debut.weekday()],
        debut.day, debut.month, debut.hour, debut.minute, fin.hour, fin.minute,
    )
