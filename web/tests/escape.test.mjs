import test from "node:test";
import assert from "node:assert/strict";
import { esc } from "../js/util/dom.js";

test("dynamic text is escaped before any HTML serialization", () => {
  assert.equal(esc(`<img src=x onerror='alert(1)'>&"`), "&lt;img src=x onerror=&#39;alert(1)&#39;&gt;&amp;&quot;");
  assert.equal(esc(null), "");
});
