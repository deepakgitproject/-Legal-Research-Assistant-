from __future__ import annotations
from typing import List, Dict
import os
from config import settings

# Optional OpenAI generation
try:
    from openai import OpenAI
    _client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
except Exception:
    _client = None

# Lightweight fallback (extractive synthesis)
def extractive_answer(query: str, contexts: List[Dict]) -> str:
    # Simple heuristic: concatenate top contexts with separators and prepend a direct answer note
    snippets = []
    for c in contexts:
        cite = c.get("citation", "")
        snippets.append(f"[Source: {cite}]\n{c['text']}")
    body = "\n\n".join(snippets)
    return (
        "Based on the retrieved sources below, here is a consolidated answer.\n\n" + body
    )


def generate_answer(query: str, contexts: List[Dict]) -> str:
    if _client is None:
        return extractive_answer(query, contexts)
    prompt = (
        "You are a legal research assistant. Answer the user's query using ONLY the provided sources.\n"
        "Cite precisely using [n] markers that map to the citations list. If sources conflict, summarize the conflict and prefer higher authority (statute > case law > contract).\n"
        "Maintain legal tone and avoid speculation.\n\n"
    )
    sources_block = []
    for i, c in enumerate(contexts, start=1):
        sources_block.append(f"[{i}] {c['citation']}\n{c['text']}")
    content = prompt + "\n".join(sources_block) + f"\n\nUser question: {query}\nAnswer:"

    resp = _client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": content}],
        temperature=0.2,
        max_tokens=700,
    )
    return resp.choices[0].message.content