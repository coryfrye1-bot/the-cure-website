# The Cure Salon Suites website

- Static site. Source in `src/`, tenant list and locations in `build.py`. Output in `public/` (committed; Netlify publishes it with no build step).
- After any change: `python3 build.py`, check pages, then commit `src/`, `build.py` and `public/` together.
- Owners want Olivia as the public face; contact is Olivia's phone (513) 850-4994 and leasing@thecuresalonsuites.com.
- Each push to `main` is a production deploy that costs Netlify credits (free plan), so batch edits.
- The tour form (`tour-request`) is a Netlify Form on `/lease/`; keep its field names stable.
