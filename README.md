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
| streets.html | Ranked street listing, 100-block counts, numbered address histories and edition filters |
| guide.html | 1924 street-guide descriptions and printed relationship explorer |
| institutions.html | Six curated institution research files plus keyword explorer |
| press.html | Issue and page browser, topic and decade filters |
| threads.html | Six historical research pathways connecting directories and press |
| notebook.html | Browser-local commentary notebook and Markdown/JSON export |
| sources.html | Methodology, provenance, limitations and CSV downloads |

### Interpretation and reconstruction limits
Explicit historical racial classifications do not establish self-identification. Surname continuations, occupation groups, housing/rooming indicators, and streets are OCR-derived candidates that may contain substantial errors. No inferred race assignments are made for the unmarked volumes. A repeated house number is not evidence of the same structure or individual; h/r syntax does not establish property ownership.

This is not yet a geocoded historical atlas: the street atlas represents addresses and blocks, and the guide explorer represents printed relationships. No invented pins, census estimates, historical neighborhood boundaries, building footprints, or 3D terrain are included. Modern map links are lookup aids only. A separate GIS and archival verification phase is needed for such features.

Some newspaper date folders contain grouped PDF pages rather than an original issue PDF; sequence page references use the source filename convention. Brief OCR windows can combine newspaper columns; keyword signals are not verified headlines or article counts. The index is compact, not full-text.

### Source access and publication
Directories: Hill Directory Company, supplied Internet Archive PDFs. Use the source page link and PDF page position. Newspapers: supplied Fayetteville State student newspaper collection; use the exact issue folder, date, sequence filename or combined PDF page. Selected scanned pages are included to support review. **Review copyright, reuse permissions, and historian verification before publishing**. No Durham evidence was repurposed as Fayetteville evidence.

### Rebuild and tests
`tools/rebuild.py` accepts two directory paths, plus an optional scratch directory. It calls Poppler pdftotext and builds the public data. The site includes no full OCR dumps. Selected scan images are already included in the project. Run `node tools/test.js` for the static render and evidence smoke tests; run `node --check app.js` for syntax verification. Browser UI preview was not available because the browser's policy blocks local file preview; static render tests were executed instead.

For future expansion, prioritize a reviewed directory extraction and entity resolution pass, historical street centerlines and address geocoding, historic USGS map overlays, census evidence, and georeferenced scans.
