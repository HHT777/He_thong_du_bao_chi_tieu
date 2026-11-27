import { h } from "../util/dom.js";

export function tabs(items, selected, onSelect) {
  return h("div", { className: "tabs", role: "tablist" }, items.map((item) =>
    h("button", { type: "button", role: "tab", className: item.id === selected ? "tab is-active" : "tab",
      "aria-selected": item.id === selected, onClick: () => onSelect(item.id) }, item.label)));
}
