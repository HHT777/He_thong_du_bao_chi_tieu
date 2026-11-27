import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";
import { api } from "../api.js";
import { showToast } from "../components/toast.js";
import { openModal } from "../components/modal.js";
import { dataTable } from "../components/table.js";
import { field } from "../components/field.js";
import { formError, periodView, section } from "../components/period-view.js";

function categoryAction(item, archive, reload) {
  const name = field({ id: "category-edit-name", label: t("categoryName"), required: true });
  name.input.value = item.name;
  const error = formError();
  const save = h("button", { type: "submit", className: "button" }, t(archive ? "archiveCategory" : "save"));
  const form = h("form", {}, archive ? h("p", {}, item.name) : name.element, error,
    h("div", { className: "form-actions" }, save));
  const dialog = openModal(t(archive ? "archiveCategory" : "renameCategory"), form);
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    save.disabled = true;
    try {
      if (archive) await api.delete(`/api/categories/${item.id}`, undefined, { silent: true });
      else await api.patch(`/api/categories/${item.id}`, { name: name.input.value.trim() }, { silent: true });
      dialog.close();
      showToast(t(archive ? "categoryArchived" : "categoryRenamed"));
      reload();
    } catch (failure) { error.textContent = failure.message; save.disabled = false; }
  });
}

export function categoriesView() {
  return periodView("/categories", "categories", async ({ reload }) => {
    const categories = await api.get("/api/categories");
    const name = field({ id: "category-name", label: t("categoryName"), required: true });
    const error = formError();
    const save = h("button", { type: "submit", className: "button" }, t("addCategory"));
    const form = h("form", {}, name.element, error,
      h("div", { className: "form-actions" }, save));
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      save.disabled = true;
      try {
        await api.post("/api/categories", { name: name.input.value.trim() }, { silent: true });
        showToast(t("categorySaved"));
        reload();
      } catch (failure) { error.textContent = failure.message; save.disabled = false; }
    });
    const rows = categories.map((item) => [item.name, t(item.archived ? "archived" : "active"),
      item.archived ? t("emptyValue") : h("div", { className: "row-actions" },
        h("button", { type: "button", className: "button button--quiet",
          onClick: () => categoryAction(item, false, reload) }, t("edit")),
        h("button", { type: "button", className: "button button--quiet",
          onClick: () => categoryAction(item, true, reload) }, t("archiveCategory")))]);
    return h("div", { className: "view-stack" },
      section(t("addCategory"), form),
      section(t("categoryList"), dataTable([t("categoryName"), t("alertStatus"),
        t("transactionActions")], rows)));
  });
}
