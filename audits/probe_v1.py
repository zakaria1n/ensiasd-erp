# Sonde d'audit V1 — exécutée dans Odoo Shell SANS commit (rollback à la sortie).
from odoo.exceptions import AccessError, UserError, ValidationError
import logging
logging.disable(logging.CRITICAL)
U = env["res.users"].sudo()
etu1 = U.search([("login", "=", "e2026001")], limit=1)
etu2 = U.search([("login", "=", "e2026023")], limit=1)
prof1 = U.search([("login", "=", "a.elmansouri")], limit=1)
admin = U.search([("login", "=", "admin.ensiasd")], limit=1)
def res(label, fn):
    try:
        v = fn()
        print(f"[{label}] OK -> {str(v)[:160]}")
    except Exception as e:
        print(f"[{label}] REFUS {type(e).__name__} -> {str(e)[:110].replace(chr(10),' ')}")

# 1. Identité : partenaires par étudiant
E = env["ensiasd.etudiant"].sudo()
e1 = E.search([("matricule", "=", "E2026001")], limit=1)
print("[identité] partenaire fiche étudiant:", e1.partner_id.id, "| partenaire du compte utilisateur:", e1.user_id.partner_id.id, "| identiques:", e1.partner_id == e1.user_id.partner_id)
print("[identité] partenaires liés à E2026001 (nom):", env["res.partner"].sudo().search([("name", "=", e1.partner_id.name)]).ids)

# 2. Contacts visibles par un étudiant (interne)
print("[contacts] partenaires lisibles par l'étudiant e2026001:", env["res.partner"].with_user(etu1).search_count([]), "/", env["res.partner"].sudo().search_count([]))
print("[contacts] un étudiant lit l'email d'un autre étudiant:", env["res.partner"].with_user(etu1).browse(E.search([("matricule","=","E2026002")],limit=1).partner_id.id).exists().email)
print("[employés] fiches employé lisibles par l'étudiant:", env["hr.employee"].with_user(etu1).search_count([]))
print("[contacts] partenaires lisibles par le professeur P001:", env["res.partner"].with_user(prof1).search_count([]))

# 3. Étudiant A lit les notes de B (accès direct)
N = env["ensiasd.note"].sudo()
note_b = N.search([("etudiant_id.matricule", "=", "E2026023")], limit=1)
res("etu lit note de B (read direct)", lambda: N.with_user(etu1).browse(note_b.id).read(["valeur"]))
res("etu modifie sa note", lambda: N.with_user(etu1).browse(N.search([("etudiant_id.matricule","=","E2026001")],limit=1).id).write({"valeur": 20}))
res("etu crée une note", lambda: env["ensiasd.note"].with_user(etu1).create({"etudiant_id": e1.id, "module_id": N.search([("etudiant_id","=",e1.id)],limit=1).module_id.id, "type": "controle", "valeur": 12}))
res("etu export web_search_read de toutes les notes", lambda: env["ensiasd.note"].with_user(etu1).web_search_read([("valeur", ">", 0)], ["valeur"]))
res("etu lit fiche d'un autre étudiant", lambda: env["ensiasd.etudiant"].with_user(etu1).search([]).mapped("matricule"))
res("etu lit tous les étudiants (search_count)", lambda: env["ensiasd.etudiant"].with_user(etu1).search_count([]))

# 4. Pièces jointes : support non publié / autre filière
S = env["ensiasd.support"].sudo()
Att = env["ir.attachment"]
s_pub_gi = S.search([("module_id.code", "=", "GI-103")], limit=1)
att_gi = Att.sudo().search([("res_model", "=", "ensiasd.support"), ("res_field", "=", "fichier"), ("res_id", "=", s_pub_gi.id)], limit=1)
s_sd = S.search([("module_id.filiere_id.code", "=", "SDIA2")], limit=1)
att_sd = Att.sudo().search([("res_model", "=", "ensiasd.support"), ("res_field", "=", "fichier"), ("res_id", "=", s_sd.id)], limit=1)
res("etu GI2 lit fichier support GI2 publié (pièce jointe directe)", lambda: Att.with_user(etu1).browse(att_gi.id).read(["name"]))
res("etu GI2 lit fichier support SDIA2 publié (pièce jointe directe)", lambda: Att.with_user(etu1).browse(att_sd.id).read(["name"]))
res("etu SDIA2 lit fichier support SDIA2", lambda: Att.with_user(etu2).browse(att_sd.id).read(["name"]))
res("etu GI2 lit champ fichier du support SDIA2", lambda: S.with_user(etu1).browse(s_sd.id).read(["fichier"]))
res("etu recherche pièces jointes (search ir.attachment)", lambda: Att.with_user(etu1).search([("res_model","=","ensiasd.support")]).ids)

# 5. Résumés : étudiant crée / publie
R = env["ensiasd.resume_ia"].sudo()
res("etu crée un résumé", lambda: env["ensiasd.resume_ia"].with_user(etu1).create({"support_id": s_pub_gi.id}))
res("etu publie (action_publier) un résumé", lambda: R.with_user(etu1).browse(R.search([("module_id.code","=","GI-103")],limit=1).id).action_publier())
res("etu change l'état via write", lambda: R.with_user(etu1).browse(R.search([("module_id.code","=","GI-103")],limit=1).id).write({"etat": "brouillon"}))
res("etu déclenche action_generer", lambda: R.with_user(etu1).browse(R.search([("module_id.code","=","GI-103")],limit=1).id).action_generer())

# 6. Professeur P001 : hors périmètre
M = env["ensiasd.module"].sudo()
mod_sd = M.search([("code", "=", "SD-201")], limit=1)
res("prof crée un support sur un module qu'il n'enseigne pas (SD-201)", lambda: env["ensiasd.support"].with_user(prof1).create({"name": "x", "module_id": mod_sd.id, "fichier_nom": "a.pdf", "fichier": "AAAA"}))
res("prof crée une note de type FINALE", lambda: env["ensiasd.note"].with_user(prof1).create({"etudiant_id": e1.id, "module_id": M.search([("code","=","GI-101")],limit=1).id, "type": "finale", "valeur": 19}))
fin = N.search([("type", "=", "finale"), ("module_id.code", "=", "GI-101")], limit=1)
res("prof modifie une note FINALE existante", lambda: N.with_user(prof1).browse(fin.id).write({"valeur": 19.5}))
res("prof écrit les champs techniques d'un résumé (modele, verifie_par)", lambda: R.with_user(prof1).browse(R.search([("module_id.code","=","GI-103")],limit=1).id).write({"modele_utilise": "FAUX", "verifie_par": admin.id}))
res("prof déclenche calculer_notes_finales", lambda: env["ensiasd.note"].with_user(prof1).calculer_notes_finales())
res("etu déclenche calculer_notes_finales", lambda: env["ensiasd.note"].with_user(etu1).calculer_notes_finales())
P = env["ensiasd.professeur"].sudo()
p2 = P.search([("matricule", "=", "P002")], limit=1)
p2.write({"user_id": False})
res("prof P001 appelle action_creer_utilisateur sur la fiche de P002", lambda: P.with_user(prof1).browse(p2.id).action_creer_utilisateur())
res("prof modifie la fiche de P002 (nom)", lambda: P.with_user(prof1).browse(p2.id).write({"nom": "X"}))
res("prof modifie une séance (write)", lambda: env["ensiasd.seance"].with_user(prof1).browse(env["ensiasd.seance"].sudo().search([],limit=1).id).write({"salle": "ZZ"}))
res("prof crée un étudiant", lambda: env["ensiasd.etudiant"].with_user(prof1).create({"matricule": "ZZ1", "nom": "Z", "prenom": "Z", "filiere_id": e1.filiere_id.id}))
env.cr.rollback()
