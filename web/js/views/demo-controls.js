import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";
import { api } from "../api.js";
import { store } from "../store.js";
import { openModal } from "../components/modal.js";
import { showToast } from "../components/toast.js";
import { daysInMonth } from "../util/date.js";

export function demoControls(period, reload) {
  if (!store.getState().demo || !period?.simulated_today) return null;
  const error = h("p", { className: "form-error", role: "alert" });
  const action = (label, callback) => {
    const button = h("button", { type: "button", className: "button button--quiet" }, t(label));
    button.addEventListener("click", async () => {
      button.disabled = true;
      error.textContent = "";
      try { await callback(); } catch (failure) { error.textContent = failure.message;
        button.disabled = false; }
    });
    return button;
  };
  const advance = async (body) => {
    await api.post("/api/demo/advance", { period_id: period.id, ...body }, { silent: true });
    showToast(t("demoAdvanceDone"));
    reload();
  };
  const reset = () => {
    const confirm = h("button", { type: "button", className: "button" }, t("demoReset"));
    const cancel = h("button", { type: "button", className: "button button--quiet" }, t("cancel"));
    const dialog = openModal(t("demoResetTitle"), h("div", {}, h("p", {}, t("demoResetPrompt")),
      h("div", { className: "form-actions" }, confirm, cancel)));
    cancel.addEventListener("click", () => dialog.close());
    confirm.addEventListener("click", async () => {
      confirm.disabled = true;
      try {
        const result = await api.post("/api/demo/reset", {}, { silent: true });
        store.setState({ token: result.access_token });
        const user = await api.get("/api/me", { silent: true });
        store.setState({ user, selectedPeriodId: result.period_id,
          demo: true, demoFingerprint: result.seed_fingerprint });
        dialog.close();
        showToast(t("demoResetDone"));
        reload();
      } catch (failure) { error.textContent = failure.message; confirm.disabled = false; }
    });
  };
  const nextDay = action("demoNextDay", () => advance({ days: 1 }));
  const nextMark = action("demoNextMark", () => advance({ to_mark: true }));
  const closePeriod = action("demoClose", async () => {
    await api.post(`/api/periods/${period.id}/close`, {}, { silent: true });
    reload();
  });
  nextDay.disabled = nextMark.disabled = period.status !== "open";
  closePeriod.disabled = period.status !== "open"
    || Number(period.simulated_today.slice(8, 10)) < daysInMonth(period.year, period.month);
  const resetButton = h("button", { type: "button", className: "button button--quiet",
    onClick: reset }, t("demoReset"));
  return h("section", { className: "panel demo-controls" },
    h("h2", {}, t("demoData")), h("p", {}, t("demoDisclosure")),
    h("div", { className: "form-actions" }, nextDay, nextMark, closePeriod, resetButton), error);
}
