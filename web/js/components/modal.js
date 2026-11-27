import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";

export function openModal(title, content) {
  const previousFocus = document.activeElement;
  const dialog = h("dialog", { className: "modal" });
  const close = () => dialog.close();
  dialog.append(h("div", { className: "modal__header" },
    h("h2", {}, title),
    h("button", { type: "button", className: "icon-button", "aria-label": t("modalClose"), onClick: close }, t("closeSymbol"))),
  h("div", { className: "modal__body" }, content));
  document.body.append(dialog);
  dialog.addEventListener("keydown", (event) => {
    if (event.key !== "Tab") return;
    const focusable = [...dialog.querySelectorAll("button, input, select, textarea, a[href]")]
      .filter((item) => !item.disabled && item.getClientRects().length > 0);
    if (!focusable.length) return;
    const index = focusable.indexOf(document.activeElement);
    const next = event.shiftKey ? (index <= 0 ? focusable.length - 1 : index - 1)
      : (index < 0 || index === focusable.length - 1 ? 0 : index + 1);
    event.preventDefault();
    focusable[next].focus();
  });
  dialog.addEventListener("close", () => { dialog.remove(); previousFocus?.focus(); }, { once: true });
  dialog.showModal();
  return dialog;
}
