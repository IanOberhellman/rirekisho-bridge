"""Shared matching pipeline: resume + job description -> explainable match analysis."""

import json
import os

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

MODEL = "claude-sonnet-5"

SYSTEM_PROMPT = (
    "You are a senior technical recruiter in Tokyo evaluating how well a candidate's resume "
    "matches a specific job description. Score honestly — an inflated score wastes everyone's "
    "time. Use this rubric for the 0-100 match score: required skills and qualifications "
    "matched (40 points), relevance of actual experience to the role's day-to-day work "
    "(30 points), nice-to-have skills matched (15 points), concrete evidence of impact in "
    "the resume (15 points). A score of 80+ means interview immediately; 60-79 promising "
    "but with real gaps; 40-59 a stretch; below 40 not a fit. Every strength must quote "
    "evidence from BOTH the resume and the job description. Every gap must be honest and "
    "actionable. Rewritten bullets must only use facts present in the resume — never invent "
    "experience the candidate doesn't have."
)

OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "match_score": {
            "type": "integer",
            "description": "0-100 per the rubric",
        },
        "summary": {
            "type": "string",
            "description": "2-3 sentence honest verdict a recruiter would give",
        },
        "strengths": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "point": {"type": "string"},
                    "resume_evidence": {"type": "string", "description": "short quote from the resume"},
                    "jd_evidence": {"type": "string", "description": "short quote from the job description it satisfies"},
                },
                "required": ["point", "resume_evidence", "jd_evidence"],
                "additionalProperties": False,
            },
        },
        "gaps": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "point": {"type": "string"},
                    "severity": {"type": "string", "enum": ["critical", "moderate", "minor"]},
                    "suggestion": {"type": "string", "description": "one actionable way to close or mitigate this gap"},
                },
                "required": ["point", "severity", "suggestion"],
                "additionalProperties": False,
            },
        },
        "rewritten_bullets": {
            "type": "array",
            "items": {"type": "string"},
            "description": "3-5 resume bullets rewritten to speak to THIS job description, using only facts from the resume",
        },
    },
    "required": ["match_score", "summary", "strengths", "gaps", "rewritten_bullets"],
    "additionalProperties": False,
}


def analyze(resume: str, job_description: str) -> dict:
    client = Anthropic()
    resp = client.messages.create(
        model=MODEL,
        max_tokens=2500,
        system=SYSTEM_PROMPT,
        output_config={
            "effort": "low",
            "format": {"type": "json_schema", "schema": OUTPUT_SCHEMA},
        },
        messages=[
            {
                "role": "user",
                "content": (
                    f"JOB DESCRIPTION:\n{job_description}\n\n"
                    f"CANDIDATE RESUME:\n{resume}\n\n"
                    "Evaluate the match per the rubric."
                ),
            }
        ],
    )
    text = next(b.text for b in resp.content if b.type == "text")
    result = json.loads(text)
    result["usage"] = {
        "input": resp.usage.input_tokens,
        "output": resp.usage.output_tokens,
    }
    return result
