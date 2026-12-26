function getISOWeek(date) {
  const d = new Date(Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()));
  const dayNum = d.getUTCDay() || 7;
  d.setUTCDate(d.getUTCDate() + 4 - dayNum);
  // The Thursday determines both the ISO week number and its week-year.
  const year = d.getUTCFullYear();
  const yearStart = new Date(Date.UTC(year, 0, 1));
  const week = Math.ceil((((d - yearStart) / 86400000) + 1) / 7);
  return { week, year };
}

function updateWeekNumber() {
  const { week, year } = getISOWeek(new Date());

  const weekNumberElement = document.querySelector(".week-number");
  const weekYearElement = document.querySelector(".week-year");

  // Only announce a change when the displayed week actually changes.
  if (weekNumberElement && weekNumberElement.textContent !== String(week)) {
    weekNumberElement.textContent = String(week);
  }
  if (weekYearElement && weekYearElement.textContent !== String(year)) {
    weekYearElement.textContent = String(year);
  }
}

document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
  anchor.addEventListener("click", (e) => {
    const href = anchor.getAttribute("href");
    if (!href || href === "#") return;
    const target = document.querySelector(href);
    if (!target) return;
    e.preventDefault();
    target.scrollIntoView({ behavior: "smooth", block: "start" });
  });
});

updateWeekNumber();
// The page can remain open through Monday midnight or a device sleep.
setInterval(updateWeekNumber, 60_000);
window.addEventListener("focus", updateWeekNumber);
window.addEventListener("pageshow", updateWeekNumber);
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "visible") updateWeekNumber();
});
