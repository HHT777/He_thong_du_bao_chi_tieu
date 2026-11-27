import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";
import { store } from "../store.js";
import { navigate } from "../router.js";
import { toggleTheme } from "../theme.js";

const destinations = [
  ["/dashboard", "dashboard", "dashboardSymbol"],
  ["/transactions", "transactions", "transactionsSymbol"],
  ["/limits", "limits", "limitsSymbol"],
  ["/categories", "categories", "categoriesSymbol"],
  ["/alerts", "alerts", "alertsSymbol"],
  ["/review", "review", "reviewSymbol"],
  ["/close-period", "closePeriod", "closeSymbolNav"],
  ["/audit", "audit", "auditSymbol"],
  ["/lab", "lab", "labSymbol"],
];

export function themeButton() {
  const button = h("button", { type: "button", className: "icon-button" }, t("themeSymbol"));
  const update = () => button.setAttribute("aria-label", t(store.getState().theme === "dark" ? "themeLight" : "themeDark"));
  update();
  button.addEventListener("click", () => { toggleTheme(); update(); });
  return button;
}

function logoutButton(compact = false) {
  return h("button", { type: "button", className: compact ? "icon-button" : "button button--quiet",
    "aria-label": t("logout"), onClick: () => {
      store.setState({ token: null, user: null, selectedPeriodId: null, demo: false,
        demoFingerprint: null });
      navigate("/login");
    } }, h("span", { "aria-hidden": "true" }, t("logoutSymbol")),
    compact ? null : h("span", { className: "button__text" }, t("logout")));
}

function links(active) {
  return destinations.map(([path, label, symbol]) => h("a", {
    href: `#${path}`, "aria-current": path === active ? "page" : null,
    "aria-label": t(label), title: t(label),
  }, h("span", { "aria-hidden": "true" }, t(symbol)),
  h("span", { className: "side-nav__text" }, t(label))));
}

export function appShell(content, active) {
  const brand = h("div", { className: "brand" },
    h("span", { className: "brand__mark", "aria-hidden": "true" }, t("brandSymbol")),
    h("div", { className: "brand__copy" },
      h("div", { className: "brand__name" }, t("appName")),
      h("div", { className: "brand__tagline" }, t("appTagline"))));
  return h("div", { className: "app-shell" },
    h("aside", { className: "sidebar" }, brand,
      h("nav", { className: "side-nav", "aria-label": t("navigation") }, links(active)),
      h("div", { className: "sidebar__footer" }, logoutButton())),
    h("main", { className: "main-content", id: "main-content" }, content),
    h("nav", { className: "mobile-nav", "aria-label": t("navigation") },
      links(active), logoutButton(true)));
}
