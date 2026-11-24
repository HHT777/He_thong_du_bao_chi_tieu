import test from "node:test";
import assert from "node:assert/strict";
import { visibleExpenses, buildCumulativePoints, buildLimitSteps, buildForecastBand } from "../js/charts/cumulative.js";

const transactions = [
  { txn_date: "2026-11-02", entered_at: "2026-11-02T12:00:00", amount_vnd: 100, kind: "expense" },
  { txn_date: "2026-11-04", entered_at: "2026-11-12T12:00:00", amount_vnd: 900, kind: "expense" },
  { txn_date: "2026-11-05", entered_at: "2026-11-05T12:00:00", amount_vnd: 20, kind: "income" },
  { txn_date: "2026-11-11", entered_at: "2026-11-11T12:00:00", amount_vnd: 500, kind: "expense" },
];

test("BR06: late entry and future transaction do not change day-10 path", () => {
  assert.equal(visibleExpenses(transactions, 2026, 11, 10).length, 1);
  const points = buildCumulativePoints(transactions, 2026, 11, 10);
  assert.equal(points.length, 10);
  assert.equal(points[0].value, 0);
  assert.equal(points[1].value, 100);
  assert.equal(points[9].value, 100);
});

test("BR03: total limit version changes the step only after effective day", () => {
  const limits = [
    { category_id: null, effective_at: "2026-11-01T12:00:00", version: 1, amount_vnd: 1000 },
    { category_id: 3, effective_at: "2026-11-01T12:00:00", version: 1, amount_vnd: 500 },
    { category_id: null, effective_at: "2026-11-15T12:00:00", version: 2, amount_vnd: 1600 },
  ];
  const before = buildLimitSteps(limits, 2026, 11, 10);
  assert.equal(before[14].value, 1000);
  const after = buildLimitSteps(limits, 2026, 11, 20);
  assert.equal(after[13].value, 1000);
  assert.equal(after[14].value, 1600);
  assert.equal(after[29].value, 1600);
});

test("forecast band uses backend snapshots through the visible cutoff", () => {
  const band = buildForecastBand([
    { mark_day: 15, point_vnd: 200, lo80_vnd: 150, hi80_vnd: 250 },
    { mark_day: 10, point_vnd: 100, lo80_vnd: 70, hi80_vnd: 130 },
  ], 10);
  assert.deepEqual(band, [{ day: 10, value: 100, lo: 70, hi: 130 }]);
});
