import { test } from "node:test";
import assert from "node:assert/strict";
import { calibrationPoints } from "../js/charts/reliability.js";

test("calibration chart points copy JSON values and skip absent marks", () => {
  const input = { "10": { brier: 0.1498, ece10: 0.0397 },
    "20": { brier: 0.0813, ece10: 0.0278 } };
  assert.deepEqual(calibrationPoints(input), [
    { day: 10, brier: 0.1498, ece: 0.0397 },
    { day: 20, brier: 0.0813, ece: 0.0278 },
  ]);
  assert.deepEqual(calibrationPoints({}), []);
});
