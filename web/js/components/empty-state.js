import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";

export function emptyState(title, description, action) {
  return h("div", { className: "empty-state" },
    h("span", { className: "empty-state__icon", "aria-hidden": "true" }, t("emptySymbol")),
    h("h3", {}, title), h("p", {}, description), action || null);
}
