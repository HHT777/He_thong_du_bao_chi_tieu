import { t } from "./i18n/vi.js";
import { initTheme } from "./theme.js";
import { registerRoute, startRouter } from "./router.js";
import { loginView } from "./views/login.js";
import { dashboardView } from "./views/dashboard.js";

document.title = t("appName");
initTheme();
registerRoute("/login", () => loginView("login"), { publicRoute: true });
registerRoute("/register", () => loginView("register"), { publicRoute: true });
registerRoute("/dashboard", dashboardView);
startRouter(document.getElementById("app"));
