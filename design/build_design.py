"""Build the web slide deck and the one-pager / dashboard canvas from output/results.json.

    python design/build_design.py        (from the repository root, after src/ipo_case.py)

Everything is reported or computed, except the analyst view, which is labelled as judgement wherever it appears.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "design"))

import corp_kit as K  # noqa: E402

R = json.loads((ROOT / "output" / "results.json").read_text(encoding="utf-8"))
t, fin, vc, ps, pr, pd, dm, am, my = (R[k] for k in ("terms", "financials", "valuation", "peer_summary", "premium", "proceeds", "demand", "aftermarket", "my_range"))
v, rb = vc["final_price"], my["recommended_band"]["high"]
cr = lambda x, d=0: f"{'−' if x < 0 else ''}₹{abs(x):,.{d}f} cr"  # noqa: E731
mx = lambda x: f"{x:.1f}x"  # noqa: E731
pc = lambda x, d=1: f"{x * 100:.{d}f}%"  # noqa: E731
sg = lambda x, d=1: f"{'+' if x >= 0 else '−'}{abs(x * 100):.{d}f}%"  # noqa: E731
mn = lambda x: f"{x / 1e6:.1f}m"  # noqa: E731
FIN = lambda k, y: fin[k][f"FY{y}"] / 10  # INR mn -> INR cr  # noqa: E731
FOOT = "RHP, anchor report, prospectus, allotment notice, NSE bid book and closes, peers' FY26 XBRL · not investment advice"

# What pricing at ₹910 instead of ₹871 would have changed (same arithmetic as the write-up).
extra_to_sellers = t["ofs_shares"] * (910 - 871) / 1e7
fresh_shares_910 = t["fresh_issue_amount"] * 1e6 / 910
pop_910 = dm["listing_close"] / 910 - 1
assert abs(extra_to_sellers - 75) < 1 and abs(fresh_shares_910 / 1e6 - 15.38) < 0.01, "pricing-at-910 arithmetic moved"
disc_pe, disc_ev = rb["pe"] / ps["pe"]["median"] - 1, rb["ev_ebitda"] / ps["ev_ebitda"]["median"] - 1
margins = {y: fin["ebitda"][f"FY{y}"] / fin["revenue_from_operations"][f"FY{y}"] for y in (2024, 2025, 2026)}
growth26 = fin["revenue_from_operations"]["FY2026"] / fin["revenue_from_operations"]["FY2025"] - 1

short = {"MSUMI": "Motherson Wiring", "MINDACORP": "Minda Corp", "UNOMINDA": "Uno Minda", "SONACOMS": "Sona BLW"}
peers = sorted(R["peers"].items(), key=lambda kv: kv[1]["ev_ebitda"])
ev_bars = [("Dhoot at ₹871", v["ev_ebitda"], mx(v["ev_ebitda"]), "navy")] + [(short[k], p["ev_ebitda"], mx(p["ev_ebitda"]), "amber") for k, p in peers]
val_rows = [["P / E (post-issue shares)", mx(vc["lower_band"]["pe"]), mx(v["pe"]), mx(ps["pe"]["median"]), sg(pr["pe"])],
            ["EV / EBITDA", mx(vc["lower_band"]["ev_ebitda"]), mx(v["ev_ebitda"]), mx(ps["ev_ebitda"]["median"]), sg(pr["ev_ebitda"])],
            ["EV / Sales", mx(vc["lower_band"]["ev_sales"]), mx(v["ev_sales"]), mx(ps["ev_sales"]["median"]), sg(pr["ev_sales"])],
            ["P / B (post-money)", mx(vc["lower_band"]["pb"]), mx(v["pb"]), mx(ps["pb"]["median"]), sg(pr["pb"])],
            ["Market cap (₹ cr)", f"{vc['lower_band']['market_cap']:,.0f}", f"{v['market_cap']:,.0f}", "–", "–"]]
peer_rows = [["Dhoot at ₹871", f"{v['market_cap']:,.0f}", mx(v["pe"]), mx(v["ev_ebitda"]), mx(v["ev_sales"]), pc(margins[2026])]] + [
    [short[k], f"{p['market_cap']:,.0f}", mx(p["pe"]), mx(p["ev_ebitda"]), mx(p["ev_sales"]), pc(p["ebitda_margin"])] for k, p in peers]
fin_rows = [[label] + [f"{FIN(k, y):,.0f}" for y in (2024, 2025, 2026)] for label, k in
            (("Revenue from operations", "revenue_from_operations"), ("EBITDA (RHP definition)", "ebitda"), ("Profit after tax", "pat"), ("Total borrowings", "total_borrowings"))] + [
    ["EBITDA margin"] + [pc(margins[y]) for y in (2024, 2025, 2026)]]
fc = dm["final_by_category"]
dem_bars = [("QIB (ex-anchor)", fc["QIB (ex-anchor)"], mx(fc["QIB (ex-anchor)"]), "navy"), ("NII above ₹10 lakh", fc["NII >10 lakh"], mx(fc["NII >10 lakh"]), "blue"),
            ("NII ₹2–10 lakh", fc["NII 2-10 lakh"], mx(fc["NII 2-10 lakh"]), "blue"), ("Retail", fc["Retail"], mx(fc["Retail"]), "amber"),
            ("Employee", fc["Employee"], mx(fc["Employee"]), "amber"), ("Total book", fc["Total"], mx(fc["Total"]), "navy")]
cps = [("Listing day, 17 Aug", am["Listing day"]), ("+30 days, 16 Sep", am["+30 days"]), ("+90 days, 16 Nov", am["+90 days"])]
after_rows = [[lab, sg(a["DHOOTTRANS"]), sg(a["NIFTY 50"]), sg(a["NIFTY AUTO"]), sg(a["excess_vs_NIFTY AUTO"])] for lab, a in cps] + [
    ["+180 days, 13 Feb 2027", "not elapsed", "–", "–", "–"]]
objects = [[k, f"{x:,.1f}"] for k, x in pd["objects"].items()] + [["Net proceeds", f"{pd['objects_total']:,.1f}"]]

slides = [
    {"type": "cover", "id": "cover", "eyebrow": "ECM case study · NSE: DHOOTTRANS",
     "title": ["Dhoot Transmission", "IPO, 2026"],
     "lede": f"{cr(pd['gross_offer'])} raised at ₹871, the top of the ₹829–871 band, on a book {mx(fc['Total'])} subscribed",
     "tag": "Reconstructed from SEBI filings and NSE data · analyst view labelled"},
    {"type": "kpi", "id": "summary", "eyebrow": "The deal in brief", "title": f"Top of the band, {mx(fc['Total'])} subscribed, {sg(dm['listing_gain_pct'])} on listing day",
     "cards": [("Issue size", cr(pd["gross_offer"]), f"{pc(pd['fresh_share_of_offer'], 0)} fresh, {pc(pd['ofs_share_of_offer'], 0)} offer for sale"),
               ("Issue price", "₹871", "band ₹829–871"),
               ("Market cap", cr(v["market_cap"]), "on post-issue shares"),
               ("Listing-day close", sg(dm["listing_gain_pct"]), f"₹{dm['listing_close']:,.2f}")],
     "points": [f"{mn(t['total_offer_shares'])} shares: {mn(t['fresh_issue_shares'])} fresh and {mn(t['ofs_shares'])} sold by BC Asia Investments XV (Bain Capital) and Mangalam Capital.",
                f"Anchor book {cr(t['anchor_amount'] / 10, 1)} to {t['anchor_investor_count']:.0f} investors; {pc(dm['anchor_mf_share'], 0)} to domestic mutual funds.",
                "Book-running lead managers: Axis Capital, Jefferies India, Kotak Mahindra Capital, Nomura and SBI Capital Markets."]},
    {"type": "table", "id": "valuation", "eyebrow": "Valuation, FY26 basis", "title": f"At ₹871: {mx(v['pe'])} P/E on post-issue shares, {pc(-pr['pe'], 0)} below peers",
     "header": ["", "₹829 low", "₹871 issue", "Peer median", "Issue vs median"], "widths": [32, 17, 17, 17, 17], "hl": 1, "rows": val_rows,
     "points": [f"The RHP's {t['rhp_cap_price_pe']}x divides ₹871 by EPS on 162.6m weighted pre-issue shares; investors buy into {v['post_shares'] / 1e6:.1f}m post-issue shares.",
                f"Post-issue net cash {cr(-v['net_debt_post'])}."]},
    {"type": "bars", "id": "peer", "eyebrow": "EV / EBITDA vs the four RHP peers", "title": f"{mx(v['ev_ebitda'])} EV/EBITDA against a {mx(ps['ev_ebitda']['median'])} peer median",
     "rows": ev_bars, "note": "FY26 EBITDA; peers at NSE closes on the band date. Motherson Wiring is the closest pure-play; Sona BLW is the outlier."},
    {"type": "table", "id": "peers", "eyebrow": "Peer table, FY26", "title": "Cheap to the RHP's peer set, close to its nearest pure-play",
     "header": ["Company", "Mkt cap (₹ cr)", "P / E", "EV / EBITDA", "EV / Sales", "EBITDA margin"], "widths": [28, 16, 13, 15, 13, 15], "hl": 0, "rows": peer_rows,
     "points": [f"Dhoot's FY26 EBITDA margin of {pc(margins[2026])} sits above Motherson Wiring's and below Sona BLW's.",
                "All four peers are named in the RHP; multiples use reported FY26 figures."]},
    {"type": "split", "id": "financials", "eyebrow": "Restated financials, ₹ cr", "title": f"Revenue grew {pc(growth26, 0)} in FY26 while EBITDA margin fell to {pc(margins[2026])}",
     "header": ["₹ cr", "FY24", "FY25", "FY26"], "widths": [40, 20, 20, 20], "hl": 4, "rows": fin_rows,
     "side_cards": [("FY26 revenue growth", sg(growth26, 0)), ("EBITDA margin, FY24 to FY26", f"{pc(margins[2024])} → {pc(margins[2026])}"),
                    ("FY26 diluted EPS (RHP)", f"₹{fin['diluted_eps']['FY2026']:.2f}"), ("Net cash FY26 (RHP)", cr(-FIN("net_debt_rhp", 2026)))]},
    {"type": "kpi", "id": "proceeds", "eyebrow": "Proceeds and ownership", "title": f"The fresh issue repays {pc(pd['debt_repayment_pct_fy26_borrowings'], 0)} of FY26 borrowings",
     "cards": [("Net proceeds", cr(pd["net_proceeds"]), f"after {cr(pd['fresh_expenses'])} of expenses"),
               ("Debt repayment", cr(pd["debt_repayment"]), "company and subsidiary"),
               ("Public float", pc(pd["public_float_post"]), "after the issue"),
               ("Dilution", pc(pd["dilution"]), "fresh shares / post-issue shares")],
     "points": [f"New wiring harness plants {cr(pd['objects']['New wiring harness plants'])}; acquisitions and general corporate purposes {cr(pd['objects']['Acquisitions and general corporate purposes'])}.",
                f"Promoter and group holding {pc(pd['promoter_and_group_pct_pre'])} → {pc(pd['promoter_and_group_pct_post'])}; offer expenses {pc(pd['offer_expenses_pct'])} of the offer."]},
    {"type": "bars", "id": "demand", "eyebrow": "Subscription, final book 12 Aug", "title": f"QIBs bid {fc['QIB (ex-anchor)']:.0f}x their portion; retail bid {fc['Retail']:.0f}x",
     "rows": dem_bars, "note": f"Exchange measure, anchors excluded. Registrar basis: {dm['registrar_by_category']['Total incl. anchor']:.1f}x including anchors, which were {dm['registrar_by_category']['Anchor']:.2f}x covered."},
    {"type": "table", "id": "aftermarket", "eyebrow": "Aftermarket, return from ₹871", "title": f"Most of the gain came in the first month: {sg(am['+30 days']['DHOOTTRANS'])} by +30 days",
     "header": ["Checkpoint", "Dhoot", "Nifty 50", "Nifty Auto", "Dhoot vs Nifty Auto"], "widths": [32, 17, 17, 17, 17], "hl": 2, "rows": after_rows,
     "points": [f"Money left on the table at the listing close: {cr(dm['money_left_on_table'])} ({cr(dm['money_left_fresh'])} fresh issue, {cr(dm['money_left_ofs'])} offer for sale).",
                "Index returns run from the 12-Aug closes."]},
    {"type": "recs", "id": "view", "eyebrow": "Analyst view · judgement, not reported fact", "title": "My band: ₹860–910, priced at ₹910",
     "boxes": [("How I get there", [f"Fundamental range ₹{my['low']['price']:.0f}–{my['high']['price']:.0f}: peer-median EV/EBITDA and P/E less a 15–25% new-issue discount, averaged.",
                                    f"At ₹910: {mx(rb['pe'])} P/E and {mx(rb['ev_ebitda'])} EV/EBITDA, still {pc(-disc_pe, 0)} and {pc(-disc_ev, 0)} below the peer medians.",
                                    f"For the top: {pc(growth26, 0)} revenue growth, net cash, a {pc(pd['public_float_post'])} float and {fc['QIB (ex-anchor)']:.0f}x QIB demand."]),
               ("What it would have changed", [f"About ₹{extra_to_sellers:.0f} cr more to the sellers.",
                                               f"{fresh_shares_910 / 1e6:.1f}m fresh shares instead of {mn(t['fresh_issue_shares'])}; a listing pop of about {pop_910 * 100:.0f}% instead of {dm['listing_gain_pct'] * 100:.0f}%.",
                                               f"Against going higher: margins down from {pc(margins[2024])}, anchors only {dm['registrar_by_category']['Anchor']:.2f}x covered, {cr(pd['objects']['Acquisitions and general corporate purposes'])} of unidentified acquisitions and GCP."])]},
    {"type": "points", "id": "method", "dark": True, "eyebrow": "Methodology", "title": "Rebuilt from SEBI filings and NSE data",
     "points": ["293 sourced figures from 22 SEBI and NSE documents, each with its URL, page and date in data/*.csv.",
                "Python computes every figure; the Excel workbook computes the same figures with live formulas.",
                "Multiples use post-issue shares and FY26 restated figures; peers are the four the RHP names.",
                "The +180-day checkpoint has not happened yet and is left blank.",
                "The analyst view is the only judgement in the case and is labelled as such."]},
]
K.deck(ROOT / "design" / "slides", "Dhoot Transmission IPO - ECM case study", slides, FOOT,
       [("The deal", "cover"), ("Valuation", "valuation"), ("Proceeds and demand", "proceeds"), ("Aftermarket and view", "aftermarket")])

kp = [("Issue size", cr(pd["gross_offer"]), "₹871, top of band"), ("P / E", mx(v["pe"]), f"peer median {mx(ps['pe']['median'])}"),
      ("EV / EBITDA", mx(v["ev_ebitda"]), f"peer median {mx(ps['ev_ebitda']['median'])}"), ("Subscribed", mx(fc["Total"]), f"QIB {fc['QIB (ex-anchor)']:.0f}x"),
      ("+90 days", sg(am["+90 days"]["DHOOTTRANS"]), f"Nifty Auto {sg(am['+90 days']['NIFTY AUTO'])}")]
onepager = {"page_title": "Dhoot Transmission IPO summary", "h": 1220, "board": "Deal one-pager", "eyebrow": "ECM case study · NSE: DHOOTTRANS",
            "title": "Dhoot Transmission IPO: top of the band, then +84% in 90 days",
            "subline": "Priced 12 Aug 2026 · listed 17 Aug 2026 · ₹ crore unless stated · reconstructed from SEBI filings and NSE data",
            "rec_title": "Analyst view (judgement)", "rec_lines": [("Band:", "₹860–910, priced at ₹910"), ("Listing pop:", f"about {pop_910 * 100:.0f}% instead of {dm['listing_gain_pct'] * 100:.0f}%")],
            "kpis": kp,
            "left": [{"title": "Offer structure", "stack": [("Fresh issue", pd["fresh_share_of_offer"] * 100, K.NAVY), ("Offer for sale", pd["ofs_share_of_offer"] * 100, K.BLUE)],
                      "table": (["", "₹ cr"], [["Fresh issue", f"{pd['fresh_gross']:,.1f}"], ["Offer for sale", f"{pd['ofs']:,.1f}"], ["Gross offer", f"{pd['gross_offer']:,.1f}"]]), "total": True},
                     {"title": "Use of net proceeds", "table": (["", "₹ cr"], objects), "total": True}],
            "right": [{"title": "EV / EBITDA vs RHP peers", "bars": [(lab, x, d) for lab, x, d, _ in ev_bars]},
                      {"title": "Aftermarket, return from ₹871", "table": (["Checkpoint", "Dhoot", "Nifty Auto"], [[r[0], r[1], r[3]] for r in after_rows[:3]])}],
            "risks_title": "Subscription by category, final book",
            "risks": [("QIB (ex-anchor)", mx(fc["QIB (ex-anchor)"]), "times the portion"), ("NII", mx(fc["NII"]), "times the portion"),
                      ("Retail", mx(fc["Retail"]), "times the portion"), ("Anchor", f"{dm['registrar_by_category']['Anchor']:.2f}x", "registrar basis")],
            "boxes": [("Sources", "RHP, price band advertisement, anchor report, prospectus, allotment notice, NSE bid book and closes, peers' FY26 XBRL"),
                      ("Judgement", "Only the analyst view is the author's judgement; everything else is reported or computed")],
            "foot": FOOT}
dash = {"page_title": "Dhoot Transmission IPO dashboard concept", "h": 1400, "board": "Deal dashboard concept", "brand": "ECM case · Dhoot Transmission", "tag": "SEBI filings",
        "toggles": ["₹871 issue", "₹829 low"], "toggle_label": "Price point",
        "nav": ["Overview", "Offer terms", "Valuation", "Peers", "Financials", "Proceeds", "Demand", "Aftermarket", "Analyst view"],
        "side_note": ("Sources", "293 figures, 22 documents", "Every figure carries its URL, page and date"),
        "title": "Overview", "subline": "Dhoot Transmission Limited · NSE and BSE · priced 12 August 2026",
        "alert": ("Top of the band, then a strong aftermarket.", f"Listing {sg(dm['listing_gain_pct'])}; {sg(am['+90 days']['DHOOTTRANS'])} at +90 days."),
        "kpis": [("Issue size", f"{pd['gross_offer']:,.0f}", "₹ cr · 46% fresh"), ("Market cap", f"{v['market_cap']:,.0f}", "₹ cr at ₹871"),
                 ("P / E", mx(v["pe"]), f"{pc(-pr['pe'], 0)} below peers"), ("Subscribed", mx(fc["Total"]), "final book"),
                 ("Public float", pc(pd["public_float_post"]), "after the issue"), ("Left on table", f"{dm['money_left_on_table']:,.0f}", "₹ cr at listing close")],
        "chart": {"title": "Return from ₹871 at each checkpoint", "sub": "% · listing day, +30 days and +90 days; +180 days not elapsed",
                  "labels": [c[0] for c in cps], "ticks": ["Listing day", "+30 days", "+90 days"],
                  "series": [("Dhoot", [c[1]["DHOOTTRANS"] * 100 for c in cps], K.BLUE)]},
        "rows": [[{"title": "Valuation vs peer median", "table": (["", "₹871", "Median"], [r[:1] + r[2:4] for r in val_rows[:4]])},
                  {"title": "EV / EBITDA vs RHP peers", "bars": [(lab, x, d) for lab, x, d, _ in ev_bars]}],
                 [{"title": "Subscription, final book", "table": (["Category", "Times"], [[lab, d] for lab, _, d, _ in dem_bars])},
                  {"title": "Aftermarket, return from ₹871", "table": (["Checkpoint", "Dhoot", "Nifty Auto"], [[r[0], r[1], r[3]] for r in after_rows[:3]])}]],
        "foot": FOOT}
K.canvas(ROOT / "design" / "canvas", "Dhoot Transmission IPO - Deal One-Pager and Dashboard Design", onepager, dash)
print("built")
