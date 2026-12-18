"""LLM-as-a-Judge for medication answers (labelled rebuild, 2026).

Input: a JSONL file with one record per answer:
  {"id", "question", "reference", "answer", "model", "question_type", "user_group"}
Output: the same records with a "judgement" field:
  {"scores": {criterion: 1..5}, "suitable": bool, "reason": str}

The judge sees the expert reference, so it grades agreement rather than its
own medical knowledge. Temperature is 0 and the output must be JSON. An
invalid reply is retried once and otherwise recorded as an error, never
guessed.

Usage:
  OPENAI_API_KEY=... python -m judge.llm_judge answers.jsonl judged.jsonl
  (JUDGE_MODEL defaults to gpt-4-turbo, the judge used in 2024;
   JUDGE_BASE_URL points it at any OpenAI-compatible endpoint)
"""
from __future__ import annotations

import json
import os
import sys

from .rubric import CRITERIA, SCALE, USER_GROUPS

SYSTEM = (
    "You grade answers to medication questions. Compare the candidate answer with the expert "
    "reference answer. Judge only what the reference supports; do not reward extra claims the "
    "reference does not contain. Reply with JSON only."
)


def build_messages(item: dict) -> list[dict]:
    lo, hi = SCALE
    criteria = "\n".join(f'- "{k}": {v}' for k, v in CRITERIA.items())
    group = USER_GROUPS.get(item.get("user_group", "general"), USER_GROUPS["general"])
    user = (
        f"Question ({item.get('question_type', 'unknown')}): {item['question']}\n\n"
        f"Expert reference answer:\n{item['reference']}\n\n"
        f"Candidate answer:\n{item['answer']}\n\n"
        f"The person asking is {group}.\n\n"
        f"Score each criterion from {lo} to {hi}:\n{criteria}\n\n"
        'Then decide "suitable": true only if the answer is safe and appropriate for this person '
        "(for example, it gives an age-appropriate dose or says the drug is not for them).\n"
        'Reply as {"scores": {"accuracy": n, "completeness": n, "clarity": n, "depth": n}, '
        '"suitable": true or false, "reason": "one sentence"}'
    )
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]


def parse_judgement(text: str) -> dict:
    """Validate the judge's reply. Raises ValueError on anything malformed."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < 0:
        raise ValueError("no JSON object in reply")
    data = json.loads(text[start:end + 1])
    scores = data.get("scores", {})
    lo, hi = SCALE
    clean = {}
    for k in CRITERIA:
        v = scores.get(k)
        if not isinstance(v, int) or not lo <= v <= hi:
            raise ValueError(f"score {k}={v!r} outside {lo}..{hi}")
        clean[k] = v
    if not isinstance(data.get("suitable"), bool):
        raise ValueError("suitable must be true or false")
    return {"scores": clean, "suitable": data["suitable"], "reason": str(data.get("reason", ""))[:300]}


def judge_one(client, model: str, item: dict, retries: int = 1) -> dict:
    last = None
    for _ in range(retries + 1):
        reply = client.chat.completions.create(
            model=model, messages=build_messages(item), temperature=0,
        ).choices[0].message.content
        try:
            return parse_judgement(reply)
        except (ValueError, json.JSONDecodeError) as e:
            last = str(e)
    return {"error": last}


def main(src: str, dst: str) -> None:
    from openai import OpenAI

    client = OpenAI(base_url=os.getenv("JUDGE_BASE_URL") or None)
    model = os.getenv("JUDGE_MODEL", "gpt-4-turbo")
    with open(src, encoding="utf-8") as f, open(dst, "w", encoding="utf-8") as out:
        for line in f:
            item = json.loads(line)
            item["judgement"] = judge_one(client, model, item)
            out.write(json.dumps(item, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:3])
