import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";
import { field } from "../components/field.js";
import { api } from "../api.js";
import { store } from "../store.js";
import { navigate } from "../router.js";

export function loginView(mode = "login") {
  const register = mode === "register";
  const email = field({ id: "email", label: t("email"), type: "email", required: true, autocomplete: "email" });
  const password = field({ id: "password", label: t("password"), type: "password", required: true,
    autocomplete: register ? "new-password" : "current-password", hint: register ? t("passwordHint") : null });
  const submit = h("button", { type: "submit", className: "button button--block" }, t(register ? "signUp" : "signIn"));
  const errorLine = h("p", { className: "auth-form__error", role: "alert" });
  const form = h("form", { className: "auth-form" }, email.element, password.element, errorLine, submit);
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    errorLine.textContent = "";
    if (!form.reportValidity()) return;
    submit.disabled = true;
    try {
      const endpoint = register ? "/api/auth/register" : "/api/auth/login";
      const result = await api.post(endpoint, { email: email.input.value.trim(), password: password.input.value }, { silent: true });
      store.setState({ token: result.access_token });
      const user = await api.get("/api/me", { silent: true });
      store.setState({ user, selectedPeriodId: null });
      navigate("/dashboard");
    } catch (error) {
      errorLine.textContent = error.message || t("authFailed");
    } finally { submit.disabled = false; }
  });
  const switchLink = h("a", { href: register ? "#/login" : "#/register" }, t(register ? "signIn" : "signUp"));
  return h("div", { className: "auth-page" },
    h("section", { className: "auth-hero" },
      h("div", { className: "brand" }, h("span", { className: "brand__mark", "aria-hidden": "true" }, t("brandSymbol")),
        h("div", {}, h("div", { className: "brand__name" }, t("appName")),
          h("div", { className: "brand__tagline" }, t("appTagline")))),
      h("div", {}, h("h1", {}, t("appTagline")), h("p", {}, t("modelDisclosure"))),
      h("div", { className: "auth-hero__art", "aria-hidden": "true" },
        Array.from({ length: 6 }, () => h("span")))),
    h("section", { className: "auth-panel" }, h("div", { className: "auth-panel__inner" },
      h("h2", {}, t(register ? "signUp" : "welcomeBack")),
      h("p", {}, t(register ? "registerIntro" : "authIntro")),
      form, h("p", { className: "auth-switch" }, t(register ? "haveAccount" : "needAccount"), " ", switchLink))));
}
