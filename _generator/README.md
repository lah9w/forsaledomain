# go2padel.co.uk site generator

The site in the repository root is generated. Do not edit the HTML files by hand.

- Venue data, guides, templates and CSS all live in `build.py`.
- Rebuild from the repository root with: `python3 _generator/build.py .`
- GitHub Pages does not serve this folder, because its name starts with an underscore.

Rules for listings: only add venues confirmed from the venue's own site, a booking platform, the LTA or local news.
Mark venues that are not confirmed open with `"open": False` and a note. Do not publish prices.
