# -*- coding: utf-8 -*-
from odoo import api, fields, models


class EnsiasdSettingsWizard(models.TransientModel):
    """Assistant de paramétrage ENSIASD (Configuration → Paramètres).

    Formule de note finale et fournisseur IA. Les secrets (clé API) ne sont
    jamais saisis ici : ils viennent de l'environnement (.env).
    """

    _name = "ensiasd.settings.wizard"
    _description = "Paramètres ENSIASD"

    poids_controle_final = fields.Float(
        "Poids du contrôle dans la note finale",
        help="Formule proposée (non officielle) : note finale = poids × contrôle + (1 − poids) × examen. "
             "Défaut : 0,4 (40 % contrôle, 60 % examen).",
    )
    fournisseur_ia = fields.Selection(
        [
            ("openai_compatible", "API compatible OpenAI"),
            ("mock", "Mock (tests uniquement)"),
        ],
        "Fournisseur IA",
        help="Fournisseur du service de résumé. La clé API est lue depuis la variable "
             "d'environnement ENSIASD_AI_API_KEY (jamais stockée en base).",
    )
    modele_ia = fields.Char("Modèle IA")

    def execute(self):
        self.ensure_one()
        icp = self.env["ir.config_parameter"].sudo()
        icp.set_float("ensiasd_school.final_weight_control", self.poids_controle_final)
        icp.set_str("ensiasd_school.ai_provider", self.fournisseur_ia)
        icp.set_str("ensiasd_school.ai_model", self.modele_ia)
        return {"type": "ir.actions.act_window_close"}

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        icp = self.env["ir.config_parameter"].sudo()
        if "poids_controle_final" in fields_list:
            res["poids_controle_final"] = icp.get_float("ensiasd_school.final_weight_control", 0.4)
        if "fournisseur_ia" in fields_list:
            res["fournisseur_ia"] = icp.get_str("ensiasd_school.ai_provider", "openai_compatible")
        if "modele_ia" in fields_list:
            res["modele_ia"] = icp.get_str("ensiasd_school.ai_model", "gemini-3.5-flash-lite")
        return res
