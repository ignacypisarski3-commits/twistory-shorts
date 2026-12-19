"""After a Short passed make.py and visual review: web copy in media/, status ready, rebuild queue.csv.
Usage: python3 tools/finalize.py <slug>"""
import sys, os, json, subprocess
T = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(T); slug = sys.argv[1]
subprocess.run([sys.executable, f"{T}/publish.py", slug], check=True)
p = f"{ROOT}/videos/{slug}.json"; s = json.load(open(p)); s["status"] = "ready"; json.dump(s, open(p, "w"), indent=1, ensure_ascii=False)
subprocess.run([sys.executable, f"{T}/queue_csv.py"], check=True)
