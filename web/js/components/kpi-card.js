import { h } from "../util/dom.js";

export function kpiCard({ label, value, hint, tone = "neutral" }) {
  return h("article", { className: `kpi-card kpi-card--${tone}` },
    h("p", { className: "kpi-card__label" }, label),
    h("strong", { className: "kpi-card__value" }, value),
    h("p", { className: "kpi-card__hint" }, hint));
}
