/** Tableau de bord administration : KPIs réels + graphiques Chart.js.

Owl 3 (Odoo 20) : état réactif via proxy() (same pattern que le rapport de
valorisation de stock du module account) ; les graphiques sont reconstruits
par le hook useChart à chaque re-rendu.
*/
import { Component, onWillStart, proxy, useProps } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { useChart } from "@web/core/utils/chart_hook";
import { standardActionServiceProps } from "@web/webclient/actions/action_plugin";

export class EnsiasdDashboardAdmin extends Component {
    static template = "ensiasd_school.DashboardAdmin";
    // Owl 3 : le schéma de props se déclare via useProps (pas de static props)
    props = useProps(standardActionServiceProps);

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = proxy({ kpis: {}, graph: null });
        this.barreChart = useChart(() => this.configBarre());
        this.anneauChart = useChart(() => this.configAnneau());
        onWillStart(async () => {
            this.state.kpis = await this.orm.call("ensiasd.dashboard", "kpis_admin", []);
            this.state.graph = await this.orm.call("ensiasd.dashboard", "graph_admin", []);
        });
    }

    configBarre() {
        const g = this.state.graph || { barre: { labels: [], data: [] } };
        return {
            type: "bar",
            data: {
                labels: g.barre.labels,
                datasets: [{
                    label: "Moyenne pondérée par filière",
                    data: g.barre.data,
                    backgroundColor: "#714B67",
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: { y: { suggestedMin: 0, suggestedMax: 20 } },
                plugins: { legend: { display: false } },
            },
        };
    }

    configAnneau() {
        const a = (this.state.graph || {}).anneau || { valides: 0, echecs: 0, attente: 0 };
        return {
            type: "doughnut",
            data: {
                labels: ["Modules validés", "Non validés", "En attente"],
                datasets: [{
                    data: [a.valides, a.echecs, a.attente],
                    backgroundColor: ["#28a745", "#dc3545", "#ffc107"],
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: "60%",
                plugins: { legend: { position: "bottom" } },
            },
        };
    }

    ouvrirFilieres() {
        this.action.doAction("ensiasd_school.action_ensiasd_filiere");
    }
    ouvrirNotes() {
        this.action.doAction("ensiasd_school.action_ensiasd_note");
    }
    ouvrirResumes() {
        this.action.doAction("ensiasd_school.action_ensiasd_resume");
    }
}

registry.category("actions").add("ensiasd_dashboard_admin", EnsiasdDashboardAdmin);
