"""
chatbot.py

Simple terminal chatbot that sends prompts to Google Generative Language (Gemini)
via the REST API using an API key. The script reads the API key from the
GEMINI_API_KEY environment variable. Do NOT hardcode your API key in the file.

Usage:
  Set the env var (PowerShell):
    $env:GEMINI_API_KEY = "your_api_key_here"

  Run:
    python chatbot.py

Type your question at the prompt. Type 'exit' or Ctrl+C to quit.
"""

import os
import sys
import json
import requests
from typing import Optional


API_KEY_ENV = "GEMINI_API_KEY"
DEFAULT_MODEL = "models/gemini-1.0"  # you can change to text-bison-001 if needed
BASE_URL = "https://generativelanguage.googleapis.com/v1beta2"


def get_api_key() -> Optional[str]:
    key = os.environ.get(API_KEY_ENV)
    if not key:
        print(f"Error: environment variable {API_KEY_ENV} is not set.")
        print("Set it with your API key before running, e.g. in PowerShell:")
        print(f"  $env:{API_KEY_ENV} = 'YOUR_API_KEY'")
    return key


def send_to_gemini(prompt: str, model: str = DEFAULT_MODEL, api_key: Optional[str] = None) -> str:
    if api_key is None:
        api_key = get_api_key()
    if not api_key:
        raise RuntimeError("API key is missing")

    url = f"{BASE_URL}/{model}:generateText?key={api_key}"

    payload = {
        "prompt": {"text": prompt},
        # You can add additional params like temperature, maxOutputTokens, etc.
        # "temperature": 0.2,
        # "maxOutputTokens": 512,
    }

    headers = {"Content-Type": "application/json"}

    resp = requests.post(url, headers=headers, json=payload, timeout=60)
    try:
        data = resp.json()
    except Exception:
        resp.raise_for_status()
        return ""

    # Try several common response shapes to extract text
    # 1) v1beta2 generateText often returns {'candidates': [{'output': '...'}], ...}
    if isinstance(data, dict):
        # candidates -> content or output
        candidates = data.get("candidates") or data.get("outputs")
        if candidates and isinstance(candidates, list) and len(candidates) > 0:
            first = candidates[0]
            for key in ("content", "output", "text", "answer"):
                if isinstance(first, dict) and first.get(key):
                    return first.get(key)
            # if candidate is a string
            if isinstance(first, str):
                return first

        # older/other shapes
        if data.get("output"):
            return data.get("output")
        if data.get("response"):
            return data.get("response")

    # fallback: pretty-print the full JSON
    return json.dumps(data, indent=2, ensure_ascii=False)


def main() -> None:
    api_key = os.environ.get(API_KEY_ENV)
    if not api_key:
        print(f"Please set environment variable {API_KEY_ENV} with your Gemini API key.")
        print("Example (PowerShell):")
        print(f"  $env:{API_KEY_ENV} = 'YOUR_API_KEY'")
        sys.exit(1)

    model = os.environ.get("GEMINI_MODEL", DEFAULT_MODEL)
    print("Gemini CLI Chatbot")
    print("Type questions and press Enter. Type 'exit' to quit.")

    try:
        while True:
            try:
                prompt = input("You: ")
            except EOFError:
                print()
                break
            if not prompt:
                continue
            if prompt.strip().lower() in ("exit", "quit"):
                break

            try:
                print("Thinking...")
                answer = send_to_gemini(prompt, model=model, api_key=api_key)
                print("Gemini:")
                print(answer)
            except Exception as e:
                print(f"Error calling Gemini API: {e}")
                # Optionally show response or helpful debugging

    except KeyboardInterrupt:
        print("\nExiting...")


if __name__ == "__main__":
    main()
