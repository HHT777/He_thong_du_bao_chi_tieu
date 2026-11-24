export function linearScale(domainStart, domainEnd, rangeStart, rangeEnd) {
  const span = domainEnd - domainStart;
  if (!Number.isFinite(span) || span <= 0) throw new RangeError("invalid domain");
  return (value) => rangeStart + ((value - domainStart) / span) * (rangeEnd - rangeStart);
}

export function niceTicks(maxValue, count = 4) {
  if (!Number.isFinite(maxValue) || maxValue < 0 || count < 1) throw new RangeError("invalid axis");
  if (maxValue === 0) return [0];
  const raw = maxValue / count;
  const magnitude = 10 ** Math.floor(Math.log10(raw));
  const unit = [1, 2, 5, 10].find((candidate) => candidate * magnitude >= raw) * magnitude;
  const ceiling = Math.ceil(maxValue / unit) * unit;
  return Array.from({ length: Math.round(ceiling / unit) + 1 }, (_, index) => index * unit);
}

export function polylinePath(points, x, y) {
  return points.map((point, index) => `${index ? "L" : "M"}${x(point.day)} ${y(point.value)}`).join(" ");
}

export function stepPath(points, x, y) {
  if (!points.length) return "";
  return [`M${x(points[0].day)} ${y(points[0].value)}`,
    ...points.slice(1).map((point) => `H${x(point.day)} V${y(point.value)}`)].join(" ");
}

export function bandPath(points, x, y) {
  if (points.length < 2 || points.some((point) =>
    !Number.isFinite(point.lo) || !Number.isFinite(point.hi) || point.lo > point.hi)) return "";
  const upper = points.map((point) => `${x(point.day)} ${y(point.hi)}`);
  const lower = [...points].reverse().map((point) => `${x(point.day)} ${y(point.lo)}`);
  return `M${upper[0]} ` + [...upper.slice(1), ...lower].map((pair) => `L${pair}`).join(" ") + " Z";
}
