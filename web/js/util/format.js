import { t } from "../i18n/vi.js";

const moneyFormatter = new Intl.NumberFormat("vi-VN", {
  style: "currency", currency: "VND", maximumFractionDigits: 0,
});
const percentFormatter = new Intl.NumberFormat("vi-VN", {
  style: "percent", minimumFractionDigits: 1, maximumFractionDigits: 1,
});
const decimalFormatter = new Intl.NumberFormat("vi-VN", {
  minimumFractionDigits: 3, maximumFractionDigits: 3,
});
const dayFormatter = new Intl.DateTimeFormat("vi-VN", { day: "2-digit", month: "2-digit", year: "numeric", timeZone: "UTC" });

export function vnd(amount) {
  return Number.isFinite(Number(amount)) && amount != null ? moneyFormatter.format(Number(amount)) : t("emptyValue");
}

export function percent(fraction) {
  return Number.isFinite(Number(fraction)) && fraction != null ? percentFormatter.format(Number(fraction)) : t("emptyValue");
}

export function decimal(value) {
  return Number.isFinite(Number(value)) && value != null
    ? decimalFormatter.format(Number(value)) : t("emptyValue");
}

export function dateVN(iso) {
  if (!iso) return t("emptyValue");
  const date = new Date(`${String(iso).slice(0, 10)}T00:00:00Z`);
  return Number.isNaN(date.getTime()) ? t("emptyValue") : dayFormatter.format(date);
}
