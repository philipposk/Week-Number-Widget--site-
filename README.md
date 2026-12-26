# Week Number Widget — Website

This is the small marketing website for the Week Number Widget app. It's the page people land on to learn what the widget does, see screenshots, and download the app for their phone. The app itself (the actual phone widget) lives in a separate project.

## What it does
- Explains what the Week Number Widget is and why it's useful
- Shows off features and screenshots
- Points visitors to the download and to the project on GitHub

## Status
Working website. It's a simple, static web page (just text, styling, and a little interactivity — no login or database). Published at weeknumber.6x7.gr.

---
### For developers
Plain static site: `index.html`, `styles.css`, `script.js`, and `favicon.svg`. No build step or dependencies — open `index.html` in a browser to preview. `CNAME` sets the custom domain (`weeknumber.6x7.gr`) for GitHub Pages hosting. The companion app repo is at github.com/philipposk/WeekNumber-Widget.

### Week preview regression checks

The website displays the ISO week-year (not necessarily the calendar year) in the visitor's local timezone. The page refreshes its current-week preview within one minute while open, and on focus or when restored from the background. If JavaScript cannot run, it shows an unavailable state rather than a hard-coded date.

With Python Playwright and a local Chromium executable already installed, run the optional offline browser suite from this directory:

```sh
EXPECT_GREEN=1 CHROMIUM=/path/to/chromium python tests/test_week_preview.py .
```

The test opens the actual site's HTML, CSS and JavaScript with isolated fixture timezones and clocks, aborts non-fixture requests, and checks year boundaries, refresh, screen-reader exposure and unchanged mobile/desktop install links. No production service or native app is used.
