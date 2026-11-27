import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";
import { dateVN, vnd } from "../util/format.js";
import { api } from "../api.js";
import { showToast } from "../components/toast.js";
import { dataTable } from "../components/table.js";
import { field } from "../components/field.js";
import { moneyField, positiveMoney, selectField } from "../components/form-controls.js";
import { formError, periodView, section } from "../components/period-view.js";

export function limitsView() {
  return periodView("/limits", "limits", async ({ period, reload }) => {
    const [limits, categories] = await Promise.all([
      api.get(`/api/periods/${period.id}/limits`), api.get("/api/categories"),
    ]);
    const names = new Map(categories.map((item) => [item.id, item.name]));
    const history = section(t("limitHistory"), dataTable([
      t("limitScope"), t("limitVersion"), t("amount"), t("effectiveAt"), t("limitNote"),
    ], limits.map((item) => [item.category_id == null ? t("totalLimit") : names.get(item.category_id),
      String(item.version), vnd(item.amount_vnd), dateVN(item.effective_at), item.note || t("emptyValue")])));
    if (period.status !== "open") return h("div", { className: "view-stack" }, history);
    const scope = selectField("limit-scope", t("limitScope"),
      [["", t("totalLimit")], ...categories.filter((item) => !item.archived)
        .map((item) => [String(item.id), item.name])]);
    const amount = moneyField("limit-amount", t("amount"));
    const note = field({ id: "limit-note", label: t("limitNote") });
    const error = formError();
    const warnings = h("div", { className: "warning-list", role: "status" });
    const save = h("button", { type: "submit", className: "button" }, t("addLimit"));
    const form = h("form", {}, h("div", { className: "form-grid" },
      scope.element, amount.element, note.element), error, warnings,
      h("div", { className: "form-actions" }, save));
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      error.textContent = "";
      warnings.replaceChildren();
      const value = positiveMoney(amount.input);
      if (!value) { error.textContent = t("amountRequired"); return; }
      save.disabled = true;
      try {
        const result = await api.post(`/api/periods/${period.id}/limits`, {
          amount_vnd: value, category_id: scope.input.value ? Number(scope.input.value) : null,
          note: note.input.value.trim() || null,
        }, { silent: true });
        showToast(t("limitSaved"));
        if (result.warnings?.length) {
          warnings.append(h("strong", {}, t("limitWarningTitle")),
            ...result.warnings.map((message) => h("p", {}, message)));
          const updated = await api.get(`/api/periods/${period.id}/limits`);
          history.querySelector(".table-scroll").replaceWith(dataTable([
            t("limitScope"), t("limitVersion"), t("amount"), t("effectiveAt"), t("limitNote"),
          ], updated.map((item) => [item.category_id == null ? t("totalLimit") : names.get(item.category_id),
            String(item.version), vnd(item.amount_vnd), dateVN(item.effective_at), item.note || t("emptyValue")])));
        } else reload();
      } catch (failure) { error.textContent = failure.message; }
      finally { save.disabled = false; }
    });
    return h("div", { className: "view-stack" }, section(t("addLimit"), form), history);
  });
}
