# Quantum Standards Zoo (QS Zoo)

An independent catalog of quantum computing, communications, sensing and post-quantum cryptography standards, formal and de facto: **https://quantumstandardszoo.org**

Each entry has a short description, a status, links to official sources and the date it was last checked. De facto entries also say why they are listed.

## Use the data
- [CSV](https://quantumstandardszoo.org/data/standards.csv) and [JSON](https://quantumstandardszoo.org/data/standards.json)
- [JSON Schema](schema/standards.schema.json)
- To cite it, see [How to cite](https://quantumstandardszoo.org/#cite) or `CITATION.cff`

## Correct or add something
Use the [contact page](https://quantumstandardszoo.org/#contact) or open an issue. See [CONTRIBUTING.md](CONTRIBUTING.md).

## What is here
- `data/` the catalog. `standards.json` is the source of truth.
- `src/` the pages, styles and fonts.
- `build.py` makes the site in `dist/`. It needs only Python 3.9 or later: `python3 build.py && python3 -m http.server -d dist 8000`
- `MAINTENANCE.md` rules for the daily and weekly checks.
- `deploy/` AWS setup, not in use yet.

Not affiliated with any standards body. Not legal or compliance advice. See [About and legal](https://quantumstandardszoo.org/about.html).

## License
Copyright (C) 2026 Michael J. Schallop. The catalog data and text (`data/`, and the words on the site) are licensed under [CC BY 4.0](LICENSE-DATA.txt). The code is licensed under the [MIT License](LICENSE). The fonts in `src/fonts/` have their own SIL Open Font License. None of these cover the editor's photo (`src/editor.jpg`), the standards themselves, or the names and marks of other organizations.
