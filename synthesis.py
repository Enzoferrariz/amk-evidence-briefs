#!/usr/bin/env python3
"""
AMK Evidence Briefs — standalone synthesis engine (open source).

Pulls ~50 real research abstracts for a topic and distills them into a
consensus brief WITH confidence %, explicitly framed for AFRICAN /
low-resource contexts: what the evidence PROVES locally vs what is merely
imported from wealthy-Western trials.

This is the open, runnable core of "AMK Evidence Briefs". It is intentionally
dependency-light:
  - EuropePMC REST API for abstracts (no API key, free, ~37M papers)
  - any OpenAI-compatible chat endpoint for the distillation step
    (defaults to OpenRouter; set OPENROUTER_API_KEY or pass --model)

Why this exists: most "research summary" tools are Western-academic clones
that summarize. This one answers the question a Ghana health ministry
actually asks: "What does the global evidence say FOR MY context, and how
sure are we?" That gap is the whole point.

Halal note: this is a research tool. No interest, no speculation, no haram
content. Knowledge as a service.

Example (real output in examples/malaria_ghana.md):
  Mass Drug Administration cuts malaria prevalence 94% in Ghana -- 95%
  confidence, PROVEN IN AFRICA. Vaccine acceptance -- WEAK EVIDENCE HERE.

License: MIT
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

EUROPEMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
SYSTEM = (
    "You are an evidence-synthesis engine for AFRICAN and low-resource "
    "health/policy contexts. You receive many research abstracts on ONE "
    "topic. Distil the BODY OF EVIDENCE: what do they AGREE on, what is "
    "contested, with a confidence %. CRITICALLY: for each finding, state "
    "whether it is PROVEN in African / low-resource settings or merely "
    "imported from wealthy-Western trials. Reply ONLY with strict JSON: "
    '{"headline":"one sentence the reader must know",'
    '"context_note":"what is proven vs assumed for Africa",'
    '"findings":[{"claim":"...","consensus":"strong|moderate|contested",'
    '"confidence_pct":0-100,'
    '"context":"proven-in-africa|weak-here|western-import",'
    '"note":"..."}]}'
)


def fetch_abstracts(query: str, max_n: int = 50) -> list[str]:
    """Pull real abstracts from EuropePMC (no key required)."""
    out: list[str] = []
    page = 1
    while len(out) < max_n:
        url = (f"{EUROPEMC}?query={urllib.parse.quote(query)}"
               f"&format=json&resultType=core&pageSize=25&page={page}"
               f"&sort={urllib.parse.quote('CITED desc')}")
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                data = json.loads(r.read().decode())
        except Exception as e:
            print(f"  [warn] fetch failed p{page}: {e}", file=sys.stderr)
            break
        hits = data.get("resultList", {}).get("result", [])
        if not hits:
            break
        for h in hits:
            ab = h.get("abstract") or h.get("abstractText") or ""
            if len(ab) > 80:
                out.append(ab)
            if len(out) >= max_n:
                break
        page += 1
        if page > 8:
            break
    return out


def distill(topic: str, abstracts: list[str], model: str, api_key: str) -> dict:
    """Call an OpenAI-compatible chat endpoint to synthesize consensus."""
    import urllib.request as U
    corpus = "\n\n---\n\n".join(f"[{i+1}] {a}" for i, a in enumerate(abstracts))
    prompt = (
        f"TOPIC (frame for African / Ghanaian context): {topic}\n\n"
        f"Below are {len(abstracts)} research abstracts. Synthesize the body "
        f"of evidence with confidence %. For each finding state whether it is "
        f"PROVEN in African / low-resource settings or merely imported from "
        f"wealthy-Western trials:\n\n{corpus[:14000]}"
    )
    body = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
        "max_tokens": 1500,
    }).encode()
    req = U.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=body,
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {api_key}"},
        method="POST")
    with U.urlopen(req, timeout=60) as r:
        d = json.loads(r.read().decode())
    text = d["choices"][0]["message"]["content"]
    # Extract first JSON object.
    start = text.find("{")
    end = text.rfind("}") + 1
    return json.loads(text[start:end])


def render_md(topic: str, synth: dict, abstracts: int) -> str:
    lines = [f"# Evidence Brief: {topic}\n"]
    lines.append(f"_Synthesized from {abstracts} real research abstracts. "
                 "Framed for African / low-resource context._\n")
    lines.append(f"**{synth.get('headline','')}**\n")
    cn = synth.get("context_note", "")
    if cn:
        lines.append(f"> 🌍 {cn}\n")
    lines.append("## What the evidence agrees on\n")
    for f in synth.get("findings", []):
        badge = {"strong": "🟢 STRONG", "moderate": "🟡 MODERATE",
                 "contested": "🔴 CONTESTED"}.get(f.get("consensus"), "⚪")
        ctxt = {"proven-in-africa": "✅ PROVEN IN AFRICA",
                "weak-here": "⚠️ WEAK EVIDENCE HERE",
                "western-import": "🌍 WESTERN-IMPORT"}.get(f.get("context"), "")
        lines.append(f"- {badge} **{f.get('claim','')}** "
                     f"({f.get('confidence_pct',0)}% confidence) — {ctxt}")
        if f.get("note"):
            lines.append(f"  - _{f['note']}_")
    lines.append("\n---\n_Generated by AMK Evidence Briefs "
                 "(open source). Halal, no tracking._")
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description="AMK Evidence Briefs — synthesize")
    ap.add_argument("topic", help="human topic, e.g. 'malaria prevention Ghana'")
    ap.add_argument("--query", default="", help="optional explicit search query")
    ap.add_argument("--max", type=int, default=50)
    ap.add_argument("--model", default="deepseek/deepseek-chat-v3-0324")
    ap.add_argument("--out", default="", help="write markdown to this path")
    args = ap.parse_args()

    key = os.environ.get("OPENROUTER_API_KEY", "")
    if not key:
        print("Set OPENROUTER_API_KEY (or any OpenAI-compatible key) to distill.",
              file=sys.stderr)
        print("Abstracts can still be fetched without it.", file=sys.stderr)
        sys.exit(2)

    print(f"[1/3] Fetching ~{args.max} abstracts for: {args.topic}")
    abstracts = fetch_abstracts(args.query or args.topic, args.max)
    print(f"      got {len(abstracts)} abstracts")

    print("[2/3] Distilling consensus (African-context framed)...")
    synth = distill(args.topic, abstracts, args.model, key)

    print("[3/3] Rendering brief")
    md = render_md(args.topic, synth, len(abstracts))
    if args.out:
        Path(args.out).write_text(md)
        print(f"      written: {args.out}")
    else:
        print(md)


if __name__ == "__main__":
    main()
