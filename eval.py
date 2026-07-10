"""Eval harness for the match scorer. Checks that scores are ORDERED correctly
(strong > partial > weak candidate for the same job), CALIBRATED (strong is
interview-range, weak is not-a-fit range), EVIDENCED (every strength quotes
both documents), and STABLE (same input twice stays within a tolerance).
Run: python eval.py"""

import os

from matcher import analyze

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STABILITY_TOLERANCE = 15


def load(name: str) -> str:
    with open(os.path.join(BASE_DIR, "samples", name)) as f:
        return f.read()


def main():
    jd = load("job_description.txt")
    checks = []

    print("Scoring 3 candidates against the same job (plus 1 repeat for stability)...")
    strong1 = analyze(load("resume_strong.txt"), jd)
    strong2 = analyze(load("resume_strong.txt"), jd)
    partial = analyze(load("resume_partial.txt"), jd)
    weak = analyze(load("resume_weak.txt"), jd)

    s1, s2, p, w = (r["match_score"] for r in (strong1, strong2, partial, weak))
    print(f"strong={s1} (repeat={s2})  partial={p}  weak={w}")

    checks.append(("Ordering: strong > partial > weak", s1 > p > w,
                   f"{s1} > {p} > {w}"))
    checks.append(("Calibration: strong candidate is interview-range (>=70)", s1 >= 70, f"score {s1}"))
    checks.append(("Calibration: weak candidate is not-a-fit range (<=40)", w <= 40, f"score {w}"))
    checks.append((f"Stability: repeat run within {STABILITY_TOLERANCE} points", abs(s1 - s2) <= STABILITY_TOLERANCE,
                   f"|{s1} - {s2}| = {abs(s1 - s2)}"))

    evidenced = all(
        s["resume_evidence"].strip() and s["jd_evidence"].strip()
        for r in (strong1, strong2, partial, weak)
        for s in r["strengths"]
    )
    checks.append(("Evidence: every strength quotes both documents", evidenced, ""))

    no_gaps_missing = all(len(r["gaps"]) > 0 for r in (partial, weak))
    checks.append(("Honesty: partial and weak candidates get real gaps flagged", no_gaps_missing, ""))

    passed = sum(ok for _, ok, _ in checks)
    print()
    for name, ok, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f" ({detail})" if detail else ""))
    print(f"\nScore: {passed}/{len(checks)}")

    with open(os.path.join(BASE_DIR, "eval_results.md"), "w") as f:
        f.write("# Eval results\n\n")
        f.write(f"**{passed}/{len(checks)} checks passed** — scores: strong={s1} (repeat={s2}), partial={p}, weak={w}\n\n")
        f.write("| Check | Result | Detail |\n|---|---|---|\n")
        for name, ok, detail in checks:
            f.write(f"| {name} | {'✅' if ok else '❌'} | {detail} |\n")
    print("Wrote eval_results.md")


if __name__ == "__main__":
    main()
