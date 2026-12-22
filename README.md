# Black Fayetteville
## Historical Records Project — research edition

A static, source-centered digital public history project modeled on the scope of Black Durham but developed from Fayetteville’s own documentary record.

**Status: draft research edition.** Candidate OCR extractions and historical interpretations require historian verification before citation or public release.

### Open the site
Open `index.html` in a browser after extracting the ZIP, or serve the entire directory:
```
python3 -m http.server 8000
```
Then visit http://localhost:8000/. There is no build dependency or network requirement for the local archive, charts, image evidence, notebook, or searches. Internet Archive source links and modern OpenStreetMap links require internet access. Browser-local notes are most reliably retained when served via HTTP.

### Corpus and scope
- 10 directory PDFs, dated 1924–1954 (the 1954 volume is titled 1954–55).
- 34,217 candidate listings from eight explicitly marked directory editions. The 1924 title page identifies asterisks as the racial classification convention; 1937–1951 source candidates contain the publisher's (c) label. These are OCR record lines, not persons or population counts.
- 23,339 entries include an extracted numbered-address and street field.
- 307 possible exact candidate-name and parsed-address matches against the 1953 and 1954 unmarked directories, kept separate from the marked series.
- 174 candidate street-guide descriptions from PDF pages 107–112 of the 1924 directory.
- 242 issue folders of the Fayetteville State student newspaper spanning 1946–2013; 2,057 indexed OCR pages. 118 issues use combined PDFs; 124 use sequence PDF files. Original sequence or PDF positions are preserved.
- 46 selected archive scan images including directory title pages, original evidence pages, and newspaper pages. Full directories and newspaper OCR are not distributed.

### Pages
| Page | Function |
|---|---|
| index.html | Exhibition, archive overview and documentary trends |
| archive.html | Full candidate directory search and compact newspaper page keyword search |
| directories.html | Edition volumes, comparative occupation signals, and later possible matches |
| map.html | Interactive TIGER/Line corridor map with year, occupation, comparison, and 1924 guide layers |
| terrain.html | 3D modern elevation viewer using public Terrarium tiles and directory-linked roads |
| historical-maps.html | Historical USGS catalog and external cartographic collections; 1924 guide map |
| streets.html | Ranked street listing, 100-block counts, numbered address histories and edition filters |
| guide.html | 1924 street-guide descriptions and printed relationship explorer |
| institutions.html | Six curated institution research files plus keyword explorer |
| press.html | Issue and page browser, topic and decade filters |
| threads.html | Six historical research pathways connecting directories and press |
| notebook.html | Browser-local commentary notebook and Markdown/JSON export |
| sources.html | Methodology, provenance, limitations and CSV downloads |

### Interpretation and reconstruction limits
Explicit historical racial classifications do not establish self-identification. Surname continuations, occupation groups, housing/rooming indicators, and streets are OCR-derived candidates that may contain substantial errors. No inferred race assignments are made for the unmarked volumes. A repeated house number is not evidence of the same structure or individual; h/r syntax does not establish property ownership.

### Spatial edition
The interactive map packages the actual 2024 US Census TIGER/Line Roads for Cumberland County (FIPS 37051), filtered to the Fayetteville study window. The reproducible matching script assigns 245 OCR street strings (17,820 numbered-address candidates) to normalized modern road names or a unique modern base name in the study window. 5,519 numbered-address candidates remain unresolved. Eighty-nine 1924 street-guide descriptions have candidate modern matches. Name-only matches are leads, not proven historical alignments. Counts are not persons, population, verified employment, or ownership. The map has a locally stored road network plus optional OpenStreetMap/USGS modern base tiles. Rebuild with `python3 tools/build_spatial.py /path/to/tl_2024_37051_roads.zip` (requires pyshp); source [TIGER/Line Roads](https://www2.census.gov/geo/tiger/TIGER2024/ROADS/tl_2024_37051_roads.zip). Match table: `data/street-matches.csv`. Leaflet is bundled under its BSD license.

The 3D terrain page samples live public AWS Open Data Terrarium elevation tiles; it shows modern elevation and candidate street corridors, not historical building heights. External services may fail or be unavailable offline. The map room queries the USGS National Map historical catalog and links to original map files and the Library of Congress Sanborn collection. Historical scans have not been rectified into a local georeferenced overlay. No historic parcel points, census estimates or invented neighborhood boundaries are presented.

Some newspaper date folders contain grouped PDF pages rather than an original issue PDF; sequence page references use the source filename convention. Brief OCR windows can combine newspaper columns; keyword signals are not verified headlines or article counts. The index is compact, not full-text.

### Source access and publication
Directories: Hill Directory Company, supplied Internet Archive PDFs. Use the source page link and PDF page position. Newspapers: supplied Fayetteville State student newspaper collection; use the exact issue folder, date, sequence filename or combined PDF page. Selected scanned pages are included to support review. **Review copyright, reuse permissions, and historian verification before publishing**. No Durham evidence was repurposed as Fayetteville evidence.

### Rebuild and tests
`tools/rebuild.py` accepts two directory paths, plus an optional scratch directory. It calls Poppler pdftotext and builds the public data. The site includes no full OCR dumps. Selected scan images are already included in the project. Run `node tools/test.js` for the static render and evidence smoke tests; run `node --check app.js` for syntax verification. Browser UI preview was not available because the browser's policy blocks local file preview; static render tests were executed instead.

For future expansion, prioritize reviewed directory extraction, entity resolution, verified historical address geocoding, rectified Sanborn and USGS map overlays, historical census evidence, and building footprints.


### Durham-format exhibition / then-and-now edition (2026-12-22)
The landing page follows the Black Durham exhibition sequence: document gallery, integrated search, neighborhood stories, edition timeline, then-and-now research and collection navigation. The new neighborhood page has eight source-centered geographic research areas (not surveyed boundaries); the street walk orders actual directory address strings along a candidate modern corridor without inventing building coordinates. The institution files contain 33 individually written source-based histories plus additional repeated-name OCR leads. The four historical threads link these files, streets, source pages and press.

The present-day crosswalk contains nine highway-marker records drawn from the **Guide to North Carolina Highway Historical Markers**, November 2019, Cumberland County, pp. 63–67 (locally supplied/public state guide text; consult [updated official guide](https://www.dncr.nc.gov/nc-historical-markers-guide-summer-2026/open)). Marker descriptions are summarized; map points are documented road intersections computed from TIGER/Line, not exact post coordinates. Unspecified road locations are not pinned. Eight National Register site/district references are drawn from the [Cumberland County National Register index](https://en.wikipedia.org/wiki/National_Register_of_Historic_Places_listings_in_Cumberland_County,_North_Carolina), with individual NPS record links; where index coordinates conflict with a listed street address, the site is not pinned. National Register status does not establish present condition or public access. Verify against nominations before claiming exact building fabric. The documented Orange/Chance and Ramsey/Moore intersections are mapped using TIGER/Line and directory cross-references.

The 1924 guide scan (printed p. 110) confirms **McIver**, repairing an OCR confusion with `Mclver`; the 1924 guide p. 107 documents Barrett formerly Plant Avenue. Road-name similarity is not proof of identical alignments or verified historical building locations. Maps, tours, institutional summaries, and heritage data use no Durham historical records. Historical cartography remains unrectified; maps show modern terrain and road geometry. See `updates.html` for the source-check log.

## Green Book travel network (1939–1964)

See [Green Book exhibit](greenbook.html). The project’s selected North Carolina edition spreadsheet supplies 34 Fayetteville-assigned rows (1939, 1947, 1956, 1963–64); the 1946 original scan, printed pages 6 and 65, supplies 13 transcribed entries. Grouped into 20 place/lead files, including 4 geographically unresolved files. Dataset points are approximate, not surveyed historic addresses. Conflicting 1956 Restful Inn address is preserved but not treated as a separate property. Directory-linked histories preserve source year and original page links. The public CSV includes the Fayetteville subset only; no private spreadsheet URL or credentials are published.
