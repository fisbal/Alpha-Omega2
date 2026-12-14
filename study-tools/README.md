# Study tools (how new chapters are added)

Not part of the app. `app/index.html` is the whole app; these scripts add chapters to it.

- `commentary/<Book>/<chapter>.txt` — the commentary source: `@intro`, `@intro_fr`, then `@<verse>[*] | tag ;; tag` followed by the note (`*` = key verse).
- `texts.py` — verse text for the four public-domain translations:
  KJV and Darby (French) from github.com/scrollmapper/bible_databases (`formats/json/KJV.json`, `FreJND.json`),
  World English Bible from the npm package `world-english-bible`,
  Louis Segond 1910 from github.com/Beblia/Holy-Bible-XML-Format (`FrenchBible.xml`).
- `build.py` — inserts the chapters into a base copy of `app/index.html` (the commit before 1 Corinthians: 61029b6) and registers them in `COMMENTARY` and `READY`.
- `regress.py` — opens every ready chapter in a browser and checks verse counts, empty texts or notes, and page errors.

Paths inside the scripts point at /home/claude; adjust them to where the sources are downloaded.
