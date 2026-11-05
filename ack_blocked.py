#!/usr/bin/env python3
"""Acknowledge every current CupBot block so the 2-minute repeat stops.

Owner rule 2026-11-05: the block report repeats every 2 minutes until the cause is
FIXED or ACKNOWLEDGED. Fixing happens on the broker side (money lands) or by letting a
position exit (budget headroom returns); acknowledging is this file — a plain timestamp
the bot compares against when each block started. Deterministic, no model involved.

    python3 ack_blocked.py
"""
import os
import time
from datetime import datetime, timezone, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
IST = timezone(timedelta(hours=5, minutes=30))

with open(os.path.join(HERE, "blocked_ack.txt"), "w") as f:
    f.write(repr(time.time()))

print(f"acknowledged at {datetime.now(IST):%Y-%m-%d %H:%M:%S} IST — "
      f"repeats stop for anything already blocked")
