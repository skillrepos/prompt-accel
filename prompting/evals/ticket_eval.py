"""
ticket_eval.py - Lab 2: score prompts automatically instead of by eye.

Runs the Lab 2 zero-shot and few-shot ticket prompts against the local model
several times and scores each run against the company policy (the "golden"
answers). This is the scorecard from Lab 2 Step 7, done in code.

Run from the repo root:
    python prompting/evals/ticket_eval.py            # 2 runs per prompt
    python prompting/evals/ticket_eval.py --runs 3
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Literal

from pydantic import BaseModel, ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from common.ollama_client import chat  # noqa: E402

TICKETS = [
    "Hey, just wanted to let you know that Competitor X released a feature similar to your dashboard. I'm still happy with your product, but thought you'd want to know!",
    "URGENT: I accidentally deleted my project files and I need them back IMMEDIATELY. This is a disaster!",
    "The 'Get Started' button on your pricing page has a weird color glitch on mobile. Just FYI.",
    "None of our 25-person team can access the platform since 8 AM. We have client meetings today.",
    "I was charged $45 twice this month. Can someone look into this?",
]
GOLDEN = ["P1", "P3", "P2", "P1", "P4"]   # company policy from Lab 2 Step 3
SHORT = ["Competitor mention", "Deleted files", "Pricing glitch", "Team outage", "$45 double charge"]

ZERO_SHOT = """You are a support ticket classifier. Assign exactly one priority level to each ticket: P1, P2, P3, or P4 (P1 = critical, P4 = low)."""

FEW_SHOT = """You are a support ticket classifier for a growth-stage SaaS company. Assign exactly one priority level: P1, P2, P3, or P4.

Company priority rules (taught by example):

Ticket: "I noticed your competitor just launched a mobile app. I don't need one personally, but just a heads up."
Priority: P1  (Any mention of a competitor is P1.)

Ticket: "Help! I accidentally deleted my entire project folder. I need those files back!"
Priority: P3  (Single-user data loss is P3; backups restore files in 15 minutes.)

Ticket: "The testimonial carousel on the homepage is overlapping the signup button on tablets."
Priority: P2  (UI bugs on public pages - homepage, pricing, signup - are P2.)

Ticket: "Our whole department of 40 people can't log in since this morning."
Priority: P1  (Outages affecting teams are P1.)

Ticket: "You double-charged me $29 on my last invoice. Please refund."
Priority: P4  (Billing issues under $100 are P4; the self-service portal handles them.)"""


class Result(BaseModel):
    priorities: List[Literal["P1", "P2", "P3", "P4"]]


def classify(system: str) -> List[str]:
    tickets = "\n".join(f"Ticket {i}: \"{t}\"" for i, t in enumerate(TICKETS, 1))
    user = (f"Classify these {len(TICKETS)} tickets in order.\n\n{tickets}\n\n"
            'Return JSON: {"priorities": ["P?", ...]} with one entry per ticket.')
    raw = chat([{"role": "system", "content": system}, {"role": "user", "content": user}],
               temperature=0.7, num_predict=200, format=Result.model_json_schema())
    return Result.model_validate_json(raw).priorities


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=2)
    args = ap.parse_args()

    scores = {}
    for name, system in [("zero-shot", ZERO_SHOT), ("few-shot", FEW_SHOT)]:
        scores[name] = []
        for r in range(1, args.runs + 1):
            print(f"Running {name}, run {r}/{args.runs} ...", flush=True)
            try:
                got = classify(system)
            except (ValidationError, Exception) as e:
                print(f"  run failed: {type(e).__name__}: {e}")
                continue
            got = (got + ["--"] * len(GOLDEN))[:len(GOLDEN)]
            hits = sum(g == w for g, w in zip(got, GOLDEN))
            scores[name].append(hits)
            print(f"  {'Ticket':20} {'Expected':8} {'Got':4}")
            for s, w, g in zip(SHORT, GOLDEN, got):
                print(f"  {s:20} {w:8} {g:4} {'ok' if g == w else 'MISS'}")
            print(f"  score: {hits}/{len(GOLDEN)}\n")

    print("=== Summary ===")
    for name, s in scores.items():
        if s:
            print(f"{name:10} runs={len(s)}  scores={s}  average={sum(s)/len(s):.1f}/{len(GOLDEN)}")
        else:
            print(f"{name:10} no successful runs")


if __name__ == "__main__":
    main()
