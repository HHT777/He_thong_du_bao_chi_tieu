import { h, svg } from "../util/dom.js";
import { t } from "../i18n/vi.js";
import { decimal } from "../util/format.js";
import { dataTable } from "../components/table.js";

export function calibrationPoints(metrics) {
  return [10, 15, 20, 25].filter((day) => metrics?.[String(day)]?.brier != null
    && metrics[String(day)].ece10 != null).map((day) => ({ day,
    brier: Number(metrics[String(day)].brier), ece: Number(metrics[String(day)].ece10) }));
}

export function calibrationChart(metrics) {
  const points = calibrationPoints(metrics);
  if (!points.length) return h("p", {}, t("labCalibrationEmpty"));
  const x = (day) => 32 + (day - 10) * 22;
  const y = (value) => 185 - value * 900;
  const path = (key) => points.map((row, index) =>
    `${index ? "L" : "M"}${x(row.day)},${y(row[key])}`).join(" ");
  const chart = svg("svg", { viewBox: "0 0 420 220", role: "img",
    "aria-label": t("labCalibrationAria"), class: "calibration-chart" },
  svg("path", { d: path("brier"), class: "chart-spent" }),
  svg("path", { d: path("ece"), class: "chart-limit" }),
  ...points.map((row) => svg("text", { x: x(row.day), y: 208, class: "chart-label" },
    String(row.day))));
  const visual = h("div", { className: "chart-canvas" }, chart);
  const table = dataTable([t("mark"), t("labBrier"), t("labEce")],
    points.map((row) => [t("dayMark", { day: row.day }), decimal(row.brier), decimal(row.ece)]));
  table.hidden = true;
  const toggle = h("button", { type: "button", className: "button button--quiet" }, t("chartTable"));
  toggle.addEventListener("click", () => {
    table.hidden = !table.hidden;
    visual.hidden = !visual.hidden;
    toggle.textContent = table.hidden ? t("chartTable") : t("chartVisual");
  });
  return h("div", { className: "chart-wrap" },
    h("div", { className: "chart-legend" },
      h("span", {}, t("labBrier")), h("span", {}, t("labEce"))),
    visual, table, h("div", { className: "chart-actions" }, toggle));
}
