"""Build data/scan.json for the Meri Watchlist app (Claude artifact).

Usage:  python3 build_scan.py [OUTPUT_PATH]      (default: scan.json)

Reads data/scan_full.csv and data/fixed_lists.json from this repo.
Row layout (index: field). 0-23 must never change order - the app reads by index.
 0 sym  1 exch  2 name  3 segment  4 sector  5 close  6 1D  7 1W  8 1M  9 3M
10 6M  11 1Y  12 52W high  13 from 52WH %  14 darvas  15 momentum  16 mcap cr
17 cap class  18 value traded cr  19 2D  20 3D  21 new52WH flag  22 series
23 IPO listing date
Added 1 Dec 2026 for the Scanner tab (appended, so older app versions still work):
24 avg value traded 20D (cr)  25 volume x 50-day avg  26 IPO base breakout (0/1)
27 Darvas box top  28 fixed lists, space separated codes (n50 n500 fo msh)
Added 1 Dec 2026 for PEAD (NSE stocks only; blank when no result date):
29 last result date  30 result reaction %  31 result volume x 50D  32 sessions since result
33 % move after the reaction  34 still above the reaction low (0/1)  35 next result date
Added 5 Dec 2026: top-level "filings" = data/filings.json (NSE announcements, rule-based category, no AI):
 [time 'YYYY-MM-DD HH:MM', symbol, 'N' mainboard | 'S' SME, category, NSE subject, short text, pdf url]
"""
import csv
import json
import os
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'scan.json'
LIST_CODES = ('n50', 'n500', 'fo', 'msh')


def num(x):
    if x in ('', None):
        return None
    try:
        return float(x)
    except ValueError:
        return x


def main():
    fl = json.load(open(os.path.join(HERE, 'data', 'fixed_lists.json'), encoding='utf-8'))
    ipo_dates, lists = fl['ipo_dates'], fl['lists']
    rows = []
    with open(os.path.join(HERE, 'data', 'scan_full.csv'), encoding='utf-8') as f:
        for r in csv.DictReader(f):
            key = ('N_' + r['Symbol']) if r['Exchange'] == 'NSE' else ('B_' + r['BSE_Code'])
            rows.append([
                r['Symbol'], r['Exchange'], r['Name'].title(), r['Segment'], r['Sector'], num(r['Close']),
                num(r['Chg_1D']), num(r['Chg_1W']), num(r['Chg_1M']), num(r['Chg_3M']), num(r['Chg_6M']), num(r['Chg_1Y']),
                num(r['High_52W']), num(r['From_52WH_pct']), r['Darvas_Status'], num(r['Momentum_Score']),
                num(r['Market_Cap_Cr']), r['Cap_Class'], num(r['Value_Cr']), num(r['Chg_2D']), num(r['Chg_3D']),
                1 if r['New_52W_High'] == 'True' else 0, r['Series'],
                ipo_dates.get(key, '') if key in lists['ipo'] else '',
                # --- added for the Scanner tab ---
                num(r['Avg_Value_20D_Cr']), num(r['Vol_x_50d']), 1 if r['IPO_Breakout'] == 'True' else 0,
                num(r['Box_Top']), ' '.join(c for c in LIST_CODES if key in lists.get(c, {})),
                # --- PEAD (columns may be missing in older CSVs) ---
                r.get('Result_Date') or '', num(r.get('Result_React_pct')), num(r.get('Result_Vol_x')),
                num(r.get('Result_Sessions')), num(r.get('Result_Drift_pct')),
                1 if r.get('Result_Hold') == 'True' else 0, r.get('Next_Result_Date') or '',
            ])
    asof = datetime.strptime(fl['date'], '%Y-%m-%d').strftime('%d %b %Y')
    filings = []
    fp = os.path.join(HERE, 'data', 'filings.json')
    if os.path.exists(fp):
        try:
            filings = [x[:7] for x in json.load(open(fp, encoding='utf-8'))]
        except ValueError:
            filings = []
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump({'asof': asof, 'rows': rows, 'filings': filings}, f, ensure_ascii=False, separators=(',', ':'))
    print(f'scan.json: {len(rows)} rows, {len(filings)} filings, asof {asof} -> {OUT}')


if __name__ == '__main__':
    main()
