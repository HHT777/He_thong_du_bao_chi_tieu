import test from "node:test";
import assert from "node:assert/strict";
import { linearScale, niceTicks, polylinePath, stepPath, bandPath } from "../js/charts/axis.js";

test("axis maps extrema and produces stable round ticks", () => {
  const x = linearScale(1, 31, 0, 300);
  assert.equal(x(1), 0);
  assert.equal(x(16), 150);
  assert.equal(x(31), 300);
  assert.deepEqual(niceTicks(87, 4), [0, 50, 100]);
  assert.throws(() => linearScale(2, 2, 0, 1), RangeError);
});

test("line, version steps and interval band have distinct geometry", () => {
  const x = (day) => day * 10;
  const y = (value) => 100 - value;
  assert.equal(polylinePath([{ day: 1, value: 2 }, { day: 2, value: 4 }], x, y), "M10 98 L20 96");
  assert.equal(stepPath([{ day: 1, value: 2 }, { day: 2, value: 4 }], x, y), "M10 98 H20 V96");
  assert.equal(bandPath([{ day: 1, lo: 2, hi: 8 }, { day: 2, lo: 4, hi: 10 }], x, y),
    "M10 92 L20 90 L20 96 L10 98 Z");
});

test("empty, single-point, missing intervals, and negative values are explicit", () => {
  const x = (value) => value * 10;
  const y = (value) => 100 - value;
  assert.equal(polylinePath([], x, y), "");
  assert.equal(stepPath([], x, y), "");
  assert.equal(bandPath([], x, y), "");
  assert.equal(polylinePath([{ day: 1, value: -5 }], x, y), "M10 105");
  assert.equal(stepPath([{ day: 1, value: -5 }], x, y), "M10 105");
  assert.equal(bandPath([{ day: 1, lo: 0, hi: 10 }], x, y), "");
  assert.equal(bandPath([{ day: 1, lo: 0, hi: 10 }, { day: 2, lo: null, hi: 20 }], x, y), "");
  assert.equal(bandPath([{ day: 1, lo: 15, hi: 10 }, { day: 2, lo: 0, hi: 20 }], x, y), "");
});

test("axis rejects invalid domains and supports large finite totals", () => {
  assert.deepEqual(niceTicks(0), [0]);
  assert.throws(() => niceTicks(-1), RangeError);
  assert.throws(() => niceTicks(Number.NaN), RangeError);
  assert.throws(() => niceTicks(100, 0), RangeError);
  assert.deepEqual(niceTicks(1_000_000_000_000), [0, 500_000_000_000, 1_000_000_000_000]);
  const map = linearScale(0, 1_000_000_000_000, 100, 0);
  assert.equal(map(500_000_000_000), 50);
  assert.throws(() => linearScale(-1, Number.POSITIVE_INFINITY, 0, 100), RangeError);
});
