import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";

export function openModal(title, content) {
  const dialog = h("dialog", { className: "modal" });
  const close = () => dialog.close();
  dialog.append(h("div", { className: "modal__header" },
    h("h2", {}, title),
    h("button", { type: "button", className: "icon-button", "aria-label": t("modalClose"), onClick: close }, t("closeSymbol"))),
  h("div", { className: "modal__body" }, content));
  document.body.append(dialog);
  dialog.addEventListener("close", () => dialog.remove(), { once: true });
  dialog.showModal();
  return dialog;
}
