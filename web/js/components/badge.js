import { h } from "../util/dom.js";

export function badge(text, tone = "neutral") {
  return h("span", { className: `badge badge--${tone}` }, text);
}
