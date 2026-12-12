"""Optional LLM step: a readable name and a ChEBI-style definition.

The model sees only what the pipeline computed: the structure, its IUPAC name,
names derived from known relatives, the proposed parents and grouping classes,
and the names of the most similar known molecules. Model, key and limits come
from the ``add.llm`` section of config.yaml.

>>> prompt = name_prompt({"smiles": "CCO", "iupac": "ethanol", "derived": None, "related_forms": {},
...                       "parents": ["primary alcohol"], "groupings": [], "neighbours": ["methanol (0.5)"]})
>>> "SMILES: CCO" in prompt and "primary alcohol" in prompt
True
"""

from __future__ import annotations

import logging
import os
import re
from typing import Optional

import httpx

from chemrof.add.policy import LLMPolicy

API_URL = "https://api.anthropic.com/v1/messages"
logger = logging.getLogger(__name__)

_SYSTEM = (
    "You are a ChEBI curator. You write entries following ChEBI conventions: lower-case "
    "names unless a symbol requires otherwise, trivial names where an established one exists, "
    "charge suffixes such as (1-) for ions, and definitions of the form "
    "'A <genus> that <differentia>.' You may reason briefly, but put the final answer, on one "
    "line, inside <answer></answer> tags."
)
_ANSWER = re.compile(r"<answer>(.*?)</answer>", re.S)


def _context_lines(ctx: dict) -> str:
    lines = [f"SMILES: {ctx['smiles']}"]
    if ctx.get("formula"):
        lines.append(f"Formula: {ctx['formula']}")
    if ctx.get("iupac"):
        lines.append(f"IUPAC name (generated): {ctx['iupac']}")
    if ctx.get("derived"):
        lines.append(f"Name derived from a known relative: {ctx['derived']}")
    for rel, name in (ctx.get("related_forms") or {}).items():
        lines.append(f"Known {rel}: {name}")
    if ctx.get("parents"):
        lines.append("Proposed parent classes: " + "; ".join(ctx["parents"]))
    if ctx.get("groupings"):
        lines.append("Structural classes it satisfies: " + "; ".join(ctx["groupings"]))
    if ctx.get("neighbours"):
        lines.append("Most similar known entries (Tanimoto): " + "; ".join(ctx["neighbours"]))
    return "\n".join(lines)


def name_prompt(ctx: dict) -> str:
    return (_context_lines(ctx) + "\n\nPropose the name a ChEBI curator would give this entity. "
            "Prefer a trivial or semi-systematic name if one is well established; otherwise a short "
            "systematic name.")


def definition_prompt(ctx: dict) -> str:
    genus = ctx.get("genus") or "the most specific suitable class"
    return (_context_lines(ctx) + f"\nChosen name: {ctx.get('name')}\nGenus: {genus}\n\n"
            "Write a one-sentence ChEBI-style definition that starts with the genus and states the "
            "differentia (what structurally distinguishes it, e.g. substituents and positions, or "
            "that it is the conjugate base/acid of a named species).")


def extract_answer(text: str) -> Optional[str]:
    """The text inside the last ``<answer>`` tags, or None.

    >>> extract_answer("It is ethanol. <answer> ethanol </answer>")
    'ethanol'
    >>> extract_answer("no tags") is None
    True
    """
    found = _ANSWER.findall(text)
    return found[-1].strip().strip('"').strip() if found else None


class AnthropicLLM:
    """Minimal Messages API client for the two prompts."""

    def __init__(self, policy: LLMPolicy):
        self.policy = policy
        self.api_key = os.environ[policy.api_key_env]

    def _ask(self, prompt: str) -> Optional[str]:
        response = httpx.post(
            API_URL,
            headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01",
                     "content-type": "application/json"},
            json={"model": self.policy.model, "max_tokens": self.policy.max_tokens, "system": _SYSTEM,
                  "messages": [{"role": "user", "content": prompt}]}
            | ({"temperature": self.policy.temperature} if self.policy.temperature is not None else {}),
            timeout=120,
        )
        response.raise_for_status()
        body = response.json()
        text = "".join(b.get("text", "") for b in body["content"]).strip()
        answer = extract_answer(text)
        if answer is None:
            logger.warning("LLM gave no <answer> (stop_reason=%s): %s", body.get("stop_reason"), text[:200])
        return answer

    def name(self, ctx: dict) -> Optional[str]:
        return self._ask(name_prompt(ctx))

    def define(self, ctx: dict) -> Optional[str]:
        return self._ask(definition_prompt(ctx))
