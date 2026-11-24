import { h } from "./util/dom.js";
import { t } from "./i18n/vi.js";
import { store } from "./store.js";
import { emptyState } from "./components/empty-state.js";

const routes = new Map();
let root;

export function registerRoute(path, view, { publicRoute = false } = {}) {
  routes.set(path, { view, publicRoute });
}

export function currentPath(hash = location.hash) {
  const path = hash.replace(/^#/, "").split("?")[0];
  return path.startsWith("/") ? path : "/dashboard";
}

export function navigate(path) {
  location.hash = `#${path}`;
}

export function renderRoute() {
  const path = currentPath();
  const entry = routes.get(path);
  if (!store.getState().token && !(entry?.publicRoute)) {
    navigate("/login");
    return;
  }
  const content = entry
    ? entry.view()
    : emptyState(t("unknownRoute"), t("unknownRouteHint"),
      h("a", { href: "#/dashboard", className: "button" }, t("backDashboard")));
  root.replaceChildren(content);
}

export function startRouter(element) {
  root = element;
  window.addEventListener("hashchange", renderRoute);
  if (!location.hash) navigate("/dashboard");
  renderRoute();
}
