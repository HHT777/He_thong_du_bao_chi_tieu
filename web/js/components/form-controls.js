import { h } from "../util/dom.js";
import { field } from "./field.js";

export function selectField(id, label, options) {
  const input = h("select", { id, name: id }, options.map(([value, text]) =>
    h("option", { value }, text)));
  return { input, element: h("div", { className: "field" }, h("label", { for: id }, label), input) };
}

export function moneyField(id, label, required = true) {
  const result = field({ id, label, type: "number", required });
  result.input.setAttribute("min", "1");
  result.input.setAttribute("step", "1");
  result.input.setAttribute("inputmode", "numeric");
  return result;
}

export function positiveMoney(input) {
  const value = Number(input.value);
  return Number.isSafeInteger(value) && value > 0 ? value : null;
}
