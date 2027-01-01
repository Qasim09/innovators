"""Save a copy of the live inventory to data/stock.js, for when the page cannot reach the sheet.
   python stock.py <inventory.csv>     Keeps only the columns the page shows. The sheet also has staff notes and names: never copy those."""
import csv, io, json, re, sys, datetime, pathlib
KEEP = ['Unit #', 'Final Area(SFT)', 'Disc 1', 'Disc 2', 'Rate', 'Total Price', 'Status']
rows = list(csv.reader(open(sys.argv[1], encoding='utf-8-sig'))); norm = lambda s: re.sub(r'\s', '', s).lower()
at = [[norm(h) for h in rows[0]].index(norm(k)) for k in KEEP]; out = io.StringIO(); w = csv.writer(out, lineterminator='\n'); w.writerow(KEEP); n = 0
for r in rows[1:]:
    if r[at[0]].strip(): w.writerow([r[i].strip().rstrip('.').replace(',', '') if k in ('Rate', 'Total Price', 'Final Area(SFT)') else r[i].strip() for i, k in zip(at, KEEP)]); n += 1
now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
pathlib.Path(__file__).parent.parent.joinpath('data/stock.js').write_text('window.SOUK_STOCK=' + json.dumps({'at': now, 'csv': out.getvalue()}) + ';\n', encoding='utf-8'); print(n, 'units')
