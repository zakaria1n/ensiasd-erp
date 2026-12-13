# -*- coding: utf-8 -*-
from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class EnsiasdNote(models.Model):
    """Note d'un étudiant pour un module (contrôle, examen ou note finale)."""

    _name = "ensiasd.note"
    _description = "Note"
    _inherit = ["mail.thread"]
    _order = "etudiant_id, module_id, type"
    _rec_names_search = ["etudiant_id", "module_id"]

    etudiant_id = fields.Many2one("ensiasd.etudiant", "Étudiant", required=True, ondelete="cascade", index=True)
    module_id = fields.Many2one("ensiasd.module", "Module", required=True, ondelete="cascade", index=True)
    filiere_id = fields.Many2one(
        related="etudiant_id.filiere_id", store=True
    )
    type = fields.Selection(
        [("controle", "Contrôle"), ("examen", "Examen"), ("finale", "Note finale")],
        "Type", required=True, default="controle",
    )
    valeur = fields.Float("Note", required=True, digits=(5, 2), tracking=True)
    session = fields.Selection(
        [("normale", "Normale"), ("rattrapage", "Rattrapage")],
        "Session", required=True, default="normale",
    )
    controle_id = fields.Many2one("ensiasd.controle", "Contrôle", ondelete="set null")
    examen_id = fields.Many2one("ensiasd.examen", "Examen", ondelete="set null")
    professeur_id = fields.Many2one(
        "ensiasd.professeur", "Saisie par", ondelete="set null",
        compute="_compute_professeur", store=True, readonly=False,
    )
    annee_id = fields.Many2one(
        related="etudiant_id.annee_id", store=True,
    )
    appreciation = fields.Char("Appréciation", compute="_compute_appreciation")
    active = fields.Boolean(default=True)

    _check_valeur_0_20 = models.Constraint(
        "CHECK(valeur >= 0 AND valeur <= 20)",
        "RG-03 : une note doit être comprise entre 0 et 20.",
    )
    _check_note_uniq = models.Constraint(
        "UNIQUE(etudiant_id, module_id, type, session)",
        "RG : une seule note par type et session pour ce couple étudiant/module.",
    )

    @api.depends("module_id")
    def _compute_professeur(self):
        for rec in self:
            rec.professeur_id = rec.module_id.responsable_id or rec.module_id.professeur_ids[:1]

    @api.depends("valeur")
    def _compute_appreciation(self):
        for rec in self:
            if rec.valeur >= 16:
                rec.appreciation = "Très bien"
            elif rec.valeur >= 14:
                rec.appreciation = "Bien"
            elif rec.valeur >= 12:
                rec.appreciation = "Assez bien"
            elif rec.valeur >= 10:
                rec.appreciation = "Passable"
            else:
                rec.appreciation = "Insuffisant"

    @api.constrains("etudiant_id", "module_id")
    def _check_etudiant_module_compatibles(self):
        """RG-04 : l'étudiant doit appartenir à la filière du module."""
        for rec in self:
            if rec.etudiant_id.filiere_id != rec.module_id.filiere_id:
                raise ValidationError(
                    _("RG-04 : %s est inscrit(e) en %s mais le module %s appartient à %s.")
                    % (rec.etudiant_id.display_name,
                       rec.etudiant_id.filiere_id.code,
                       rec.module_id.code,
                       rec.module_id.filiere_id.code)
                )

    def _weight_control(self):
        """Poids du contrôle dans la note finale (configurable, défaut 40 %)."""
        w = self.env["ir.config_parameter"].sudo().get_float(
            "ensiasd_school.final_weight_control", 0.4
        )
        if not (0.0 <= w <= 1.0):
            raise UserError(
                _("Le poids du contrôle doit être entre 0 et 1 (paramètre "
                  "ensiasd_school.final_weight_control = %s).") % w
            )
        return w

    @api.model
    def calculer_notes_finales(self, module_id=None):
        """Calcule/enregistre les notes finales : w*contrôle + (1-w)*examen.

        Formule proposée par défaut (40 % / 60 %) — non officielle, configurable.
        """
        self = self.with_context(skip_record_rule=True)
        domain = [("type", "=", "examen")]
        if module_id:
            domain.append(("module_id", "=", module_id))
        notes_examen = self.search(domain)
        created = updated = skipped = 0
        for nex in notes_examen:
            nctrl = self.search(
                [
                    ("etudiant_id", "=", nex.etudiant_id.id),
                    ("module_id", "=", nex.module_id.id),
                    ("type", "=", "controle"),
                    ("session", "=", nex.session),
                ],
                limit=1,
            )
            if not nctrl:
                skipped += 1
                continue
            w = self._weight_control()
            finale = w * nctrl.valeur + (1 - w) * nex.valeur
            finale = round(finale, 2)
            existante = self.search(
                [
                    ("etudiant_id", "=", nex.etudiant_id.id),
                    ("module_id", "=", nex.module_id.id),
                    ("type", "=", "finale"),
                    ("session", "=", nex.session),
                ],
                limit=1,
            )
            vals = {"valeur": finale}
            if existante:
                existante.write(vals)
                updated += 1
            else:
                self.create(
                    {
                        "etudiant_id": nex.etudiant_id.id,
                        "module_id": nex.module_id.id,
                        "type": "finale",
                        "session": nex.session,
                        **vals,
                    }
                )
                created += 1
        return {"created": created, "updated": updated, "skipped": skipped}

    def action_recalculer_finales_module(self):
        """Bouton : recalcule les notes finales du module courant."""
        for rec in self:
            module = rec.module_id
            break
        res = self.calculer_notes_finales(module_id=module.id)
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": "Notes finales recalculées",
                "message": "%s créée(s), %s mise(s) à jour, %s sans contrôle (ignorée(s))."
                % (res["created"], res["updated"], res["skipped"]),
                "type": "success",
            },
        }

    # --- Sécurité serveur : RG-05 (prof limité à ses modules) -----------------
    def _get_professeur_courant(self):
        user = self.env.user
        return self.env["ensiasd.professeur"].sudo().search(
            [("user_id", "=", user.id)], limit=1
        )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        prof = self._get_professeur_courant()
        if prof and not self.env.su:
            interdits = records.filtered(
                lambda n: n.module_id not in prof.module_ids
            )
            if interdits:
                raise UserError(
                    _("RG-05 : vous ne pouvez saisir des notes que pour vos modules affectés.")
                )
        return records

    def write(self, vals):
        res = super().write(vals)
        prof = self._get_professeur_courant()
        if prof and not self.env.su and any(k in vals for k in ("valeur", "etudiant_id", "module_id")):
            interdits = self.filtered(
                lambda n: n.module_id not in prof.module_ids
            )
            if interdits:
                raise UserError(
                    _("RG-05 : vous ne pouvez modifier des notes que pour vos modules affectés.")
                )
        return res
