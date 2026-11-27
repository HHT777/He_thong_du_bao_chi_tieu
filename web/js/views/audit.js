import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";
import { dateVN, vnd } from "../util/format.js";
import { api } from "../api.js";
import { emptyState } from "../components/empty-state.js";
import { periodView, section } from "../components/period-view.js";

function eventLabel(item) {
  if (item.kind === "budget_limit") return t("auditLimit", { id: item.id });
  if (item.kind === "transaction_revision") return t("auditRevision", {
    id: item.transaction_id, version: item.version,
  });
  return t("auditDecision", { id: item.alert_id });
}

function eventDetail(item) {
  if (item.kind === "budget_limit") return vnd(item.amount_vnd);
  if (item.kind === "transaction_revision") return item.is_deleted ? t("auditDeleted") : item.reason;
  return t(item.choice === "reject" ? "reject" : item.choice === "defer" ? "defer" : "confirm");
}

export function auditView() {
  return periodView("/audit", "audit", async ({ period }) => {
    const events = await api.get(`/api/periods/${period.id}/audit`);
    if (!events.length) return section(t("auditTimeline"), emptyState(t("auditEmpty"), ""));
    return section(t("auditTimeline"), h("ol", { className: "audit-list" }, events.map((item) =>
      h("li", { "data-at": item.at },
        h("time", { className: "audit-time", datetime: item.at },
          `${dateVN(item.at)} ${String(item.at).slice(11, 16)}`),
        h("strong", {}, eventLabel(item)),
        h("p", {}, eventDetail(item) || t("emptyValue"))))));
  });
}
