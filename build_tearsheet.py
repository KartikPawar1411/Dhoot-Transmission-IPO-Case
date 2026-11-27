"""Build output/Dhoot_IPO_Tearsheet.pdf: a one-page deal tearsheet from output/results.json.

Every number comes from results.json (run `python src/ipo_case.py` first) or, for a few
inputs it does not carry, from data/*.csv via src/ipo_case.py. The only judgement on the page
is the boxed, labelled "Analyst view"; everything else is reported or computed.
Amounts are INR crore unless stated (1 crore = 10 million). Prices are INR per share.
"""
import json
import sys
from datetime import date
from pathlib import Path

from reportlab.graphics.charts.barcharts import HorizontalBarChart, VerticalBarChart
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
import ipo_case as m  # noqa: E402

R = json.loads((ROOT / "output" / "results.json").read_text(encoding="utf-8"))
OUT = ROOT / "output" / "Dhoot_IPO_Tearsheet.pdf"

# Deck palette (build_deck.js THEME): copper, slate, steel, sand, green, red.
NAVY, COPPER, SLATE, STEEL, SAND, GREEN, RED, LIGHT = (colors.HexColor(h) for h in (
    "#22313F", "#B8642E", "#7A8B99", "#3D5A73", "#D9A47E", "#4E7D5B", "#A23B2A", "#EEF1F4"))
INK, GREY, RULE = colors.HexColor("#1E2730"), colors.HexColor("#5A6578"), colors.HexColor("#D9DEE3")

t, fin, vc, v = R["terms"], R["financials"], R["valuation"], R["valuation"]["final_price"]
pm, ps, pr, pd, dm, am, mr = R["peers"], R["peer_summary"], R["premium"], R["proceeds"], R["demand"], R["aftermarket"], R["my_range"]
rb = mr["recommended_band"]
PEERS = {"MSUMI": "Motherson Wiring", "MINDACORP": "Minda Corp", "UNOMINDA": "Uno Minda", "SONACOMS": "Sona BLW"}
LATEST = "Latest (+87 days)"


def cr(x, d=0):
    return f"INR {x:,.{d}f} cr"


def inr(x, d=0):
    return f"INR {x:,.{d}f}"


mx = lambda x: f"{x:.1f}x"  # noqa: E731
mx2 = lambda x: f"{x:.2f}x"  # noqa: E731
pc = lambda x, d=1: f"{x * 100:+,.{d}f}%"  # noqa: E731
pp = lambda x, d=1: f"{x * 100:,.{d}f}%"  # noqa: E731
mn = lambda x: f"{x / 1e6:,.2f}m"  # noqa: E731
dt = lambda s: date.fromisoformat(s).strftime("%d-%b-%Y")  # noqa: E731
dd = lambda s: date.fromisoformat(s).strftime("%d-%b")  # noqa: E731

base = ParagraphStyle("b", fontName="Helvetica", fontSize=7.6, leading=9.3, textColor=INK)
small = ParagraphStyle("s", parent=base, fontSize=6.3, leading=7.6, textColor=GREY)
head = ParagraphStyle("h", parent=base, fontName="Helvetica-Bold", fontSize=8.6, leading=10.4, textColor=NAVY, spaceAfter=2)
W, H = landscape(letter)
M = 0.4 * inch
GAP = 0.22 * inch
COLW = (W - 2 * M - 2 * GAP) / 3


def kv(rows, w0=1.0 * inch, width=COLW):
    tbl = Table([[Paragraph(f"<b>{a}</b>", base), Paragraph(b, base)] for a, b in rows], colWidths=[w0, width - w0])
    tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE),
                             ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                             ("TOPPADDING", (0, 0), (-1, -1), 1.4), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.4)]))
    return tbl


def grid(rows, widths, shade_col=None, extra=()):
    data = [[Paragraph(f"<b>{c}</b>" if i == 0 or j == 0 else c, base) for j, c in enumerate(r)] for i, r in enumerate(rows)]
    tbl = Table(data, colWidths=widths)
    st = [("BACKGROUND", (0, 0), (-1, 0), LIGHT), ("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE),
          ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
          ("TOPPADDING", (0, 0), (-1, -1), 1.3), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.3)]
    if shade_col is not None:
        st.append(("BACKGROUND", (shade_col, 1), (shade_col, -1), colors.HexColor("#F6EBE2")))
    tbl.setStyle(TableStyle(st + list(extra)))
    return tbl


def title(d, text, height):
    d.add(String(0, height - 10, text, fontName="Helvetica-Bold", fontSize=7.6, fillColor=NAVY))


def bar_h(labels, values, fills, text, width, height, fmt="%.1fx", left=92):
    d = Drawing(width, height)
    c = HorizontalBarChart()
    c.x, c.y, c.width, c.height = left, 4, width - left - 30, height - 20
    c.data = [values]
    c.categoryAxis.categoryNames = labels
    c.categoryAxis.labels.fontName, c.categoryAxis.labels.fontSize = "Helvetica", 6.6
    c.categoryAxis.reverseDirection = 1
    c.categoryAxis.strokeColor = colors.HexColor("#BFC6D0")
    c.valueAxis.visible = 0
    c.valueAxis.valueMin, c.valueAxis.valueMax = 0, max(values) * 1.12
    c.barLabelFormat, c.barLabels.fontSize, c.barLabels.fontName = fmt, 6.6, "Helvetica"
    c.barLabels.boxAnchor, c.barLabels.dx = "w", 2
    c.bars.strokeColor = None
    c.barSpacing = 1
    for i, f in enumerate(fills):
        c.bars[(0, i)].fillColor = f
    title(d, text, height)
    return d, c


def demand_chart(width, height=1.32 * inch):
    cats = [("QIB (ex-anchor)", "QIB (ex-anchor)"), ("NII >10 lakh", "NII > INR 10 lakh"), ("NII 2-10 lakh", "NII INR 2-10 lakh"),
            ("Retail", "Retail"), ("Employee", "Employee"), ("Total", "Total book")]
    fc = dm["final_by_category"]
    d, _ = bar_h([lab for _, lab in cats], [fc[k] for k, _ in cats], [COPPER, STEEL, STEEL, SLATE, SLATE, NAVY],
                 "Demand by category: times subscribed, final book (12-Aug)", width, height)
    d.add(_)
    return d


def anchor_chart(width, height=0.95 * inch):
    cats = [("anchor_mf_shares", "Mutual funds"), ("anchor_fpi_shares", "Foreign portfolio"), ("anchor_insurance_shares", "Insurance"),
            ("anchor_aif_shares", "AIFs"), ("anchor_nbfc_shares", "NBFCs")]
    vals = [t[k] / t["anchor_shares"] * 100 for k, _ in cats]
    d, c = bar_h([lab for _, lab in cats], vals, [COPPER, STEEL, SLATE, SLATE, SLATE],
                 f"Anchor book by investor type, % of {mn(t['anchor_shares'])} shares", width, height, fmt="%.1f%%")
    d.add(c)
    return d


def ev_ebitda_chart(width, height=1.18 * inch):
    order = sorted(PEERS, key=lambda k: pm[k]["ev_ebitda"])
    vals = [v["ev_ebitda"]] + [pm[k]["ev_ebitda"] for k in order]
    d, c = bar_h([f"Dhoot @ INR {v['price']:.0f}"] + [PEERS[k] for k in order], vals, [COPPER] + [SLATE] * 4,
                 f"FY26 EV/EBITDA vs RHP peers (dashed = peer median {mx(ps['ev_ebitda']['median'])})", width, height)
    x = c.x + c.width * ps["ev_ebitda"]["median"] / c.valueAxis.valueMax
    d.add(Line(x, c.y, x, c.y + c.height, strokeColor=RED, strokeWidth=0.6, strokeDashArray=[2, 2]))
    d.add(c)
    return d


def aftermarket_chart(width, height=1.45 * inch):
    cps = [("Listing day", "Listing day"), ("+30 days", "+30 days"), (LATEST, f"{dd(am[LATEST]['date'])} (+87d)")]
    series = [("DHOOTTRANS", "Dhoot", COPPER), ("NIFTY 50", "Nifty 50", SLATE), ("NIFTY AUTO", "Nifty Auto", STEEL)]
    vals = [[am[k][s] * 100 for k, _ in cps] for s, _, _ in series]
    lo = min(min(r) for r in vals)
    hi = max(max(r) for r in vals)
    d = Drawing(width, height)
    c = VerticalBarChart()
    c.x, c.y, c.width, c.height = 6, 16, width - 12, height - 42
    c.data = vals
    c.categoryAxis.categoryNames = [lab for _, lab in cps]
    c.categoryAxis.labels.fontName, c.categoryAxis.labels.fontSize = "Helvetica", 6.4
    c.categoryAxis.labels.dy = -2
    c.categoryAxis.visibleAxis = 0
    c.categoryAxis.visibleTicks = 0
    c.categoryAxis.labelAxisMode = "low"
    c.valueAxis.visible = 0
    c.valueAxis.valueMin, c.valueAxis.valueMax = lo * 2.8, hi * 1.15
    c.barLabelFormat, c.barLabels.fontSize, c.barLabels.fontName = "%+.1f%%", 5.8, "Helvetica"
    c.barLabels.nudge = 5
    c.bars.strokeColor = None
    c.groupSpacing, c.barSpacing = 10, 1
    for i, (_, _, f) in enumerate(series):
        c.bars[i].fillColor = f
    d.add(c)
    y0 = c.y + c.height * (0 - c.valueAxis.valueMin) / (c.valueAxis.valueMax - c.valueAxis.valueMin)
    d.add(Line(c.x, y0, c.x + c.width, y0, strokeColor=colors.HexColor("#BFC6D0"), strokeWidth=0.5))
    title(d, "Return from INR 871 issue price vs indices (from 12-Aug closes)", height)
    x = 0
    for _, lab, f in series:
        d.add(Rect(x, height - 21, 6, 6, fillColor=f, strokeColor=None))
        d.add(String(x + 8, height - 20, lab, fontName="Helvetica", fontSize=6.4, fillColor=INK))
        x += 12 + len(lab) * 3.4
    return d


def financials_chart(width, height=1.5 * inch):
    fys = ["FY2024", "FY2025", "FY2026"]
    rev, ebitda = fin["revenue_from_operations"], fin["ebitda"]
    vals = [[rev[y] / m.CR for y in fys], [ebitda[y] / m.CR for y in fys]]
    d = Drawing(width, height)
    c = VerticalBarChart()
    c.x, c.y, c.width, c.height = 6, 22, width - 12, height - 50
    c.data = vals
    c.categoryAxis.categoryNames = [f"{y[:2]}{y[-2:]}: margin {pp(ebitda[y] / rev[y])}" for y in fys]
    c.categoryAxis.labels.fontName, c.categoryAxis.labels.fontSize = "Helvetica", 6.4
    c.categoryAxis.labels.dy = -2
    c.categoryAxis.strokeColor = colors.HexColor("#BFC6D0")
    c.valueAxis.visible = 0
    c.valueAxis.valueMin, c.valueAxis.valueMax = 0, max(vals[0]) * 1.15
    c.barLabelFormat, c.barLabels.fontSize, c.barLabels.fontName = "%.0f", 6.4, "Helvetica"
    c.barLabels.nudge = 5
    c.bars.strokeColor = None
    c.groupSpacing, c.barSpacing = 14, 1
    c.bars[0].fillColor, c.bars[1].fillColor = STEEL, COPPER
    d.add(c)
    title(d, f"Restated revenue and EBITDA, INR cr (FY26 revenue {pc(rev['FY2026'] / rev['FY2025'] - 1, 0)} y/y)", height)
    x = 0
    for lab, f in (("Revenue from operations", STEEL), ("EBITDA (RHP definition)", COPPER)):
        d.add(Rect(x, height - 21, 6, 6, fillColor=f, strokeColor=None))
        d.add(String(x + 8, height - 20, lab, fontName="Helvetica", fontSize=6.4, fillColor=INK))
        x += 14 + len(lab) * 3.3
    return d


def header_band(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, H - 0.78 * inch, W, 0.78 * inch, stroke=0, fill=1)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 17)
    canvas.drawString(M, H - 0.42 * inch, "Dhoot Transmission  |  IPO tearsheet")
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(SAND)
    canvas.drawString(M, H - 0.62 * inch, f"NSE: {t['nse_symbol']}  |  {cr(pd['gross_offer'])} offer  |  priced at {inr(t['final_issue_price'])}, top of the "
                      f"{inr(t['price_band_low'])}-{t['price_band_high']:.0f} band  |  listed {dt(t['date_listing'])}  |  data to {dt(am[LATEST]['date'])}")
    stats = [(cr(v["market_cap"]), "post-issue market cap"), (mx(dm["final_by_category"]["Total"]), "subscribed"),
             (pc(dm["listing_gain_pct"]), "listing-day close")]
    x = W - M
    for big, lab in reversed(stats):
        canvas.setFont("Helvetica-Bold", 15)
        canvas.setFillColor(colors.white)
        wbig = max(canvas.stringWidth(big, "Helvetica-Bold", 15), canvas.stringWidth(lab, "Helvetica", 7))
        canvas.drawRightString(x, H - 0.42 * inch, big)
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(SAND)
        canvas.drawRightString(x, H - 0.6 * inch, lab)
        x -= wbig + 0.3 * inch
    canvas.setFont("Helvetica", 6.2)
    canvas.setFillColor(GREY)
    canvas.drawString(M, 0.28 * inch, f"Sources: RHP (SEBI, {dt(t['date_rhp'])}), price band advertisement ({dt(t['date_price_band_announcement'])}), "
                      f"anchor report ({dt(t['date_anchor_bidding'])}), Prospectus ({dt(t['date_prospectus'])}), allotment notice, NSE bid book and closes, "
                      "peers' FY26 XBRL. Every figure with URL, page and date: data/*.csv, docs/sources.md.")
    canvas.drawString(M, 0.17 * inch, "INR crore unless stated (1 crore = 10 million). Multiples use post-issue shares and FY26 restated figures; peers at NSE closes on "
                      f"{dt(t['date_price_band_announcement'])}. The boxed Analyst view is the author's judgement; everything else is reported or computed.")
    canvas.restoreState()


def col1():
    sellers = (f"BC Asia Investments XV (Bain Capital) {mn(t['ofs_shares_bc_asia_xv'])} shares at WACA {inr(t['waca_bc_asia_xv'], 2)}; "
               f"Mangalam Capital {mn(t['ofs_shares_mangalam_capital'])} at WACA {inr(t['waca_mangalam_capital'], 2)}")
    out = [Paragraph("Offer terms", head), kv([
        ("Band / price", f"{inr(t['price_band_low'])}-{t['price_band_high']:.0f} / <b>{inr(t['final_issue_price'])}</b> (top); "
                         f"employee discount {inr(t['employee_discount'])}; lot {t['lot_size']:.0f} shares"),
        ("Offer size", f"<b>{cr(pd['gross_offer'], 2)}</b>: {mn(t['total_offer_shares'])} shares"),
        ("Fresh issue", f"{cr(pd['fresh_gross'], 2)} ({pp(pd['fresh_share_of_offer'])}), {mn(t['fresh_issue_shares'])} shares; "
                        f"net proceeds {cr(pd['net_proceeds'], 1)}"),
        ("Offer for sale", f"{cr(pd['ofs'], 2)} ({pp(pd['ofs_share_of_offer'])}), {mn(t['ofs_shares'])} shares"),
        ("Sellers", sellers),
        ("Anchor book", f"{cr(t['anchor_amount'] / m.CR, 1)} to {t['anchor_investor_count']:.0f} investors on {dd(t['date_anchor_bidding'])}; "
                        f"{pp(dm['anchor_share_of_qib'])} of the QIB portion, {pp(dm['anchor_mf_share'], 0)} domestic mutual funds"),
        ("Use of proceeds", f"Repay debt {cr(pd['debt_repayment'], 1)} ({pp(pd['debt_repayment_pct_fy26_borrowings'], 0)} of FY26 borrowings); "
                            f"new plants {cr(pd['objects']['New wiring harness plants'], 0)}; acquisitions and GCP {cr(pd['objects']['Acquisitions and general corporate purposes'], 1)}"),
        ("Ownership", f"Promoter and group {pp(pd['promoter_and_group_pct_pre'])} to {pp(pd['promoter_and_group_pct_post'])}; "
                      f"public float {pp(pd['public_float_post'])}; dilution {pp(pd['dilution'])}"),
        ("Expenses", f"{pp(pd['offer_expenses_pct'], 2)} of the offer ({cr(t['total_offer_expenses'] / m.CR, 1)})"),
        ("BRLMs", t["brlms"].replace(" (India)", "").replace(";", ",")),
    ], w0=0.82 * inch)]
    out += [Spacer(1, 4), Paragraph("Timeline (2026)", head), kv([
        (dd(t["date_rhp"]), "RHP filed with SEBI"),
        (dd(t["date_price_band_announcement"]), f"Price band {inr(t['price_band_low'])}-{t['price_band_high']:.0f} announced; peers priced at this close"),
        (dd(t["date_anchor_bidding"]), f"Anchor book: {cr(t['anchor_amount'] / m.CR, 1)} allocated"),
        (f"{dd(t['date_bid_open'])} to {dd(t['date_bid_close'])}", f"Bidding; book closes {mx(dm['final_by_category']['Total'])} subscribed"),
        (dd(t["date_allotment"]), "Basis of allotment; Prospectus filed"),
        (dd(t["date_listing"]), f"Listing on NSE/BSE: close {inr(dm['listing_close'], 2)} ({pc(dm['listing_gain_pct'])})"),
    ], w0=0.82 * inch)]
    out += [Spacer(1, 6), financials_chart(COLW)]
    return out


def col2():
    cases = [("lower_band", f"Band low<br/>{inr(vc['lower_band']['price'])}"), ("final_price", f"Issue<br/>{inr(v['price'])}")]
    rows = [["FY26 basis"] + [lab for _, lab in cases] + ["Peer<br/>median", "Issue vs<br/>median"]]
    rows.append(["Market cap (cr)"] + [f"{vc[k]['market_cap']:,.0f}" for k, _ in cases] + ["", ""])
    rows.append(["EV (cr)"] + [f"{vc[k]['ev']:,.0f}" for k, _ in cases] + ["", ""])
    for key, lab in (("pe", "P/E"), ("ev_ebitda", "EV/EBITDA"), ("ev_sales", "EV/Sales"), ("pb", "P/B (post-money)")):
        rows.append([lab] + [mx(vc[k][key]) for k, _ in cases] + [mx(ps[key]["median"]), pc(pr[key])])
    w0 = 1.12 * inch
    out = [Paragraph("Valuation vs the four RHP peers", head), grid(rows, [w0] + [(COLW - w0) / 4] * 4, shade_col=2)]
    out.append(Paragraph(f"RHP headline P/E is {mx(v['pe_rhp_basis'])}: price / FY26 diluted EPS on pre-issue weighted shares. On the "
                         f"{t['post_issue_shares'] / 1e6:,.1f}m post-issue shares an investor buys into, it is {mx(v['pe'])}. "
                         f"Post-issue net cash {cr(-v['net_debt_post'])}.", small))
    out += [Spacer(1, 3), ev_ebitda_chart(COLW)]
    w0 = 1.08 * inch
    prow = [["Peer", "Mkt cap (cr)", "P/E", "EV/<br/>EBITDA", "EV/<br/>Sales", "EBITDA<br/>margin"]]
    prow.append([f"Dhoot @ {v['price']:.0f}", f"{v['market_cap']:,.0f}", mx(v["pe"]), mx(v["ev_ebitda"]), mx(v["ev_sales"]),
                 pp(fin["ebitda"]["FY2026"] / fin["revenue_from_operations"]["FY2026"])])
    for k in PEERS:
        prow.append([PEERS[k], f"{pm[k]['market_cap']:,.0f}", mx(pm[k]["pe"]), mx(pm[k]["ev_ebitda"]), mx(pm[k]["ev_sales"]), pp(pm[k]["ebitda_margin"])])
    out += [Spacer(1, 2), grid(prow, [x * inch for x in (0.98, 0.5, 0.4, 0.47, 0.42)] + [COLW - 2.77 * inch])]
    out.append(Paragraph("Peers at NSE closes on the band date; FY26 reported results. Sona BLW is the outlier on every multiple.", small))
    out += [Spacer(1, 6), analyst_box()]
    return out


def analyst_box():
    lo, hi = rb["low"], rb["high"]
    body = [
        Paragraph("ANALYST VIEW <font size=7 color='#5A6578'>the author's judgement, not reported fact</font>",
                  ParagraphStyle("ah", parent=head, textColor=COPPER, spaceAfter=1)),
        Paragraph(f"<b>Recommended band {inr(lo['price'])}-{hi['price']:.0f}, priced at {inr(hi['price'])}.</b> "
                  f"Fundamental range {inr(mr['low']['price'])}-{mr['high']['price']:.0f}: peer-median EV/EBITDA and P/E less a "
                  f"{pp(mr['high']['discount'], 0)}-{pp(mr['low']['discount'], 0)} new-issue discount, the two methods averaged.", base),
        Paragraph(f"At {inr(hi['price'])}: {mx(hi['pe'])} P/E and {mx(hi['ev_ebitda'])} EV/EBITDA, still "
                  f"{pp(1 - hi['pe'] / ps['pe']['median'], 0)} and {pp(1 - hi['ev_ebitda'] / ps['ev_ebitda']['median'], 0)} below the peer medians. "
                  f"Sellers get {cr((hi['price'] - t['final_issue_price']) * t['ofs_shares'] / 1e7)} more; the company issues "
                  f"{mn(hi['post_shares'] - t['pre_issue_shares'])} fresh shares, not {mn(t['fresh_issue_shares'])}; "
                  f"the listing pop falls from {pp(dm['listing_gain_pct'], 0)} to {pp(dm['listing_close'] / hi['price'] - 1, 0)}.", base),
        Paragraph(f"For: {pc(fin['revenue_from_operations']['FY2026'] / fin['revenue_from_operations']['FY2025'] - 1, 0)} revenue growth, net cash, a "
                  f"{pp(pd['public_float_post'], 0)} float, {mx(dm['final_by_category']['QIB (ex-anchor)'])} QIB demand. "
                  f"Against: falling margins, anchors only {mx2(dm['registrar_by_category']['Anchor'])} covered, and "
                  f"{cr(pd['objects']['Acquisitions and general corporate purposes'])} of unidentified acquisitions and GCP.", small),
    ]
    tbl = Table([[b] for b in body], colWidths=[COLW])
    tbl.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FBF3EC")), ("BOX", (0, 0), (-1, -1), 1.0, COPPER),
                             ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                             ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
                             ("TOPPADDING", (0, 0), (0, 0), 4), ("BOTTOMPADDING", (0, -1), (0, -1), 4)]))
    return tbl


def col3():
    reg = dm["registrar_by_category"]
    out = [demand_chart(COLW)]
    out.append(Paragraph(f"Exchange measure (anchors excluded). Registrar, before rejections and including anchors: {mx(reg['Total incl. anchor'])} overall, "
                         f"anchors {mx2(reg['Anchor'])}.", small))
    out += [Spacer(1, 3), anchor_chart(COLW)]
    out += [Spacer(1, 4), Paragraph("Money left on the table", head), kv([
        ("Listing gain", f"{inr(dm['listing_close'], 2)} close vs {inr(t['final_issue_price'])}: {inr(dm['listing_gain_per_share'], 2)} a share ({pc(dm['listing_gain_pct'])})"),
        ("Total", f"<b>{cr(dm['money_left_on_table'])}</b> on {mn(t['total_offer_shares'])} offer shares: "
                  f"{cr(dm['money_left_fresh'])} the company's (fresh), {cr(dm['money_left_ofs'])} the sellers' (OFS)"),
    ], w0=0.72 * inch)]
    out += [Spacer(1, 4), aftermarket_chart(COLW)]
    rows = [["Checkpoint", "Dhoot", "Nifty 50", "Nifty Auto"]]
    for k, lab in (("Listing day", f"Listing ({dd(am['Listing day']['date'])})"), ("+30 days", f"+30d ({dd(am['+30 days']['date'])})"),
                   (LATEST, f"Latest ({dd(am[LATEST]['date'])}, +87d)")):
        rows.append([lab, pc(am[k]["DHOOTTRANS"]), pc(am[k]["NIFTY 50"]), pc(am[k]["NIFTY AUTO"])])
    tgt = {r["label"]: r["target_date"] for r in m.read("post_listing.csv")}
    rows.append(["+90d / +180d", f"Not elapsed at the data date (targets {dt(tgt['+90 days'])}, {dt(tgt['+180 days'])})", "", ""])
    w0 = 1.2 * inch
    out += [grid(rows, [w0] + [(COLW - w0) / 3] * 3, extra=[("SPAN", (1, -1), (3, -1))])]
    return out


doc = SimpleDocTemplate(str(OUT), pagesize=landscape(letter), leftMargin=M, rightMargin=M, topMargin=0.92 * inch, bottomMargin=0.42 * inch,
                        title="Dhoot Transmission IPO tearsheet", author="ECM case study", subject="IPO tearsheet with a labelled analyst view")
layout = Table([[col1(), col2(), col3()]], colWidths=[COLW, COLW, COLW])
layout.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                            ("LEFTPADDING", (1, 0), (2, 0), GAP)]))
doc.build([layout], onFirstPage=header_band)
print(f"wrote {OUT}")
