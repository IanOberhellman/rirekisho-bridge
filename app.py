import os

import streamlit as st
from anthropic import APIConnectionError, APIStatusError, AuthenticationError, RateLimitError

from matcher import analyze

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_sample(name: str) -> str:
    with open(os.path.join(BASE_DIR, "samples", name)) as f:
        return f.read()


st.set_page_config(page_title="Rirekisho Bridge", page_icon="🌉", layout="wide")
st.title("🌉 Rirekisho Bridge")
st.caption(
    "Paste a resume and a job description — get an explainable match score, "
    "honest gaps, and resume bullets rewritten for that exact posting."
)

col1, col2 = st.columns(2)
with col1:
    resume = st.text_area("Resume", value=load_sample("resume_strong.txt"), height=350)
with col2:
    jd = st.text_area("Job description", value=load_sample("job_description.txt"), height=350)

if st.button("Analyze match", type="primary") and resume.strip() and jd.strip():
    with st.spinner("Evaluating like a recruiter..."):
        try:
            r = analyze(resume, jd)

            st.divider()
            score = r["match_score"]
            mcol, scol = st.columns([1, 3])
            with mcol:
                st.metric("Match score", f"{score}/100")
                st.progress(score / 100)
            with scol:
                st.markdown(f"**Recruiter verdict:** {r['summary']}")

            left, right = st.columns(2)
            with left:
                st.markdown("#### ✅ Strengths (with evidence)")
                for s in r["strengths"]:
                    st.markdown(
                        f"**{s['point']}**\n\n"
                        f"> Resume: \"{s['resume_evidence']}\"\n\n"
                        f"> Posting: \"{s['jd_evidence']}\""
                    )
            with right:
                st.markdown("#### ⚠️ Gaps (honest ones)")
                badge = {"critical": "🔴", "moderate": "🟡", "minor": "🟢"}
                for g in r["gaps"]:
                    st.markdown(
                        f"{badge[g['severity']]} **{g['point']}** — {g['suggestion']}"
                    )

            st.markdown("#### ✍️ Resume bullets, rewritten for this posting")
            st.caption("Uses only facts already in the resume — nothing invented.")
            for b in r["rewritten_bullets"]:
                st.markdown(f"- {b}")

            u = r["usage"]
            st.caption(f"Tokens: {u['input']} in / {u['output']} out")

        except AuthenticationError:
            st.error("API key was rejected. Check the key in your .env file.")
        except RateLimitError:
            st.error("Rate limited — wait a minute and try again.")
        except APIStatusError as e:
            st.error(f"API error {e.status_code}: {e.message}")
        except APIConnectionError:
            st.error("Couldn't reach the API. Check your internet connection.")
