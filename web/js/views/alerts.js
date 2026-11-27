import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";
import { dateVN, vnd } from "../util/format.js";
import { api } from "../api.js";
import { showToast } from "../components/toast.js";
import { openModal } from "../components/modal.js";
import { emptyState } from "../components/empty-state.js";
import { dataTable } from "../components/table.js";
import { field } from "../components/field.js";
import { moneyField, positiveMoney, selectField } from "../components/form-controls.js";
import { formError, periodView, section } from "../components/period-view.js";

function decisionDialog(alert, reload) {
  const choice = selectField("decision-choice", t("alertDecision"),
    [["confirm", t("confirm")], ["reject", t("reject")], ["defer", t("defer")]]);
  const action = selectField("decision-action", t("action"),
    [["keep", t("keep")], ["postpone_spending", t("postpone")],
      ["adjust_limit", t("adjustLimit")]]);
  const reason = field({ id: "decision-reason", label: t("reason") });
  const reasonError = formError();
  reasonError.id = "decision-reason-error";
  const newLimit = moneyField("decision-new-limit", t("newLimit"), false);
  const limitError = formError();
  const save = h("button", { type: "submit", className: "button" }, t("submitDecision"));
  const form = h("form", {}, choice.element, action.element, reason.element, reasonError,
    newLimit.element, limitError, h("div", { className: "form-actions" }, save));
  const dialog = openModal(t("alertDecision"), form);
  const update = () => {
    reason.input.setAttribute("aria-required", choice.input.value === "reject" ? "true" : "false");
    newLimit.element.hidden = action.input.value !== "adjust_limit";
    newLimit.input.setAttribute("aria-required", action.input.value === "adjust_limit" ? "true" : "false");
  };
  choice.input.addEventListener("change", update);
  action.input.addEventListener("change", update);
  update();
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    reasonError.textContent = "";
    limitError.textContent = "";
    if (choice.input.value === "reject" && !reason.input.value.trim()) {
      reasonError.textContent = t("reasonRequired");
      reason.input.focus();
      return;
    }
    const value = positiveMoney(newLimit.input);
    if (action.input.value === "adjust_limit" && !value) {
      limitError.textContent = t("amountRequired");
      newLimit.input.focus();
      return;
    }
    save.disabled = true;
    try {
      await api.post(`/api/alerts/${alert.id}/decision`, {
        choice: choice.input.value, action: action.input.value,
        reason: reason.input.value.trim() || null,
        new_limit_vnd: action.input.value === "adjust_limit" ? value : null,
      }, { silent: true });
      dialog.close();
      showToast(t("decisionSaved"));
      reload();
    } catch (failure) { reasonError.textContent = failure.message; save.disabled = false; }
  });
}

export function alertsView() {
  return periodView("/alerts", "alerts", async ({ period, reload }) => {
    const alerts = await api.get(`/api/alerts?period_id=${period.id}`);
    if (!alerts.length) return section(t("alertList"), emptyState(t("noAlerts"), t("noAlertsHint")));
    return section(t("alertList"), dataTable([
      t("alertIssued"), t("alertForecast"), t("alertLimit"), t("alertStatus"),
      t("transactionActions"),
    ], alerts.map((alert) => [dateVN(alert.issued_on), vnd(alert.forecast_vnd),
      vnd(alert.limit_vnd), t(alert.status === "open" ? "alertOpen"
        : alert.status === "deferred" ? "alertDeferred" : "alertResolved"),
      ["open", "deferred"].includes(alert.status)
        ? h("button", { type: "button", className: "button",
          onClick: () => decisionDialog(alert, reload) }, t("alertDecision"))
        : t("emptyValue")])));
  });
}
