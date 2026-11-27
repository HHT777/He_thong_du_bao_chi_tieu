import test from "node:test";
import assert from "node:assert/strict";
import { vnd, percent, decimal, dateVN } from "../js/util/format.js";
import { daysInMonth, dayInPeriod } from "../js/util/date.js";

test("VND and percentages use vi-VN and integer money", () => {
  assert.match(vnd(1234567), /1\.234\.567\s*₫/u);
  assert.match(percent(0.125), /12,5\s*%/u);
  assert.equal(decimal(0.195375), "0,195");
  assert.equal(vnd(null), "—");
  assert.equal(percent(null), "—");
});

test("calendar formatting handles leap months and period cutoff", () => {
  assert.equal(daysInMonth(2028, 2), 29);
  assert.equal(daysInMonth(2026, 11), 30);
  assert.equal(dayInPeriod("2026-11-15", 2026, 11), 15);
  assert.equal(dayInPeriod("2026-12-01", 2026, 11), 30);
  assert.equal(dayInPeriod("2026-10-31", 2026, 11), 0);
  assert.match(dateVN("2026-11-01"), /01\/11\/2026/u);
});

test("format and date helpers handle zero, negative, absent, and month boundaries", () => {
  assert.match(vnd(0), /0\s*₫/u);
  assert.match(vnd(-1_000_000_000_000), /-1\.000\.000\.000\.000\s*₫/u);
  assert.equal(dateVN(null), "—");
  assert.equal(dateVN("bad"), "—");
  assert.equal(dayInPeriod("2026-11-01", 2026, 11), 1);
  assert.equal(dayInPeriod("2026-11-30", 2026, 11), 30);
});
