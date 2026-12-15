"""Post-primary diagnostic: longer restricted-composition search for three
same formal encodings that timed out, not statement-only scoring."""
from run import run, ROOT
import concurrent.futures
cases=[('exposed','C5'),('exposed','N6'),('fresh','N4')]
jobs=[('long_'+co,c,'search',60,ROOT/'cases'/'archived'/co/(c+'.py')) for co,c in cases]
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as p:
 for r in p.map(run,jobs):print(r,flush=True)
