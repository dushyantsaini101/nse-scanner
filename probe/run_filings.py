import os, sys
from datetime import date, timedelta
os.environ.setdefault("OUT_DIR", "site")
sys.path.insert(0, ".")
import nse_scanner as n
d = date.today()
while d.weekday() >= 5:
    d -= timedelta(days=1)
out = n.load_nse_filings(d)
print("TOTAL", len(out))
from collections import Counter
print(Counter((x[2], x[3]) for x in out).most_common())
