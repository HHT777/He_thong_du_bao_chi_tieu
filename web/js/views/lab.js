import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";
import { decimal, percent } from "../util/format.js";
import { api } from "../api.js";
import { appShell, themeButton } from "../components/app-shell.js";
import { dataTable } from "../components/table.js";
import { skeleton } from "../components/skeleton.js";
import { emptyState } from "../components/empty-state.js";
import { calibrationChart } from "../charts/reliability.js";

const SCENARIOS = ["S0", "S1", "S2", "S3"];
const MODELS = ["lr", "rf", "xgb"];
const MARKS = ["10", "15", "20", "25"];

function section(title, body) {
  return h("section", { className: "panel" }, h("h2", {}, title), body);
}

function renderLab(container, results, model) {
  const figures = results.figures;
  const wapeRows = SCENARIOS.flatMap((scenario) => MODELS.map((method) => [
    scenario, method.toUpperCase(), ...MARKS.map((day) =>
      percent(figures.scenarios[scenario].wape[method][day])),
  ]));
  const costRows = SCENARIOS.map((scenario) => [scenario,
    ...MODELS.map((method) => decimal(figures.scenarios[scenario].cost3[method]))]);
  const berkaRows = MODELS.map((method) => [method.toUpperCase(),
    ...MARKS.map((day) => percent(figures.berka.wape[method][day])),
    decimal(figures.berka.cost3[method])]);
  container.replaceChildren(
    h("header", { className: "page-header" },
      h("div", {}, h("h1", {}, t("lab")), h("p", {}, t("labIntro"))), themeButton()),
    h("div", { className: "view-stack" },
      section(t("labSimulation"), h("div", {},
        h("p", {}, t("labScenarios")), h("p", {}, results.disclaimer))),
      section(t("labWape"), dataTable([t("labScenario"), t("labMethod"), ...MARKS.map((d) => t("dayMark", { day: d }))],
        wapeRows)),
      section(t("labCost"), dataTable([t("labScenario"), ...MODELS.map((name) => name.toUpperCase())], costRows)),
      section(t("labCalibration"), h("div", {},
        calibrationChart(figures.scenarios.S0.calibration),
        h("p", {}, t("labCalibrationLimit")))),
      section(t("labBerkaTitle"), h("div", {},
        h("p", {}, t("labBerka")), h("p", {}, t("labFinding")),
        dataTable([t("labMethod"), ...MARKS.map((d) => t("dayMark", { day: d })),
          t("labCost")], berkaRows))),
      section(t("labModel"), h("div", {},
        h("p", {}, t("labModelValue", { method: model.method.toUpperCase(),
          policy: t(model.recommended_alert_policy === "theta" ? "policyTheta" : "policyProbability") })),
        h("ul", {}, model.known_limitations.map((item) => h("li", {}, item))))),
      h("p", {}, t("labSource"))));
}

export function labView() {
  const content = h("div", { className: "view-content" }, skeleton(3));
  async function load() {
    content.replaceChildren(skeleton(3));
    try {
      const [results, model] = await Promise.all([
        api.get("/api/lab/results"), api.get("/api/lab/model"),
      ]);
      if (content.isConnected) renderLab(content, results, model);
    } catch (error) {
      if (content.isConnected) content.replaceChildren(emptyState(t("requestFailed"), error.message,
        h("button", { type: "button", className: "button", onClick: load }, t("retry"))));
    }
  }
  queueMicrotask(load);
  return appShell(content, "/lab");
}
