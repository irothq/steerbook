# irot Steerbook: website

Static, multilingual site (en, de, es, fr) for the open-source project. Pure Python standard library.

```bash
python3 web/build.py     # writes web/dist/
python3 web/check.py     # exit code 1 and readable messages on any problem
python3 -m http.server 8000 --directory web/dist   # look at it: http://127.0.0.1:8000/en/
```

- `build.py` reads the repository one level up (read only) and computes every number on the pages
  from it: test functions (`ast` over `tests/`), corpus cases, metrics, commands, thresholds,
  and the example tables (`beispiele/`). It stops with an assertion if the repository and the
  texts drift apart (for example a new command without a description in each language).
- Texts live in `texte/<lang>.py`. Numbers appear as `[[tokens]]`, never typed by hand.
- `BASE` (provisional host, `https://steerbook.irot.com`) is the only place that names the domain.
- `check.py` verifies: title 30-60 and description 70-160 characters, exactly one h1, canonical,
  reciprocal hreflang, internal links and anchors, no external resource (only links to
  github.com/irothq/steerbook and irot.com legal pages), JSON-LD parses and has no `offers`,
  FAQPage questions and answers appear in the visible text, sitemap, robots.
- The irot logo and the irot Sans font are irot's brand, not part of the open-source licence, and
  are not in this repository. Without them the site builds with a text mark and the system font.
  To build with them: `IROT_BRAND_KIT=<kit>` (with `static/img/logo-text.svg`,
  `logo-text-hueso.svg`, `static/favicon.svg`) and `IROT_FONTS=<folder>` (`irotSans-Medium.woff2`,
  `irotSans-Bold.woff2`, `irotSans-Medium.ttf`). Nothing is loaded from a third party, no scripts,
  no cookies.
- `PALABRAS.md`: keyword research (sources, dates, no invented volumes).
- Nothing here publishes anything. `dist/` is generated output.
