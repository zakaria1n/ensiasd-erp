# Sonde d'audit V1 (partie B) — SANS commit.
import logging
logging.disable(logging.CRITICAL)
from odoo.exceptions import AccessError, UserError, ValidationError
def res(label, fn):
    try:
        v = fn(); print(f"[{label}] OK -> {str(v)[:170]}")
    except Exception as e:
        print(f"[{label}] REFUS {type(e).__name__} -> {str(e)[:130].replace(chr(10),' ')}")

E = env["ensiasd.etudiant"].sudo(); M = env["ensiasd.module"].sudo(); P = env["ensiasd.professeur"].sudo()
F = env["ensiasd.filiere"].sudo(); C = env["ensiasd.controle"].sudo(); X = env["ensiasd.examen"].sudo(); S = env["ensiasd.seance"].sudo()
# Utilisateurs : interne ou portail ?
for u in env["res.users"].sudo().search([("login", "in", ["e2026001", "e2026023", "a.elmansouri", "admin.ensiasd"])]):
    print("[utilisateurs]", u.login, "| interne:", u._is_internal(), "| share:", u.share, "| groupes ENSIASD:", [g.name for g in u.all_group_ids if 'ENSIASD' in g.full_name])
# Identité professeur : partenaires
for p in P.search([], limit=3):
    print("[identité prof]", p.matricule, "| partenaire fiche:", p.partner_id.id, "| contact employé:", p.employee_id.work_contact_id.id, "| partenaire compte:", p.user_id.partner_id.id if p.user_id else None)

# Cohérence calendrier : supprimer l'événement d'un examen puis modifier l'examen
x = X.search([], limit=1)
ev = x.event_id; ev_id = ev.id
ev.unlink()
x.write({"salle": x.salle + " bis"})
print("[calendrier] événement supprimé puis examen modifié -> événement recréé:", bool(x.event_id), "(attendu True)")
env.cr.rollback()

# Conflits non couverts ?
base = {"date_eval": "2026-07-01", "heure_debut": 8.5, "duree_heures": 2.0, "professeur_id": P.search([], limit=1).id}
e1 = X.create(dict(base, name="AUDIT-X1", module_id=M.search([], limit=1).id, salle="SALLE-AUDIT"))
res("2 examens même salle même créneau", lambda: X.create(dict(base, name="AUDIT-X2", module_id=M.search([], limit=1).id, salle="SALLE-AUDIT")))
m2 = M.search([("filiere_id", "=", M.search([], limit=1).filiere_id.id), ("id", "!=", M.search([], limit=1).id)], limit=1)
res("2 examens même filière même créneau (salles différentes)", lambda: X.create(dict(base, name="AUDIT-X3", module_id=m2.id, salle="SALLE-B")))
res("2 examens même professeur responsable même créneau (salles/filières différentes)", lambda: X.create({"date_eval": "2026-07-02", "heure_debut": 8.5, "duree_heures": 2.0, "professeur_id": P.search([], limit=1).id, "name": "AUDIT-X4", "module_id": M.search([("filiere_id", "!=", M.search([], limit=1).filiere_id.id)], limit=1).id, "salle": "SALLE-C"}))
se = S.search([], limit=1)
res("examen sur un créneau où le prof respons. donne cours (surveillance vs enseignement)", lambda: X.create({"date_eval": "2026-06-03", "heure_debut": 8.5, "duree_heures": 2.0, "professeur_id": se.professeur_id.id, "name": "AUDIT-X5", "module_id": M.search([("filiere_id", "!=", se.filiere_id.id)], limit=1).id, "salle": "SALLE-D", "surveillant_ids": []}))
res("examen dans une salle occupée par une séance", lambda: X.create({"date_eval": "2026-06-03", "heure_debut": 8.5, "duree_heures": 2.0, "professeur_id": P.search([("id", "not in", se.professeur_id.ids)], limit=1).id, "name": "AUDIT-X6", "module_id": M.search([("filiere_id", "!=", se.filiere_id.id)], limit=1).id, "salle": se.salle, "surveillant_ids": []}))
res("examen pour la filière qui a cours à ce créneau", lambda: X.create({"date_eval": "2026-06-03", "heure_debut": 8.5, "duree_heures": 2.0, "professeur_id": P.search([("id", "not in", se.professeur_id.ids)], limit=1).id, "name": "AUDIT-X7", "module_id": se.module_id.id, "salle": "SALLE-E", "surveillant_ids": []}))
res("évaluation datée hors année (2015)", lambda: X.create({"date_eval": "2015-01-01", "heure_debut": 8.5, "duree_heures": 2.0, "professeur_id": P.search([], limit=1).id, "name": "AUDIT-X8", "module_id": M.search([], limit=1).id, "salle": "SALLE-F"}))
# Séances : adjacentes et modification
res("séance adjacente (fin = début) même prof même salle", lambda: S.create({"jour": "samedi", "heure_debut": 10.5, "heure_fin": 12.5, "module_id": se.module_id.id, "professeur_id": se.professeur_id.id, "salle": "ADJ"}))
s_adm = S.create({"jour": "samedi", "heure_debut": 14.0, "heure_fin": 16.0, "module_id": se.module_id.id, "professeur_id": se.professeur_id.id, "salle": "ADM1"})
res("modification d'une séance -> conflit créé", lambda: s_adm.write({"heure_debut": 10.0, "heure_fin": 12.0}))
res("séance avec un prof qui n'enseigne pas le module", lambda: S.create({"jour": "dimanche" if False else "mercredi", "heure_debut": 18.0, "heure_fin": 20.0, "module_id": se.module_id.id, "professeur_id": P.search([("id", "not in", se.module_id.professeur_ids.ids)], limit=1).id, "salle": "HORS-MOD"}))
res("séance le samedi (hors semaine type?)", lambda: True)
env.cr.rollback()

# Moyennes : non pondérée vs pondérée par coefficients
for f in F.search([]):
    fins = env["ensiasd.note"].sudo().search([("type", "=", "finale"), ("etudiant_id.filiere_id", "=", f.id)])
    simple = sum(fins.mapped("valeur")) / len(fins)
    pond = sum(n.valeur * n.module_id.coefficient for n in fins) / sum(n.module_id.coefficient for n in fins)
    print("[moyennes]", f.code, "| V1 (moyenne simple des finales):", round(f.moyenne_generale, 4), "| pondérée par coefficients:", round(pond, 4), "| écart:", round(pond - f.moyenne_generale, 4))
# Pivot stats sans filtre : mélange ctrl/exam/finale ?
st = env["ir.actions.act_window"].sudo().browse(env.ref("ensiasd_school.action_ensiasd_note_stats").id)
print("[stats] action stats context/domain:", st.context, st.domain)
# Preuves IA
for r in env["ensiasd.resume_ia"].sudo().search([]):
    print("[IA]", r.module_id.code, "| etat:", r.etat, "| modèle:", r.modele_utilise, "| t:", r.temps_generation, "| seg:", r.nb_segments, "| chars:", r.nb_caracteres_source, "| msgs chatter:", len(r.message_ids), "| créé:", r.create_date, "| vérifié par:", r.verifie_par.name)
sup = env["ensiasd.support"].sudo().search([])
print("[supports]", [(s.name[:30], s.etat, s.fichier_nom) for s in sup])
# Absence de contrôles liés aux notes
print("[notes] controle_id renseigné:", env["ensiasd.note"].sudo().search_count([("controle_id", "!=", False)]), "| examen_id renseigné:", env["ensiasd.note"].sudo().search_count([("examen_id", "!=", False)]), "/", env["ensiasd.note"].sudo().search_count([]))
# Utilisateurs sans profil / profs sans compte
print("[comptes] professeurs sans compte:", env["ensiasd.professeur"].sudo().search_count([("user_id", "=", False)]), "/", env["ensiasd.professeur"].sudo().search_count([]), "| étudiants sans compte:", env["ensiasd.etudiant"].sudo().search_count([("user_id", "=", False)]))
env.cr.rollback()
