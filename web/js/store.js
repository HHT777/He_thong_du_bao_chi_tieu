export function createStore(initial = {}) {
  let state = { ...initial };
  const listeners = new Set();
  return {
    getState: () => ({ ...state }),
    setState(patch) {
      state = { ...state, ...(typeof patch === "function" ? patch({ ...state }) : patch) };
      for (const listener of listeners) listener({ ...state });
      return { ...state };
    },
    subscribe(listener) {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
  };
}

export const store = createStore({ token: null, user: null, selectedPeriodId: null,
  demo: false, demoFingerprint: null, theme: "light" });
