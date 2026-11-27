import { h } from "../util/dom.js";
import { t } from "../i18n/vi.js";
import { dateVN, vnd } from "../util/format.js";
import { api } from "../api.js";
import { showToast } from "../components/toast.js";
import { emptyState } from "../components/empty-state.js";
import { dataTable } from "../components/table.js";
import { periodView, section } from "../components/period-view.js";

export function reviewView() {
  return periodView("/review", "review", async ({ period, reload }) => {
    const rows = await api.get(`/api/periods/${period.id}/review`);
    if (!rows.length) return section(t("reviewList"), emptyState(t("noReview"), ""));
    return section(t("reviewList"), dataTable([
      t("txnDate"), t("amount"), t("method"), t("transactionActions")],
    rows.map((row) => [dateVN(row.txn_date), vnd(row.amount_vnd), row.method,
      h("button", { type: "button", className: "button", onClick: async () => {
        try {
          await api.post(`/api/transactions/${row.id}/review`, {});
          showToast(t("reviewedSaved"));
          reload();
        } catch { /* API wrapper shows the error. */ }
      } }, t("markReviewed"))])));
  });
}
