import { h } from "../util/dom.js";

export function field({ id, label, type = "text", required = false, autocomplete, hint }) {
  const input = h("input", { id, name: id, type, required, autocomplete, className: "field__input" });
  return { input, element: h("div", { className: "field" },
    h("label", { for: id }, label), input,
    hint ? h("small", { className: "field__hint" }, hint) : null) };
}
