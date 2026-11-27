import test from "node:test";
import assert from "node:assert/strict";
import { positiveMoney } from "../js/components/form-controls.js";

test("positiveMoney accepts only safe positive integer VND", () => {
  assert.equal(positiveMoney({ value: "9000000" }), 9_000_000);
  assert.equal(positiveMoney({ value: "0" }), null);
  assert.equal(positiveMoney({ value: "-1" }), null);
  assert.equal(positiveMoney({ value: "1.5" }), null);
  assert.equal(positiveMoney({ value: "9007199254740992" }), null);
});
