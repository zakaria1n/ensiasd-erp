/** Tableau de bord professeur : mes modules, mon planning, mes résumés IA.

Owl 3 (Odoo 20) : état réactif via proxy().
*/
import { Component, onWillStart, proxy, useProps } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_plugin";

export class EnsiasdDashboardProf extends Component {
    static template = "ensiasd_school.DashboardProf";
    // Owl 3 : le schéma de props se déclare via useProps (pas de static props)
    props = useProps(standardActionServiceProps);

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = proxy({ data: null });
        onWillStart(async () => {
            this.state.data = await this.orm.call("ensiasd.dashboard", "data_professeur", []);
        });
    }

    ouvrirNotes() {
        this.action.doAction("ensiasd_school.action_ensiasd_note");
    }
    ouvrirEdt() {
        this.action.doAction("ensiasd_school.action_ensiasd_seance");
    }
    ouvrirResumes() {
        this.action.doAction("ensiasd_school.action_ensiasd_resume");
    }

    badgeEtat(etat) {
        return {
            attente: "text-bg-info",
            en_cours: "text-bg-info",
            a_verifier: "text-bg-warning",
            publie: "text-bg-success",
            erreur: "text-bg-danger",
        }[etat] || "text-bg-secondary";
    }
}

registry.category("actions").add("ensiasd_dashboard_prof", EnsiasdDashboardProf);
