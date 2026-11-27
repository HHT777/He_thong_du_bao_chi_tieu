import test from "node:test";
import assert from "node:assert/strict";
import { esc } from "../js/util/dom.js";

test("dynamic text is escaped before any HTML serialization", () => {
  assert.equal(esc(`<img src=x onerror='alert(1)'>&"`), "&lt;img src=x onerror=&#39;alert(1)&#39;&gt;&amp;&quot;");
  assert.equal(esc(null), "");
});

test("esc neutralizes double quotes and HTML event payloads", () => {
  assert.equal(esc('<img src="x" onerror="alert(1)">'),
    '&lt;img src=&quot;x&quot; onerror=&quot;alert(1)&quot;&gt;');
  assert.equal(esc('" autofocus onfocus="alert(1)'), '&quot; autofocus onfocus=&quot;alert(1)');
});
