import test from "node:test";
import assert from "node:assert/strict";
import { createStore } from "../js/store.js";

test("store emits snapshots and unsubscribe stops notifications", () => {
  const state = createStore({ count: 0 });
  const seen = [];
  const unsubscribe = state.subscribe((snapshot) => seen.push(snapshot.count));
  state.setState({ count: 1 });
  state.setState((current) => ({ count: current.count + 2 }));
  unsubscribe();
  state.setState({ count: 9 });
  assert.deepEqual(seen, [1, 3]);
  assert.equal(state.getState().count, 9);
  const copy = state.getState();
  copy.count = 100;
  assert.equal(state.getState().count, 9);
});
