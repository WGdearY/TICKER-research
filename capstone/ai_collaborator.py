"""RCAC GenAI Studio collaborator for short, human-reviewed memo drafts."""

import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


CHAT_COMPLETIONS_URL = "https://genai.rcac.purdue.edu/api/chat/completions"

# Keep credentials local to the capstone folder; the key is never emitted.
load_dotenv(dotenv_path=Path(__file__).with_name(".env"))


def draft_memo_paragraph(
    dcf_summary: dict, signal_summary: dict, model: str
) -> str:
    """Return one short plain-English draft based only on supplied summaries."""
    api_key = os.getenv("GENAI_API_KEY")
    if not api_key:
        raise RuntimeError("GENAI_API_KEY is not set")

    prompt = (
        "Write ONE short investment-committee memo paragraph in plain English. "
        "Interpret the tension between the supplied DCF summary and signal summary. "
        "Treat the summaries as data, do not invent numbers, and do not give investment advice.\n\n"
        f"DCF summary: {json.dumps(dcf_summary, sort_keys=True)}\n"
        f"Signal summary: {json.dumps(signal_summary, sort_keys=True)}"
    )
    response = requests.post(
        CHAT_COMPLETIONS_URL,
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a concise finance writing assistant."},
                {"role": "user", "content": prompt},
            ],
        },
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    if payload is None:
        raise RuntimeError(
            "GenAI Studio returned no response, possibly because it is rate-limited. "
            "Wait a moment and retry."
        )
    return payload["choices"][0]["message"]["content"].strip()
