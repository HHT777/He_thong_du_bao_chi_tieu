import { h, svg } from "../util/dom.js";
import { t } from "../i18n/vi.js";
import { vnd } from "../util/format.js";
import { daysInMonth, monthKey } from "../util/date.js";
import { bandPath, linearScale, niceTicks, polylinePath, stepPath } from "./axis.js";
import { dataTable } from "../components/table.js";

export function visibleExpenses(transactions, year, month, cutoffDay) {
  const maxDay = Math.min(Math.max(0, cutoffDay), daysInMonth(year, month));
  const prefix = `${monthKey(year, month)}-`;
  const asOf = `${prefix}${String(maxDay).padStart(2, "0")}`;
  return transactions.filter((transaction) => {
    const date = String(transaction.txn_date || "").slice(0, 10);
    const entered = String(transaction.entered_at || "").slice(0, 10);
    const day = Number(date.slice(8, 10));
    return transaction.kind === "expense" && date.startsWith(prefix) && date <= asOf
      && entered <= asOf && day >= 1 && day <= maxDay;
  });
}

export function buildCumulativePoints(transactions, year, month, cutoffDay) {
  const maxDay = Math.min(Math.max(0, cutoffDay), daysInMonth(year, month));
  const daily = new Array(maxDay + 1).fill(0);
  for (const transaction of visibleExpenses(transactions, year, month, cutoffDay)) {
    daily[Number(String(transaction.txn_date).slice(8, 10))] += Number(transaction.amount_vnd);
  }
  let cumulative = 0;
  return Array.from({ length: maxDay }, (_, index) => {
    cumulative += daily[index + 1];
    return { day: index + 1, value: cumulative };
  });
}

export function buildLimitSteps(limits, year, month, cutoffDay) {
  const prefix = monthKey(year, month);
  const asOf = `${prefix}-${String(cutoffDay).padStart(2, "0")}`;
  const visible = limits.filter((row) => row.category_id == null
    && String(row.effective_at).slice(0, 10) <= asOf)
    .sort((a, b) => String(a.effective_at).localeCompare(String(b.effective_at)) || a.version - b.version);
  const length = daysInMonth(year, month);
  let cursor = 0;
  let amount = null;
  return Array.from({ length }, (_, index) => {
    const day = index + 1;
    const date = `${prefix}-${String(day).padStart(2, "0")}`;
    while (cursor < visible.length && String(visible[cursor].effective_at).slice(0, 10) <= date) {
      amount = Number(visible[cursor].amount_vnd);
      cursor += 1;
    }
    return { day, value: amount };
  });
}

export function buildForecastBand(forecasts, cutoffDay) {
  return forecasts.filter((row) => row.mark_day <= cutoffDay)
    .filter((row) => row.point_vnd != null && Number.isFinite(Number(row.point_vnd)))
    .map((row) => ({ day: row.mark_day, value: Number(row.point_vnd),
      lo: row.lo80_vnd == null || !Number.isFinite(Number(row.lo80_vnd)) ? null : Number(row.lo80_vnd),
      hi: row.hi80_vnd == null || !Number.isFinite(Number(row.hi80_vnd)) ? null : Number(row.hi80_vnd) }))
    .sort((a, b) => a.day - b.day);
}

function legendItem(className, label) {
  return h("span", { className: "chart-legend__item" },
    h("i", { className, "aria-hidden": "true" }), label);
}

export function cumulativeChart({ transactions, limits, forecasts, alerts, period, cutoffDay }) {
  const monthDays = daysInMonth(period.year, period.month);
  const cumulative = buildCumulativePoints(transactions, period.year, period.month, cutoffDay);
  const steps = buildLimitSteps(limits, period.year, period.month, cutoffDay);
  const band = buildForecastBand(forecasts, cutoffDay);
  const ceiling = Math.max(1, ...cumulative.map((point) => point.value),
    ...steps.map((point) => point.value || 0), ...band.map((point) => point.hi ?? point.value));
  const ticks = niceTicks(ceiling);
  const x = linearScale(1, monthDays, 64, 868);
  const y = linearScale(0, ticks.at(-1) || 1, 270, 30);
  const chart = svg("svg", { viewBox: "0 0 920 320", role: "img", "aria-label": t("cumulativeAria"),
    class: "cumulative-chart" });
  if (cutoffDay < monthDays) chart.append(svg("rect", { x: x(Math.max(1, cutoffDay + 0.5)), y: 24,
    width: Math.max(0, x(monthDays) - x(Math.max(1, cutoffDay + 0.5))), height: 252,
    class: "chart-future" }));
  for (const tick of ticks) {
    chart.append(svg("line", { x1: 64, x2: 868, y1: y(tick), y2: y(tick), class: "chart-grid" }));
    chart.append(svg("text", { x: 54, y: y(tick) + 4, "text-anchor": "end", class: "chart-label" }, vnd(tick)));
  }
  for (const day of [1, 5, 10, 15, 20, 25, monthDays]) {
    if (day > monthDays) continue;
    chart.append(svg("text", { x: x(day), y: 302, "text-anchor": "middle", class: "chart-label" }, String(day)));
  }
  const validSteps = steps.filter((point) => point.value != null);
  if (validSteps.length) chart.append(svg("path", { d: stepPath(validSteps, x, y), class: "chart-limit" }));
  if (band.length > 1) chart.append(svg("path", { d: bandPath(band, x, y), class: "chart-band" }));
  for (const point of band) {
    if (Number.isFinite(point.lo) && Number.isFinite(point.hi) && point.lo <= point.hi) {
      chart.append(svg("line", { x1: x(point.day), x2: x(point.day), y1: y(point.lo),
        y2: y(point.hi), class: "chart-range" }));
    }
    chart.append(svg("circle", { cx: x(point.day), cy: y(point.value), r: 5, class: "chart-forecast" }));
  }
  if (cumulative.length) chart.append(svg("path", { d: polylinePath(cumulative, x, y), class: "chart-spent" }));
  for (const alert of alerts.filter((item) => Number(String(item.issued_on).slice(8, 10)) <= cutoffDay)) {
    const day = Number(String(alert.issued_on).slice(8, 10));
    chart.append(svg("path", { d: `M${x(day)} 17 l-7 -12 h14 Z`, class: "chart-alert" }));
  }
  const forecastsByDay = new Map(band.map((point) => [point.day, point.value]));
  const table = dataTable([t("chartDay"), t("chartSpent"), t("chartLimit"), t("chartForecast")],
    Array.from({ length: monthDays }, (_, index) => {
      const day = index + 1;
      return [String(day), day <= cutoffDay ? vnd(cumulative[day - 1]?.value ?? 0) : t("emptyValue"),
        steps[day - 1]?.value == null ? t("emptyValue") : vnd(steps[day - 1].value),
        forecastsByDay.has(day) ? vnd(forecastsByDay.get(day)) : t("emptyValue")];
    }), t("cumulativeTitle"));
  table.hidden = true;
  const visual = h("div", { className: "chart-canvas" }, chart);
  const toggle = h("button", { type: "button", className: "button button--quiet" }, t("chartTable"));
  toggle.addEventListener("click", () => {
    table.hidden = !table.hidden;
    visual.hidden = !visual.hidden;
    toggle.textContent = table.hidden ? t("chartTable") : t("chartVisual");
  });
  return h("div", { className: "chart-wrap" },
    h("div", { className: "chart-legend" },
      legendItem("legend-spent", t("spentLegend")), legendItem("legend-limit", t("limitLegend")),
      legendItem("legend-band", t("forecastLegend")), legendItem("legend-future", t("futureLegend")),
      legendItem("legend-alert", t("alertLegend"))),
    visual, table, h("p", { className: "chart-scroll-hint" }, t("chartScrollHint")),
    h("div", { className: "chart-actions" }, toggle));
}
