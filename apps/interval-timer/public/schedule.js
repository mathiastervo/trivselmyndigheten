// When to remind about a program. Reminders only work while the timer is open in a tab.

const minutes = (hhmm) => { const [h, m] = hhmm.split(':').map(Number); return h * 60 + m; };
const pad = (n) => String(n).padStart(2, '0');
const clock = (min) => `${pad(Math.floor(min / 60))}:${pad(min % 60)}`;

// Evenly spaced times from the first to the last, rounded to 5 minutes. Null if they do not fit.
export function times({ n, from, to }) {
  if (n === 1) return [from];
  const start = minutes(from), end = minutes(to);
  if (end - start < 5 * (n - 1)) return null;
  const list = Array.from({ length: n }, (_, i) => {
    if (i === 0) return start;
    if (i === n - 1) return end;
    return Math.round((start + (i * (end - start)) / (n - 1)) / 5) * 5;
  });
  return list.map(clock);
}

// The latest time that has passed since the last check, or undefined. A computer that was asleep
// gets one reminder when it wakes, but not for times more than 30 minutes ago.
export function due(list, last, now) {
  return list.findLast((time) => {
    const at = new Date(now).setHours(...time.split(':').map(Number), 0, 0);
    return at > last && at <= now && now - at < 30 * 60_000;
  });
}

// The next time after now. After the last one it is the first time tomorrow.
export function upcoming(list, now) {
  const later = list.find((time) => new Date(now).setHours(...time.split(':').map(Number), 0, 0) > now);
  return later ? `kl. ${later}` : `i morgon kl. ${list[0]}`;
}
