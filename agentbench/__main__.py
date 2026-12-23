import argparse,json
from pathlib import Path
from .core import run_suite

def main():
    p=argparse.ArgumentParser(); p.add_argument('--provider',choices=['rules','gemini'],default='rules'); p.add_argument('--version',choices=['v1','v2'],default='v2'); p.add_argument('--limit',type=int); p.add_argument('--dataset'); p.add_argument('--out'); p.add_argument('--gate',type=float); a=p.parse_args()
    if a.limit is not None and a.limit<1: p.error('limit must be positive')
    try: r=run_suite(a.provider,a.version,a.limit,a.dataset)
    except ValueError as e: p.error(str(e))
    print(json.dumps({'id':r['id'],**r['summary']},indent=2))
    if a.out: Path(a.out).write_text(json.dumps(r,indent=2),encoding='utf-8')
    if a.gate is not None and (r['summary']['pass_rate']<a.gate or r['summary']['critical_failures']): raise SystemExit(1)
if __name__=='__main__': main()
