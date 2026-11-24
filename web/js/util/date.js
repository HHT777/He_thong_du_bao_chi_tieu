export function daysInMonth(year, month) {
  return new Date(Date.UTC(year, month, 0)).getUTCDate();
}

export function dayInPeriod(iso, year, month) {
  if (!iso) return 0;
  const [givenYear, givenMonth, givenDay] = String(iso).slice(0, 10).split("-").map(Number);
  if (givenYear < year || (givenYear === year && givenMonth < month)) return 0;
  if (givenYear > year || (givenYear === year && givenMonth > month)) return daysInMonth(year, month);
  return Math.min(givenDay, daysInMonth(year, month));
}

export function monthKey(year, month) {
  return `${year}-${String(month).padStart(2, "0")}`;
}
