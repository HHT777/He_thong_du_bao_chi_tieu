import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";

export function showToast(message, tone = "info") {
  const root = document.getElementById("toast-root");
  if (!root) return;
  const item = h("div", { className: `toast toast--${tone}`, role: "status" },
    h("span", {}, message),
    h("button", { type: "button", className: "toast__close", "aria-label": t("close"), onClick: () => item.remove() }, t("closeSymbol")));
  root.append(item);
  setTimeout(() => item.remove(), 6000);
}
