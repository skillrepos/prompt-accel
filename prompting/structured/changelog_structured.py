"""
changelog_structured.py - Lab 3: let the API enforce the schema.

Runs the Lab 3 changelog task against the local model two ways:

  --mode prompt   the schema is only described in the prompt (what you did in chat)
  --mode schema   the same schema is also passed to Ollama's `format` field, which
                  forces the reply to match it (structured outputs)

Either way, the reply is then checked in code with Pydantic. That check is the
part a production system relies on: the prompt asks, the code enforces.

Run from the repo root:
    python prompting/structured/changelog_structured.py --mode prompt
    python prompting/structured/changelog_structured.py --mode schema
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Literal, Optional

from pydantic import BaseModel, Field, ValidationError, model_validator

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from common.ollama_client import chat  # noqa: E402

Area = Literal["dashboard", "settings", "search", "auth", "billing",
               "notifications", "api", "reports"]


class Entry(BaseModel):
    title: str = Field(description="max 10 words, sentence case, no trailing period")
    type: Literal["feature", "improvement", "bugfix", "breaking_change"]
    description: str = Field(description="1-3 sentences: what changed, why it matters")
    affected_areas: List[Area]
    user_action_required: bool
    details: Optional[str] = Field(
        description="migration steps; null if user_action_required is false")

    @model_validator(mode="after")
    def details_rule(self):
        if not self.user_action_required and self.details is not None:
            raise ValueError("details must be null when user_action_required is false")
        if len(self.title.split()) > 10:
            raise ValueError("title is longer than 10 words")
        return self


class Changelog(BaseModel):
    entries: List[Entry]


UPDATES = """\
1. We added the ability for users to export their dashboard data as a CSV file.
2. We redesigned the notification preferences page so users can choose per-channel settings for email, SMS, and in-app alerts.
3. We fixed a bug where the search bar would return no results if the query contained special characters like & or #.
4. We migrated authentication from session-based cookies to JWT tokens. Existing sessions invalidated March 15. Users must log in again; API integrations using session cookies must switch to bearer tokens.
5. Fixed a typo in the footer - "Contant Us" now reads "Contact Us"."""

PROMPT = f"""Role: You are a technical writer producing entries for an automated notification system.

Task: Generate JSON changelog entries for these product updates:

{UPDATES}

Return one JSON object: {{"entries": [ ...one object per update... ]}}. Each entry has exactly:
- title: max 10 words, sentence case, no trailing period
- type: one of feature, improvement, bugfix, breaking_change
- description: 1-3 sentences (1 is fine for trivial fixes)
- affected_areas: list using ONLY dashboard, settings, search, auth, billing, notifications, api, reports
- user_action_required: true or false
- details: migration steps, or null if user_action_required is false

Output ONLY the JSON object."""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["prompt", "schema"], default="schema")
    ap.add_argument("--temperature", type=float, default=0.8,
                    help="same for both modes; 0.8 is a typical chat setting")
    args = ap.parse_args()

    schema = Changelog.model_json_schema() if args.mode == "schema" else None
    print(f"Mode: {args.mode}  (schema sent to Ollama: {'yes' if schema else 'no'}, "
          f"temperature {args.temperature})")
    print("Calling the model... (can take a minute on CPU)\n")

    raw = chat([{"role": "user", "content": PROMPT}],
               temperature=args.temperature, num_predict=1500, format=schema)
    print("--- Raw model output ---")
    print(raw.strip())
    print("\n--- Checked in code (Pydantic) ---")
    try:
        log = Changelog.model_validate_json(raw)
    except ValidationError as e:
        print(f"FAIL: {e.error_count()} problem(s)")
        for err in e.errors()[:8]:
            loc = ".".join(str(x) for x in err["loc"])
            print(f"  - {loc or '(whole reply)'}: {err['msg']}")
        return
    print(f"PASS: {len(log.entries)} entries, all fields valid")
    for e in log.entries:
        print(f"  [{e.type:15}] {e.title}  action_required={e.user_action_required}")


if __name__ == "__main__":
    main()
