# go2padel.co.uk site generator

The site in the repository root is generated. Do not edit the HTML files by hand.

- Venue data (`TOWNS`), guides (`GUIDES`), blog posts (`POSTS`), templates and CSS all live in `build.py`.
- Rebuild from the repository root with: `python3 _generator/build.py .`
- Run `python3 _generator/check.py` after every build. Publish only if it prints `OK`.
- GitHub Pages does not serve this folder, because its name starts with an underscore.

## Rules

- Only add venues confirmed from the venue's own site, a booking platform, the LTA or local news.
- Mark venues not confirmed open with `"open": False` and a note. Do not publish prices.
- Blog posts: every factual claim needs a source link in the body. Write in your own words, in plain UK English.
- Owner's rule: never list or mention the Go2Padel centre at Hellaby (Sandbeck Way), the Grange Park Golf Club
  courts at Kimberworth, or their operator Top Play / the Eyre family businesses, anywhere on the site.
- Do not change the domain enquiry form, the analytics script (`SITE_JS`), or the cookies section without the owner asking.
