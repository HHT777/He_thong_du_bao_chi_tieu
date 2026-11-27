import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";

export function dataTable(headers, rows, caption = "") {
  const table = h("table", { className: "data-table" },
    caption ? h("caption", {}, caption) : null,
    h("thead", {}, h("tr", {}, headers.map((header) => h("th", { scope: "col" }, header)))),
    h("tbody", {}, rows.length
      ? rows.map((row) => h("tr", {}, row.map((cell) => h("td", {}, cell))))
      : h("tr", {}, h("td", { colspan: headers.length }, t("tableEmpty")))));
  return h("div", { className: "table-wrap" },
    h("div", { className: "table-scroll", tabindex: "0" }, table),
    h("p", { className: "table-scroll-hint" }, t("tableScrollHint")));
}
