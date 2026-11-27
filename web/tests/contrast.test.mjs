import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { contrastRatio, parseColorTokens } from "../js/util/contrast.js";

const css = readFileSync(new URL("../css/tokens.css", import.meta.url), "utf8");
const light = parseColorTokens(css.split(':root[data-theme="dark"]')[0]);
const dark = parseColorTokens(css.split(':root[data-theme="dark"]')[1].split("@media")[0]);
const textPairs = [
  ["--text", "--background"], ["--text", "--surface"],
  ["--text", "--surface-raised"], ["--text-muted", "--surface"],
  ["--text-muted", "--surface-raised"], ["--accent-strong", "--accent-soft"],
  ["--accent-strong", "--surface"], ["--warn", "--surface"],
  ["--danger", "--surface"], ["--ok", "--surface"],
  ["--button-text", "--accent-strong"],
];
const uiPairs = [["--border", "--surface-raised"], ["--accent", "--surface-raised"],
  ["--warn", "--surface-raised"], ["--danger", "--surface-raised"]];

test("WCAG contrast for text and UI tokens in light and dark themes", () => {
  const results = [];
  for (const [theme, tokens] of [["light", light], ["dark", dark]]) {
    for (const [foreground, background] of textPairs) {
      const ratio = contrastRatio(tokens[foreground], tokens[background]);
      results.push({ theme, foreground, background, ratio });
      assert.ok(ratio >= 4.5, `${theme} ${foreground}/${background}: ${ratio.toFixed(2)} < 4.5`);
    }
    for (const [foreground, background] of uiPairs) {
      const ratio = contrastRatio(tokens[foreground], tokens[background]);
      results.push({ theme, foreground, background, ratio });
      assert.ok(ratio >= 3, `${theme} ${foreground}/${background}: ${ratio.toFixed(2)} < 3`);
    }
  }
  const lowest = results.reduce((a, b) => a.ratio < b.ratio ? a : b);
  console.log(`Lowest WCAG pair: ${lowest.theme} ${lowest.foreground}/${lowest.background} ${lowest.ratio.toFixed(2)}:1`);
});
