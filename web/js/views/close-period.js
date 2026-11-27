import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";
import { vnd } from "../util/format.js";
import { daysInMonth, dayInPeriod } from "../util/date.js";
import { api } from "../api.js";
import { showToast } from "../components/toast.js";
import { dataTable } from "../components/table.js";
import { formError, periodView, section } from "../components/period-view.js";

function fact(label, value) {
  return h("div", { className: "reconciliation-fact" },
    h("dt", {}, label), h("dd", {}, value));
}

function yesNo(value) {
  return value == null ? t("undefined") : t(value ? "yes" : "no");
}

function resultPanel(result) {
  const details = result.details || {};
  return section(t("reconciliation"), h("div", {},
    h("dl", { className: "reconciliation-grid" },
      fact(t("finalSpent"), vnd(result.total_vnd)),
      fact(t("limitAtClose"), vnd(result.limit_close_vnd)),
      fact(t("limitAtAlert"), vnd(result.limit_alert_vnd)),
      fact(t("exceedAtClose"), yesNo(result.exceed_close)),
      fact(t("exceedAtAlert"), yesNo(result.exceed_alert)),
      fact(t("selectedDefinition"), t(details.selected_definition === "limit_at_close"
        ? "definitionClose" : "definitionAlert")),
      fact(t("missedAlert"), yesNo(result.missed)),
      fact(t("leadDays"), String(result.lead_days))),
    h("h3", {}, t("forecastErrors")),
    dataTable([t("mark"), t("alertForecast"), t("errorVnd")],
      (details.forecasts || []).map((row) => [t("dayMark", { day: row.mark_day }),
        vnd(row.point_vnd), vnd(row.error_vnd)]))));
}

export function closePeriodView() {
  return periodView("/close-period", "closePeriod", async ({ period, reload }) => {
    if (period.status === "closed") {
      let result;
      try {
        result = await api.get(`/api/periods/${period.id}/reconciliation`, { silent: true });
      } catch (error) {
        if (error.status === 404) return section(t("reconciliation"),
          h("p", {}, t("noReconciliation")));
        throw error;
      }
      return h("div", { className: "view-stack" },
        h("p", {}, t("closedNotice")), resultPanel(result));
    }
    const today = period.simulated_today || new Date().toISOString().slice(0, 10);
    const ready = dayInPeriod(today, period.year, period.month) >= daysInMonth(period.year, period.month);
    const error = formError();
    const button = h("button", { type: "button", className: "button", disabled: !ready }, t("closeAction"));
    button.addEventListener("click", async () => {
      button.disabled = true;
      try {
        await api.post(`/api/periods/${period.id}/close`, {}, { silent: true });
        showToast(t("closedNotice"));
        reload();
      } catch (failure) { error.textContent = failure.message; button.disabled = false; }
    });
    return section(t("closePeriod"), h("div", {},
      h("p", {}, t("monthYear", { month: period.month, year: period.year })),
      ready ? null : h("p", {}, t("closeNotReady")), button, error));
  });
}
