import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";

export function skeleton(lines = 3) {
  return h("div", { className: "skeleton", role: "status", "aria-label": t("loading") },
    Array.from({ length: lines }, () => h("div", { className: "skeleton__line" })));
}
