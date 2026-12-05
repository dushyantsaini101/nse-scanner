import json, time, collections, requests
from datetime import date, timedelta
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
s = requests.Session(); s.headers.update({"User-Agent": UA, "Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9", "Referer": "https://www.nseindia.com/companies-listing/corporate-filings-announcements"})
s.get("https://www.nseindia.com/", timeout=20)
td = date.today(); fd = td - timedelta(days=4)
for index in ("equities", "sme"):
    url = f"https://www.nseindia.com/api/corporate-announcements?index={index}&from_date={fd:%d-%m-%Y}&to_date={td:%d-%m-%Y}"
    for i in range(3):
        r = s.get(url, timeout=40)
        print(index, "status", r.status_code, "bytes", len(r.content))
        if r.status_code == 200: break
        s.get("https://www.nseindia.com/", timeout=20); time.sleep(2)
    try:
        rows = r.json()
    except Exception as e:
        print("json err", e, r.text[:200]); continue
    if isinstance(rows, dict): print("dict keys", list(rows)[:10]); rows = rows.get("data") or []
    print(index, "rows", len(rows))
    if rows: print(json.dumps(rows[0])[:900])
    c = collections.Counter(x.get("desc", "") for x in rows)
    print(index, "top desc", c.most_common(40))
