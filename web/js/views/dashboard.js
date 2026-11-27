import { h } from "../util/dom.js";
import { t, localizeConfidence, localizeLimitation } from "../i18n/vi.js";
import { vnd, percent, dateVN } from "../util/format.js";
import { dayInPeriod } from "../util/date.js";
import { api } from "../api.js";
import { store } from "../store.js";
import { appShell, themeButton } from "../components/app-shell.js";
import { kpiCard } from "../components/kpi-card.js";
import { badge } from "../components/badge.js";
import { skeleton } from "../components/skeleton.js";
import { emptyState } from "../components/empty-state.js";
import { dataTable } from "../components/table.js";
import { openModal } from "../components/modal.js";
import { cumulativeChart, visibleExpenses } from "../charts/cumulative.js";
import { demoControls } from "./demo-controls.js";

const featureLabels = {
  mark_day: "featureMarkDay",
  linear_normalized: "featureLinearNormalized",
  previous_normalized: "featurePreviousNormalized",
  previous_three_normalized: "featurePreviousThreeNormalized",
  last_five_normalized: "featureLastFiveNormalized",
  cumulative_normalized: "featureCumulativeNormalized",
  month_of_year: "featureMonthOfYear",
  intercept: "featureIntercept",
};

function periodSelect(periods, selected) {
  const select = h("select", { id: "period-select", "aria-label": t("currentPeriod") },
    periods.map((period) => h("option", { value: period.id, selected: period.id === selected.id },
      t("monthYear", { month: period.month, year: period.year }))));
  select.addEventListener("change", () => {
    store.setState({ selectedPeriodId: Number(select.value) });
    const container = document.getElementById("dashboard-content");
    if (container) loadDashboard(container);
  });
  return h("div", { className: "field" }, h("label", { for: "period-select" }, t("period")), select);
}

function panel(title, subtitle, body, className = "") {
  return h("section", { className: `panel ${className}`.trim() },
    h("div", { className: "panel__header" }, h("div", {}, h("h2", {}, title),
      subtitle ? h("p", {}, subtitle) : null)), body);
}

function categoryBreakdown(transactions, categories, period, cutoff) {
  const amounts = new Map();
  const names = new Map(categories.map((category) => [category.id, category.name]));
  for (const item of visibleExpenses(transactions, period.year, period.month, cutoff)) {
    const key = item.category_id ?? 0;
    amounts.set(key, (amounts.get(key) || 0) + Number(item.amount_vnd));
  }
  if (!amounts.size) return emptyState(t("noTransactions"), t("noTransactionsHint"));
  const ordered = [...amounts.entries()].sort((a, b) => b[1] - a[1]);
  const largest = ordered[0][1] || 1;
  return h("div", {}, ordered.map(([id, amount]) =>
    h("div", { className: "category-row" },
      h("span", {}, names.get(id) || t("uncategorized")),
      h("div", { className: "category-row__track" },
        h("div", { className: "category-row__bar", style: `width:${Math.max(2, (amount / largest) * 100)}%` })),
      h("strong", {}, vnd(amount)))));
}

function fact(label, value) {
  return [h("dt", {}, label), h("dd", {}, value)];
}

function alertCard(alert, forecast) {
  if (!alert) return panel(t("alertCardTitle"), "", emptyState(t("noAlerts"), t("noAlertsHint")));
  const details = alert.details || {};
  const contributions = Object.entries(details.contributions || {});
  const top = details.top_category;
  const confidence = localizeConfidence(forecast?.confidence);
  const explanation = h("div", {},
    h("p", {}, t("alertExplain")),
    dataTable([t("alertContributions"), t("alertDifference")],
      contributions.map(([name, amount]) => [t(featureLabels[name] || name), vnd(amount)])));
  const button = h("button", { type: "button", className: "button button--quiet",
    onClick: () => openModal(t("alertContributions"), explanation) }, t("viewAlert"));
  return panel(t("alertCardTitle"), t("alertExplain"),
    h("div", { className: "alert-card" },
      badge(t(alert.status === "deferred" ? "alertDeferred" : "alertOpen"), "warn"),
      h("dl", { className: "alert-card__facts" },
        fact(t("alertForecast"), vnd(alert.forecast_vnd)),
        fact(t("alertLimit"), vnd(alert.limit_vnd)),
        fact(t("alertDifference"), vnd(details.difference_vnd)),
        fact(t("alertTopCategory"), top ? t("topCategoryValue", { name: top[0], amount: vnd(top[1]) }) : t("uncategorized")),
        fact(t("alertMethod"), alert.details?.method || t("emptyValue")),
        fact(t("alertAsOf"), dateVN(details.data_as_of)),
        fact(t("alertConfidence"), confidence)),
      h("p", { className: "alert-card__note" }, t("exceedProbabilityHint")), button));
}

function forecastCard(forecast) {
  if (!forecast) return panel(t("forecastEnd"), "", emptyState(t("noForecast"), t("noForecastHint")));
  return panel(t("forecastEnd"), t("asOf", { day: dateVN(forecast.data_as_of) }),
    h("div", {},
      h("strong", { className: "kpi-card__value" }, vnd(forecast.point_vnd)),
      h("p", { className: "disclosure" }, t("exceedProbabilityHint")),
      h("h3", {}, t("modelLimitation")),
      h("ul", {}, forecast.limitations?.length
        ? forecast.limitations.map((text) => h("li", {}, localizeLimitation(text)))
        : h("li", {}, t("modelDisclosure")))));
}

function renderData(container, data) {
  const { periods, period, overview, transactions, limits, forecasts, alerts, categories } = data;
  const cutoff = dayInPeriod(overview.simulated_today || overview.data_as_of, period.year, period.month);
  const latest = [...forecasts].filter((item) => item.mark_day <= cutoff)
    .sort((a, b) => b.mark_day - a.mark_day)[0];
  const openAlert = alerts.find((item) => item.status === "open" || item.status === "deferred");
  const activeForecast = forecasts.find((item) => item.id === openAlert?.forecast_id);
  const used = overview.limit_vnd ? overview.spent_vnd / overview.limit_vnd : null;
  const status = badge(t(period.status === "open" ? "periodStatusOpen" : "periodStatusClosed"),
    period.status === "open" ? "ok" : "neutral");
  const header = h("header", { className: "page-header" },
    h("div", {}, h("h1", {}, t("dashboard")), h("p", {}, t("dashboardIntro")),
      store.getState().demo
        ? h("div", { className: "demo-label" }, badge(t("demoData"), "warn"),
          h("p", {}, t("demoDisclosure"))) : null),
    h("div", { className: "page-header__actions" }, status, periodSelect(periods, period), themeButton()));
  const kpis = h("div", { className: "kpi-grid" },
    kpiCard({ label: t("spent"), value: vnd(overview.spent_vnd), hint: t("spentHint") }),
    kpiCard({ label: t("usedPercent"), value: percent(used), hint: t("usedPercentHint"), tone: used >= 1 ? "danger" : "neutral" }),
    kpiCard({ label: t("forecastEnd"), value: latest ? vnd(latest.point_vnd) : t("emptyValue"), hint: t("forecastEndHint") }),
    kpiCard({ label: t("exceedProbability"), value: latest ? percent(latest.p_exceed) : t("emptyValue"),
      hint: t("exceedProbabilityHint"), tone: latest?.p_exceed >= .5 ? "warn" : "neutral" }));
  const chart = panel(t("cumulativeTitle"), t("cumulativeSubtitle"),
    cumulativeChart({ transactions, limits, forecasts, alerts, period, cutoffDay: cutoff }),
    "dashboard-grid__wide");
  const categoriesPanel = panel(t("categoryTitle"), "",
    categoryBreakdown(transactions, categories, period, cutoff));
  const timeline = panel(t("forecastTimeline"), "",
    h("div", { className: "timeline" }, [10, 15, 20, 25].map((day) =>
      h("span", { className: `timeline__item ${day <= cutoff ? "is-done" : ""}` }, t("dayMark", { day })) )));
  container.replaceChildren(header, demoControls(period, () => loadDashboard(container)), kpis,
    h("div", { className: "dashboard-grid" }, chart, categoriesPanel,
      alertCard(openAlert, activeForecast), forecastCard(latest), timeline));
}

async function loadDashboard(container) {
  container.replaceChildren(skeleton(3));
  try {
    const periods = await api.get("/api/periods");
    if (!container.isConnected) return;
    if (!periods.length) {
      container.replaceChildren(emptyState(t("noPeriods"), t("noPeriodsHint"),
        h("a", { href: "#/limits", className: "button" }, t("createPeriod"))));
      return;
    }
    const selectedId = store.getState().selectedPeriodId;
    const period = periods.find((item) => item.id === selectedId)
      || [...periods].reverse().find((item) => item.status === "open") || periods.at(-1);
    store.setState({ selectedPeriodId: period.id });
    const prefix = `/api/periods/${period.id}`;
    const [overview, transactions, limits, forecasts, alerts, categories] = await Promise.all([
      api.get(`${prefix}/overview`), api.get(`${prefix}/transactions`), api.get(`${prefix}/limits`),
      api.get(`${prefix}/forecasts`), api.get(`/api/alerts?period_id=${period.id}`), api.get("/api/categories"),
    ]);
    if (container.isConnected) renderData(container,
      { periods, period, overview, transactions, limits, forecasts, alerts, categories });
  } catch (error) {
    if (container.isConnected) container.replaceChildren(emptyState(t("requestFailed"), error.message || t("networkError"),
      h("button", { type: "button", className: "button", onClick: () => loadDashboard(container) }, t("retry"))));
  }
}

export function dashboardView() {
  const content = h("div", { id: "dashboard-content" }, skeleton(3));
  queueMicrotask(() => loadDashboard(content));
  return appShell(content, "/dashboard");
}
