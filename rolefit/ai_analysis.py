"""Optional Gemini AI layer for RoleFit.

Offline scorer stays default. AI is opt-in and only runs when a key is
configured via the GEMINI_API_KEY environment variable, set server-side
by the deployment (never in code; the legacy Streamlit name is kept
only for the old standalone Streamlit copy).
Never hardcode a key. Never log the key.
Uses stdlib urllib so no extra dependency is needed.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

MODEL = "gemini-3.5-flash-lite"
MAX_CHARS = 8000
_TIMEOUT = 30


def get_api_key() -> str | None:
    """Try legacy Streamlit secrets if present, then env. Return None if not configured."""
    # Streamlit secrets
    try:
        import streamlit as st

        try:
            # st.secrets may raise if no secrets file; guard it
            val = st.secrets.get("GEMINI_API_KEY") if hasattr(st.secrets, "get") else None
            if val:
                k = str(val).strip()
                if k:
                    return k
        except Exception:
            pass
    except Exception:
        pass
    env = os.getenv("GEMINI_API_KEY", "").strip()
    return env or None


def ai_configured() -> bool:
    return bool(get_api_key())


def _build_prompt(cv_text: str, job_text: str) -> str:
    return (
        "You are an expert resume reviewer. Compare the CV and the Job post below.\n"
        "Return ONLY valid JSON (no markdown, no extra text) with exactly this shape:\n"
        '{"skills_required": [string], "matched": [string], "missing": [string], '
        '"overall_percent": number 0-100, "summary": string 2-3 sentences, '
        '"tailored_bullets": [string]}\n'
        "Rules:\n"
        "- skills_required: skills the job explicitly asks for (5-20 items).\n"
        "- matched: those evidenced in the CV. missing: required but not in CV.\n"
        "- overall_percent: your honest overall fit 0-100 as integer.\n"
        "- summary: plain English why it scored that way.\n"
        "- tailored_bullets: 3-5 copy-ready CV bullets that would cover missing skills with real evidence (do not invent false experience).\n"
        f"\nCV:\n{cv_text[:MAX_CHARS]}\n\nJob post:\n{job_text[:MAX_CHARS]}\n"
    )


def analyze_with_gemini(cv_text: str, job_text: str, api_key: str | None = None) -> dict:
    """Call Gemini and return parsed dict. Raises RuntimeError on failure."""
    key = (api_key or get_api_key() or "").strip()
    if not key:
        raise RuntimeError("AI is not enabled on this deployment yet. Offline scoring still works.")
    if not cv_text or not job_text:
        raise RuntimeError("Both CV text and job text are required.")

    prompt = _build_prompt(cv_text, job_text)
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2},
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
    except urllib.error.HTTPError as e:
        # Never include key or full body. Surface sanitized Google message only.
        detail = ""
        try:
            raw = e.read().decode("utf-8", errors="ignore") if hasattr(e, "read") else ""
            if raw:
                parsed_err = json.loads(raw)
                msg = parsed_err.get("error", {}).get("message", "") if isinstance(parsed_err, dict) else ""
                if msg:
                    # Truncate and strip any accidental key echo
                    msg_clean = str(msg).replace(key, "[key]")[:300].strip()
                    detail = f": {msg_clean}"
        except Exception:
            pass
        if e.code == 400:
            raise RuntimeError(f"AI request was rejected. Check that GEMINI_API_KEY is set on the server and try again{detail}") from None
        if e.code == 401 or e.code == 403:
            raise RuntimeError(f"AI key was not accepted. Check that GEMINI_API_KEY is set on the server{detail}") from None
        if e.code == 429:
            raise RuntimeError(f"AI free quota is busy right now. Try again in a minute{detail}") from None
        raise RuntimeError(f"AI service returned an error ({e.code}){detail}. Offline score is still above.") from None
    except urllib.error.URLError:
        raise RuntimeError("Could not reach the AI service. Check your connection and try again.") from None
    except TimeoutError:
        raise RuntimeError("AI request timed out. Try again.") from None

    try:
        parsed = json.loads(body)
        text = parsed["candidates"][0]["content"]["parts"][0]["text"]
        result = json.loads(text)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError):
        raise RuntimeError("AI returned an unreadable reply. Try again.") from None

    # Normalise / validate
    try:
        skills_required = [str(x).strip() for x in result.get("skills_required", []) if str(x).strip()][:30]
        matched = [str(x).strip() for x in result.get("matched", []) if str(x).strip()][:30]
        missing = [str(x).strip() for x in result.get("missing", []) if str(x).strip()][:30]
        overall = result.get("overall_percent", 0)
        overall_percent = int(max(0, min(100, round(float(overall)))))
        summary = str(result.get("summary", "")).strip()[:2000]
        bullets = [str(x).strip() for x in result.get("tailored_bullets", []) if str(x).strip()][:8]
    except (TypeError, ValueError):
        raise RuntimeError("AI returned an invalid shape. Try again.") from None

    if not skills_required and not summary:
        raise RuntimeError("AI returned an empty result. Try again.")
    return {
        "skills_required": skills_required,
        "matched": matched,
        "missing": missing,
        "overall_percent": overall_percent,
        "summary": summary,
        "tailored_bullets": bullets,
    }
