# Dhoot Transmission IPO | ECM case study

[![tests](https://github.com/KartikPawar1411/Dhoot-Transmission-IPO-Case/actions/workflows/tests.yml/badge.svg)](https://github.com/KartikPawar1411/Dhoot-Transmission-IPO-Case/actions/workflows/tests.yml)
![sources](https://img.shields.io/badge/sourced_figures-293_from_22_SEBI%2FNSE_documents-0A2540)
![view](https://img.shields.io/badge/analyst_view-%E2%82%B9860--910%2C_priced_at_%E2%82%B9910-1F5AA6)

**How Dhoot Transmission's ₹3,067 crore IPO (NSE/BSE: DHOOTTRANS, listed 17 August 2026) was priced, sized and received, reconstructed from the RHP, the Prospectus and NSE data, with my own view of where it should have priced.**

**Result.** Dhoot priced at **₹871, the top of its ₹829–871 band**. At that price:
- It was valued at **44.9x FY26 P/E** on post-issue shares and **22.8x EV/EBITDA**.
- That is a **16% and 21% discount** to the medians of the four RHP-listed peers (53.5x and 29.0x at 4-Aug-2026 closes).

The book closed **74.2x subscribed** (QIBs 212.9x). The stock closed day one at ₹1,187.05 (+36.3%), leaving **₹1,113 cr on the table**. At +90 days (16 November) it was up 84.1%, while Nifty Auto was down 6.1%.

[![Tearsheet](docs/img/tearsheet.png)](output/Dhoot_IPO_Tearsheet.pdf)
<sub>One-page deal tearsheet. Click it for the PDF.</sub>

| Open | What it is |
|---|---|
| [**Tearsheet**](output/Dhoot_IPO_Tearsheet.pdf) | One page: offer terms, timeline, valuation vs peers, demand, money left on the table, aftermarket, analyst view |
| [**Deck**](output/Dhoot_IPO_Case.pptx) | 8 slides: transaction, valuation vs peers, proceeds, demand, aftermarket, my pricing view, limitations |
| [**Workbook**](output/Dhoot_IPO_Case.xlsx) | Terms, Financials, Peers, Valuation, Proceeds & Dilution, Demand, Aftermarket, Checks. Every output is a live formula |
| [**Write-up**](docs/ipo_case.md) | Method, definitions, peer selection, my price range, limitations, five interview questions with answers |
| [**Source register**](docs/sources.md) | Every primary document and the figures it supports; generated from the data |
| [**Presentation design**](design/) | An 11-slide web deck, a deal one-pager and a dashboard concept, all read from output/results.json |

## The deal in 30 seconds

| | |
|---|---:|
| Price band → issue price | ₹829–871 → **₹871** (top of the band) |
| Issue size | **₹3,066.89 cr**: 35.2m shares |
| Fresh issue / offer for sale | ₹1,400.00 cr / ₹1,666.89 cr (46% / 54%) |
| Selling shareholders | BC Asia Investments XV (Bain Capital), 16.0m shares; Mangalam Capital, 3.1m |
| Anchor book | ₹918.3 cr to 36 investors; 60% of the QIB portion; 61% domestic mutual funds |
| Post-issue market cap | ₹17,816 cr |
| P/E (post-issue) vs peer median | **44.9x** vs 53.5x (−16%) |
| EV/EBITDA vs peer median | **22.8x** vs 29.0x (−21%) |
| Subscription: overall / QIB / NII / retail | **74.2x** / 212.9x / 51.9x / 8.1x |
| Listing-day close / gain | ₹1,187.05 / **+36.3%** |
| Money left on the table | **₹1,113 cr** (₹508 cr fresh issue, ₹605 cr OFS) |
| Return at +30 days (Nifty 50 / Nifty Auto) | +82.7% (−5.0% / −8.4%) |
| Return at +90 days, 16-Nov-2026 (Nifty 50 / Nifty Auto) | +84.1% (+3.5% / −6.1%) |
| **Analyst view (my judgement)** | **₹860–910 band, priced at ₹910** |

## What the numbers show

These follow mechanically from the filings and NSE data.

1. **The RHP's 35.7x P/E understates the multiple by about 9 turns.** The RHP divides ₹871 by FY26 diluted EPS on 162.6m weighted-average shares. An investor buys into 204.5m post-issue shares: on that count, P/E is **44.9x**.
2. **It priced cheap to the RHP's own peers, but not to the closest one.** Dhoot sat at a 21% discount to the peer-median EV/EBITDA (29.0x). Against Motherson Sumi Wiring, the closest pure-play, it was at 22.8x vs 25.0x. Without Sona BLW, the outlier, the discount narrows to 10%.
3. **Institutions drove the book.** QIBs bid 212.9x their portion and large NIIs 58.1x; retail bid only 8.1x. Anchors, by contrast, were only 1.01x covered at ₹871.
4. **Most of the aftermarket gain came in the first month.** The stock was +82.7% by 16 September, against falling indices, and moved only 0.8% more by +90 days (16 November).

![Valuation vs peers](docs/img/valuation-vs-peers.png)

## Analyst view: how I would have priced it

> **This is my judgement, not reported fact.** Reasoning and the full method are in the [write-up](docs/ipo_case.md#how-i-would-have-priced-it-analyst-view).

- **Fundamental range: ₹806–909.** Peer-median EV/EBITDA and P/E, each less a 15–25% new-issue discount, converted to a price on post-issue shares and averaged.
- **Recommended band: ₹860–910, priced at ₹910.** That is 46.8x P/E and 23.9x EV/EBITDA, still a 13% and 18% discount to the peer medians.
- **For the top:** 31% revenue growth, net cash of about ₹1,581 cr after the issue, a 17.2% free float and 213x QIB demand.
- **Against going higher:** EBITDA margin down from 18.3% (FY24) to 15.7% (FY26), an anchor book only 1.01x covered, and ₹410 cr of unidentified acquisitions and GCP.
- **What it would have changed:** about ₹75 cr more to the sellers, 15.4m fresh shares instead of 16.1m, and a listing pop of about 30% instead of 36%.

![Analyst view](docs/img/analyst-view.png)

<details>
<summary><b>Proceeds, demand and aftermarket</b></summary>

![Proceeds](docs/img/proceeds.png)
![Demand](docs/img/demand.png)
![Aftermarket](docs/img/aftermarket.png)

</details>

## Built to be checked

- **Primary sources only:** 293 figures from 22 documents, namely the RHP (SEBI), the Prospectus, the price band advertisement, the anchor allocation report, the basis-of-allotment notice, the NSE bid book, NSE closes, and the peers' FY26 XBRL results and shareholding patterns. Every row in `data/*.csv` carries its URL, page and date. Anything that can't be verified stays blank, with a flag saying why.
- **No hard-coded outputs:** every number in the workbook is a formula on the sourced inputs. The tests confirm that the Excel results match an independent Python calculation to 1e-9, cell by cell.
- **26 tests on every push** (GitHub Actions). They check that:
  - every row is sourced, and the sources are SEBI, NSE or BSE only;
  - the RHP's 35.7x P/E and its peer P/Es reproduce from our inputs;
  - share counts, the anchor register and the objects of the issue reconcile to the Prospectus;
  - the multiples, subscription and money left on the table recompute;
  - `results.json` and the source register match the data;
  - the tearsheet is one page and its analyst view is labelled.

  CI also rebuilds the results file and the source register and fails if either drifts from what is committed.
- **Consistent definitions.** EBITDA is the RHP's own definition (p.457), applied to Dhoot and the peers alike. Net debt excludes leases on both sides. Dhoot's EV uses post-issue net debt. Peers are priced at NSE closes on 4 August 2026, the price band date. Details are in the [write-up](docs/ipo_case.md#method).

## Scope

- **Facts plus one labelled view.** Everything is reported or computed from primary sources, except the analyst view, which is marked as mine wherever it appears.
- **Trailing multiples only.** No forecasts are used, and none are in the primary sources.
- **Still to come.** Day 1 and Day 2 subscription are not published by NSE any more and are flagged for manual entry. The +180-day aftermarket checkpoint (15 Feb 2027) has not elapsed and is flagged as blank.

## Presentation design

`design/` adds a presentation layer in the same navy and blue palette as the deck, tearsheet and workbook.
`python design/build_design.py` regenerates all of it from `output/results.json`:

- `design/slides/project/`: an 11-slide web deck (one HTML file per slide plus a shared `deck.css`)
- `design/canvas/project/`: a deal one-pager (`Main.dc.html`) and a dashboard concept for the case (`Dashboard.dc.html`)

As everywhere else in the case, the analyst view is labelled as judgement; everything else is reported or computed.

| One-pager | Deck |
|---|---|
| ![Deal one-pager](design/preview/one_pager.png) | ![Deck slides](design/preview/deck_slides_1.png) |

## Rebuild

```powershell
pip install -r requirements.txt
npm install
powershell -ExecutionPolicy Bypass -File build.ps1
```

`build.ps1` runs the whole pipeline:

1. Compute the results from the CSVs (`src/ipo_case.py`).
2. Build the workbook and recalculate it in desktop Excel.
3. Build the deck (`pptxgenjs`), the tearsheet (`reportlab`) and the web design layer (`design/build_design.py`).
4. Regenerate the source register.
5. Export the README images.
6. Run the tests.

The Excel recalculation and the image export need Excel and PowerPoint on Windows. Everything else runs anywhere, and CI runs it on Linux.

```
data/        ipo_terms, financials, peers, subscription, post_listing, anchor_investors (.csv): the sourced inputs
src/         ipo_case.py: valuation, peers, proceeds and dilution, demand, aftermarket, analyst view
tests/       test_ipo_case.py
docs/        ipo_case.md (write-up), sources.md (register), img/ (README images)
scripts/     apply_theme.js, make_sources.py, export_images.ps1
output/      workbook, deck, tearsheet, results.json, cell_map.json
design/      build_design.py, slides/ (web deck), canvas/ (one-pager, dashboard concept), preview/
```
