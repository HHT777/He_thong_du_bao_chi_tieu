import { store } from "./store.js";

const key = "ngansach-theme";

export function initTheme() {
  let saved;
  try { saved = localStorage.getItem(key); } catch { saved = null; }
  const preferred = window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  const theme = saved === "dark" || saved === "light" ? saved : preferred;
  document.documentElement.dataset.theme = theme;
  store.setState({ theme });
  return theme;
}

export function toggleTheme() {
  const theme = store.getState().theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = theme;
  store.setState({ theme });
  try { localStorage.setItem(key, theme); } catch { /* Private browsing may block storage. */ }
  return theme;
}
