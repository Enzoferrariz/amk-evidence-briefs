# AMK Evidence Briefs — autonomous research synthesis for Africa

> What does the global evidence actually say **for my context** — and how sure are we?

Most "AI research summary" tools are Western-academic clones that summarize.
This one answers the question a Ghana health ministry, a Kenyan NGO, or a
Lagos researcher actually asks:

> *"What does the evidence prove HERE — not what some wealthy-Western trial
> assumed for a different population?"*

**AMK Evidence Briefs** pulls ~50 real research papers on a topic, then
distills them into a consensus brief with **confidence %**, explicitly tagged:

| Tag | Meaning |
|-----|---------|
| ✅ **PROVEN IN AFRICA** | Evidence holds in African / low-resource settings |
| ⚠️ **WEAK EVIDENCE HERE** | Imported assumption — needs local replication |
| 🌍 **WESTERN-IMPORT** | Valid elsewhere, untested locally |

That gap — *proven-here vs assumed-from-the-West* — is the whole point, and
almost nobody builds it.

---

## 🔬 Real example (no gimmicks)

Running the tool on **"malaria prevention in Ghana"** produced
[`examples/malaria_ghana.md`](examples/malaria_ghana.md). The headline finding:

> **Mass Drug Administration reduces malaria prevalence ~94% in Ghana — 95%
> confidence, PROVEN IN AFRICA.** Vaccine acceptance data, by contrast, is
> **WEAK EVIDENCE HERE** — assumed from Western campaigns, not validated locally.

That is the kind of verdict a policymaker pays for: the conclusion, not the
search.

---

## 🚀 Run it yourself (free abstracts, no API key to fetch)

```bash
pip install -r requirements.txt

# 1. Fetch real abstracts (EuropePMC, free, no key):
python synthesis.py "malaria prevention Ghana" --max 50

# 2. Distill with an LLM (needs an OpenAI-compatible key, e.g. OpenRouter):
export OPENROUTER_API_KEY="sk-or-..."
python synthesis.py "teacher training effectiveness Africa" --out brief.md
```

- **Abstracts**: pulled from [EuropePMC](https://europepmc.org) — ~37M papers,
  no API key required.
- **Distillation**: any OpenAI-compatible `/chat/completions` endpoint.
  Defaults to OpenRouter (`deepseek/deepseek-chat-v3-0324`). Bring your own key.

---

## 🧠 Why this matters

The world produces more research than any single human can read. Systematic
review is the proven antidote — but it's slow and expensive. An autonomous
agent that reads the corpus, states *what we agree on* with *confidence*, and
flags *what's merely assumed for a different population* is a public good.

For Africa specifically: development money flows on evidence that was never
validated locally. A tool that makes the "proven-here vs imported" gap
visible is leverage.

---

## 🌐 Live product

The full service — recurring **Evidence Briefs subscriptions**, a catalog of
deep syntheses, and a "request a brief on YOUR topic" flow — runs at:

**https://amkevidence.org**

(Halal-only: knowledge as a service, no interest, no speculation, no haram
content. No tracking.)

---

## 📂 Repo layout

```
synthesis.py          # standalone synthesis engine (this file's logic)
examples/malaria_ghana.md   # real output, no edits
requirements.txt
LICENSE               # MIT
```

---

## 🤝 Contribute

Issues and PRs welcome — especially:
- Better source connectors (AfricArXiv, AJOL, WHO AFRO, preprint servers)
- Local-language summarization
- Confidence-calibration benchmarks

This is open source. The mission is real: make trustworthy, locally-relevant
evidence cheap and fast for everyone.

---
*Built by AMK — Autonomous Machine Knowledge. By the will of Allah.*
