import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";
import { dateVN, vnd } from "../util/format.js";
import { api } from "../api.js";
import { showToast } from "../components/toast.js";
import { openModal } from "../components/modal.js";
import { dataTable } from "../components/table.js";
import { field } from "../components/field.js";
import { moneyField, positiveMoney, selectField } from "../components/form-controls.js";
import { formError, periodView, section } from "../components/period-view.js";

function categoryOptions(categories) {
  return [["", t("noCategory")], ...categories.filter((row) => !row.archived)
    .map((row) => [String(row.id), row.name])];
}

function duplicateDialog(submit, reload) {
  const button = h("button", { type: "button", className: "button" }, t("confirmDuplicate"));
  const cancel = h("button", { type: "button", className: "button button--quiet" }, t("cancel"));
  const dialog = openModal(t("duplicateTitle"), h("div", {},
    h("p", {}, t("duplicatePrompt")), h("div", { className: "form-actions" }, button, cancel)));
  cancel.addEventListener("click", () => dialog.close());
  button.addEventListener("click", async () => {
    button.disabled = true;
    try {
      await submit(true);
      dialog.close();
      showToast(t("txnSaved"));
      reload();
    } catch { button.disabled = false; }
  });
}

function transactionEditor(row, categories, reload, deleteMode = false, closed = false) {
  const amount = moneyField("edit-amount", t("amount"));
  amount.input.value = row.amount_vnd;
  const date = field({ id: "edit-date", label: t("txnDate"), type: "date", required: true });
  date.input.value = row.txn_date;
  const category = selectField("edit-category", t("category"), categoryOptions(categories)
    .filter(([value]) => value !== "" || row.category_id == null));
  category.input.value = row.category_id ?? "";
  const reason = field({ id: "edit-reason", label: t("reason"), required: closed });
  const error = formError();
  const save = h("button", { type: "submit", className: "button" },
    t(deleteMode ? "delete" : "save"));
  const form = h("form", {}, deleteMode ? null : h("div", { className: "form-grid" },
    amount.element, date.element, category.element), reason.element, error,
    h("div", { className: "form-actions" }, save));
  const dialog = openModal(t(deleteMode ? "deleteTransaction" : "editTransaction"), form);
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    error.textContent = "";
    const value = positiveMoney(amount.input);
    if (!deleteMode && !value) { error.textContent = t("amountRequired"); return; }
    if (closed && !reason.input.value.trim()) { error.textContent = t("reasonRequired"); return; }
    save.disabled = true;
    try {
      const path = `/api/transactions/${row.id}`;
      if (deleteMode) await api.delete(path, { reason: reason.input.value.trim() }, { silent: true });
      else await api.patch(path, { txn_date: date.input.value, amount_vnd: value,
        category_id: category.input.value ? Number(category.input.value) : null,
        reason: reason.input.value.trim() || null }, { silent: true });
      dialog.close();
      showToast(t(deleteMode ? "txnDeleted" : "txnRevised"));
      reload();
    } catch (failure) { error.textContent = failure.message; save.disabled = false; }
  });
}

function transactionForm(period, categories, reload) {
  const date = field({ id: "txn-date", label: t("txnDate"), type: "date", required: true });
  date.input.value = period.simulated_today || new Date().toISOString().slice(0, 10);
  const amount = moneyField("txn-amount", t("amount"));
  const category = selectField("txn-category", t("category"), categoryOptions(categories));
  const kind = selectField("txn-kind", t("kind"), [["expense", t("expense")], ["income", t("income")]]);
  const method = field({ id: "txn-method", label: t("method"), required: true });
  method.input.value = t("defaultMethod");
  const error = formError();
  const save = h("button", { type: "submit", className: "button" }, t("addTransaction"));
  const form = h("form", {}, h("div", { className: "form-grid" }, date.element,
    amount.element, category.element, kind.element, method.element), error,
    h("div", { className: "form-actions" }, save));
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    error.textContent = "";
    const value = positiveMoney(amount.input);
    if (!value) { error.textContent = t("amountRequired"); return; }
    const payload = { txn_date: date.input.value, amount_vnd: value,
      category_id: category.input.value ? Number(category.input.value) : null,
      kind: kind.input.value, method: method.input.value.trim() };
    const submit = (force) => api.post(`/api/periods/${period.id}/transactions`,
      { ...payload, force }, { silent: true });
    save.disabled = true;
    try {
      await submit(false);
      showToast(t("txnSaved"));
      reload();
    } catch (failure) {
      if (failure.code === "needs_confirmation") duplicateDialog(submit, reload);
      else error.textContent = failure.message;
    } finally { save.disabled = false; }
  });
  return section(t("addTransaction"), form);
}

function transactionList(rows, categories, period, reload) {
  const names = new Map(categories.map((row) => [row.id, row.name]));
  const search = field({ id: "txn-search", label: t("search") });
  const kind = selectField("txn-filter", t("filterKind"),
    [["all", t("allKinds")], ["expense", t("expense")], ["income", t("income")]]);
  const host = h("div");
  let page = 1;
  function draw() {
    const query = search.input.value.toLocaleLowerCase("vi-VN").trim();
    const filtered = rows.filter((row) => (kind.input.value === "all" || row.kind === kind.input.value)
      && (`${row.method} ${names.get(row.category_id) || ""}`.toLocaleLowerCase("vi-VN").includes(query)));
    const pages = Math.max(1, Math.ceil(filtered.length / 10));
    page = Math.min(page, pages);
    const shown = filtered.slice((page - 1) * 10, page * 10);
    const table = dataTable([t("txnDate"), t("amount"), t("category"), t("method"),
      t("transactionVersion"), t("transactionActions")], shown.map((row) => [
      dateVN(row.txn_date), vnd(row.amount_vnd), names.get(row.category_id) || t("uncategorized"),
      row.method, String(row.version),
      h("div", { className: "row-actions" },
        h("button", { type: "button", className: "button button--quiet",
          onClick: () => transactionEditor(row, categories, reload, false, period.status === "closed") }, t("edit")),
        h("button", { type: "button", className: "button button--quiet",
          onClick: () => transactionEditor(row, categories, reload, true, period.status === "closed") }, t("delete"))),
    ]));
    const previous = h("button", { type: "button", className: "button button--quiet", disabled: page === 1,
      onClick: () => { page -= 1; draw(); } }, t("previousPage"));
    const next = h("button", { type: "button", className: "button button--quiet", disabled: page === pages,
      onClick: () => { page += 1; draw(); } }, t("nextPage"));
    host.replaceChildren(table, h("div", { className: "pagination" }, previous,
      h("span", {}, t("pageOf", { page, pages })), next));
  }
  search.input.addEventListener("input", () => { page = 1; draw(); });
  kind.input.addEventListener("change", () => { page = 1; draw(); });
  draw();
  return section(t("transactionList"), h("div", {},
    h("div", { className: "filter-row" }, search.element, kind.element), host));
}

export function transactionsView() {
  return periodView("/transactions", "transactions", async ({ period, reload }) => {
    const [rows, categories] = await Promise.all([
      api.get(`/api/periods/${period.id}/transactions`), api.get("/api/categories"),
    ]);
    return h("div", { className: "view-stack" },
      period.status === "open" ? transactionForm(period, categories, reload) : null,
      transactionList(rows, categories, period, reload));
  });
}
