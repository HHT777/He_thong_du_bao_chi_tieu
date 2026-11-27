import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";
import { api } from "../api.js";
import { store } from "../store.js";
import { appShell, themeButton } from "./app-shell.js";
import { skeleton } from "./skeleton.js";
import { emptyState } from "./empty-state.js";
import { field } from "./field.js";
import { openModal } from "./modal.js";
import { showToast } from "./toast.js";

function createPeriodButton(reload) {
  return h("button", { type: "button", className: "button", onClick: () => {
    const year = field({ id: "new-period-year", label: t("year"), type: "number", required: true });
    const month = field({ id: "new-period-month", label: t("month"), type: "number", required: true });
    year.input.value = new Date().getFullYear();
    year.input.min = 1900;
    year.input.max = 9999;
    month.input.value = new Date().getMonth() + 1;
    month.input.min = 1;
    month.input.max = 12;
    const error = formError();
    const save = h("button", { type: "submit", className: "button" }, t("createPeriod"));
    const form = h("form", {}, year.element, month.element, error, save);
    const dialog = openModal(t("createPeriod"), form);
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      save.disabled = true;
      try {
        const result = await api.post("/api/periods", {
          year: Number(year.input.value), month: Number(month.input.value),
        }, { silent: true });
        store.setState({ selectedPeriodId: result.id });
        dialog.close();
        showToast(t("periodSaved"));
        reload();
      } catch (failure) { error.textContent = failure.message; save.disabled = false; }
    });
  } }, t("createPeriod"));
}

export function periodView(path, titleKey, render) {
  const content = h("div", { className: "view-content" }, skeleton(3));
  async function reload() {
    content.replaceChildren(skeleton(3));
    try {
      const periods = await api.get("/api/periods");
      if (!content.isConnected) return;
      if (!periods.length) {
        content.replaceChildren(emptyState(t("noPeriods"), t("noPeriodsHint"),
          createPeriodButton(reload)));
        return;
      }
      const selected = store.getState().selectedPeriodId;
      const period = periods.find((item) => item.id === selected)
        || [...periods].reverse().find((item) => item.status === "open") || periods.at(-1);
      store.setState({ selectedPeriodId: period.id });
      const picker = h("select", { id: "period-select", "aria-label": t("currentPeriod") },
        periods.map((item) => h("option", { value: item.id, selected: item.id === period.id },
          t("monthYear", { month: item.month, year: item.year }))));
      picker.addEventListener("change", () => {
        store.setState({ selectedPeriodId: Number(picker.value) });
        reload();
      });
      const body = await render({ period, periods, reload });
      if (!content.isConnected) return;
      content.replaceChildren(
        h("header", { className: "page-header" },
          h("div", {}, h("h1", {}, t(titleKey))),
          h("div", { className: "page-header__actions" },
            h("div", { className: "field" }, h("label", { for: "period-select" }, t("period")), picker),
            createPeriodButton(reload),
            themeButton())), body);
    } catch (error) {
      if (content.isConnected) content.replaceChildren(emptyState(t("requestFailed"), error.message,
        h("button", { type: "button", className: "button", onClick: reload }, t("retry"))));
    }
  }
  queueMicrotask(reload);
  return appShell(content, path);
}

export function section(title, body) {
  return h("section", { className: "panel" }, h("h2", {}, title), body);
}

export function formError() {
  return h("p", { className: "form-error", role: "alert" });
}
