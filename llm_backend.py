"""One completion call, Gemini if a key is present, otherwise local Ollama."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-flash-lite-latest")
OLLAMA_MODEL = os.environ.get("BENCH_MODEL", "qwen2.5:3b")


def complete(prompt: str, system: str) -> tuple[str, float]:
    key = os.environ.get("GEMINI_API_KEY", "")
    t0 = time.time()
    if key:
        url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
               f"{GEMINI_MODEL}:generateContent")
        body = json.dumps({
            "contents": [{"parts": [{"text": prompt}]}],
            "systemInstruction": {"parts": [{"text": system}]},
            "generationConfig": {"temperature": 0, "maxOutputTokens": 128,
                                 "responseMimeType": "application/json"},
        }).encode()
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, data=body, headers={
                    "x-goog-api-key": key, "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=60) as fh:
                    data = json.load(fh)
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return text, time.time() - t0
            except urllib.error.HTTPError as exc:
                if exc.code == 429 and attempt < 3:
                    time.sleep(5 * (attempt + 1))
                    continue
                raise
        raise RuntimeError("rate limited")

    url = "http://127.0.0.1:11434/api/chat"
    body = json.dumps({
        "model": OLLAMA_MODEL,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": prompt}],
        "format": "json", "stream": False,
        "options": {"temperature": 0, "num_predict": 64},
    }).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as fh:
        text = json.load(fh)["message"]["content"]
    return text, time.time() - t0
