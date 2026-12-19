"""Estimate how many queued Shorts are still unposted, from queue.csv and the fixed Zapier posting schedule.
Prints how many new videos this run should make (0 if the buffer is full)."""
import os, json, csv, datetime
from zoneinfo import ZoneInfo
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = json.load(open(f"{ROOT}/config.json"))
queued = sum(1 for _ in csv.reader(open(f"{ROOT}/queue.csv", encoding="utf-8")))
now = datetime.datetime.now(ZoneInfo("Europe/Warsaw"))
days = (now.date() - datetime.date(2026, 12, 20)).days
posted = c["posted_before_2026_12_20"] + max(0, days) * c["posts_per_day"]
posted += (now.hour >= 17) + (now.hour >= 23)          # today's slots already passed
unposted = max(0, queued - posted)
make = 0 if unposted >= c["min_unposted_buffer"] else min(c["max_new_per_run"], c["min_unposted_buffer"] + 2 - unposted)
print(json.dumps({"queued_total": queued, "estimated_posted": posted, "estimated_unposted": unposted, "make_now": make}))
