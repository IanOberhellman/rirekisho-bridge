# 🌉 Rirekisho Bridge

**Paste a resume and a job description — get an explainable match score, honest gap analysis, and resume bullets rewritten for that exact posting.**

## Why this exists

Resume screening is where AI recruiting tools live or die on trust. A score with no explanation is useless to recruiters and unfair to candidates; a flattering score is worse. This tool takes the opposite stance: every score follows a fixed public rubric, every strength must quote evidence from *both* documents, every gap comes with a severity and an actionable suggestion, and the bullet rewrites may only use facts already present in the resume — never invented experience. This is a junior-scale version of a product category Japanese HR-tech companies are actively building.

I also have skin in the game: I worked in recruiting-adjacent operations (built a recruiter e-learning course at a Tokyo consulting firm) and I use this tool on my own applications.

## What it does

- **Explainable 0–100 match score** on a fixed rubric: required skills (40), experience relevance (30), nice-to-haves (15), evidence of impact (15)
- **Strengths with dual evidence** — each one quotes the resume line and the posting line it satisfies
- **Honest gaps** — severity-ranked (critical / moderate / minor), each with a concrete mitigation
- **Tailored bullet rewrites** — your experience, re-phrased for this posting, with a hard rule against fabrication

## Eval results

The scorer is tested, not vibes-checked (`eval.py`, results in [eval_results.md](eval_results.md)). Three sample candidates against the same AI-operations job posting:

| Check | Result |
|---|---|
| Ordering: strong > partial > weak candidate | ✅ 92 > 28 > 18 |
| Calibration: strong candidate lands in interview range (≥70) | ✅ 92 |
| Calibration: wrong-field candidate lands in not-a-fit range (≤40) | ✅ 18 |
| Stability: identical input scored twice stays within 15 points | ✅ drift = 1 |
| Evidence: every strength quotes both documents | ✅ |
| Honesty: weaker candidates get real gaps flagged | ✅ |

**Score: 6/6.** The fixed rubric in the system prompt is what makes scores stable and comparable — without it, LLM scores drift run to run.

## Architecture

Streamlit UI → Claude Sonnet 5 (Anthropic Messages API) with a **structured-output JSON schema** (`match_score`, `summary`, `strengths[]` with dual evidence, `gaps[]` with severity, `rewritten_bullets[]`) so the app never breaks on a free-text reply. Same stack as my other projects ([nihongo-coach](https://github.com/IanOberhellman/nihongo-coach), [shiryo-rag](https://github.com/IanOberhellman/shiryo-rag)).

## Run it yourself

```bash
git clone https://github.com/IanOberhellman/rirekisho-bridge
cd rirekisho-bridge
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
echo "ANTHROPIC_API_KEY=your-key-here" > .env
./venv/bin/streamlit run app.py   # sample resume + posting are pre-loaded
./venv/bin/python eval.py         # run the checks yourself
```

## AI-assistance disclosure

Built by directing Claude (Anthropic) as a pair programmer: I specified the product, the rubric, and the honesty rules, and validated the results; Claude wrote the implementation.

## Limitations

- English-only for now. The bilingual version (EN ⇄ JA resumes and postings, rirekisho-format awareness, keigo cover letters) is the planned v2 — it's the harder and more valuable problem.
- Three sample candidates is a smoke test; a labeled set of 30+ resume/JD pairs would make the calibration claims statistically meaningful.
- A match score is decision *support*, not a decision — the rubric is public precisely so humans can disagree with it.
