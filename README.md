# The Cure Salon Suites website

Live at https://www.thecuresalonsuites.com, hosted on Netlify. Every push to `main` goes live automatically.

## Pages

| URL | Who it's for |
| --- | --- |
| `/` | Everyone: choose "Lease a suite" or "Find your pro" |
| `/lease/` | Beauty pros: Suite 5, what's included, how leasing works, Olivia, FAQ, tour form |
| `/find-a-pro/` | Clients: every pro with booking links, filters, client FAQ |
| `/springboro/`, `/waynesville/` | One page per location, for each Google Business Profile |

## Making changes

1. Edit `src/` (pages, shared pieces, styles) or the tenant list and locations at the top of `build.py`.
2. Run `python3 build.py`, which rebuilds everything in `public/`.
3. Commit `src/`, `build.py` and `public/` together and push.

Each deploy uses Netlify credits, so group edits together. The tour form is a Netlify Form named `tour-request`.
