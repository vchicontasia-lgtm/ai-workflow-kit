#!/usr/bin/env python3
"""run_workflow.py — tiny helper to run a prompt template against any
OpenAI-compatible endpoint (OpenAI, Groq, Cloudflare Workers AI, local servers).

Zero dependencies: uses urllib from the standard library.

Usage:
    python3 scripts/run_workflow.py --prompt prompts/code_review.md --model llama-3.1-8b-instruct:free
    echo "your text" | python3 scripts/run_workflow.py --prompt prompts/summarize.md --base-url https://openrouter.ai/api/v1
"""
import argparse
import json
import os
import sys
import urllib.request


def load_prompt(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def main() -> None:
    ap = argparse.ArgumentParser(description="Run a prompt template against an OpenAI-compatible API.")
    ap.add_argument("--prompt", default="prompts/code_review.md", help="Prompt template file ('-' for stdin).")
    ap.add_argument("--model", default="meta-llama/llama-3.1-8b-instruct:free", help="Model id.")
    ap.add_argument("--base-url", default=os.environ.get("OPENAI_BASE_URL", "https://openrouter.ai/api/v1"),
                    help="API base URL.")
    ap.add_argument("--api-key-env", default="OPENROUTER_API_KEY", help="Env var holding the API key.")
    ap.add_argument("--input", help="Optional text injected into the prompt via {input}.")
    args = ap.parse_args()

    template = load_prompt(args.prompt)
    user_text = args.input if args.input else sys.stdin.read() if sys.stdin.isatty() is False else ""
    prompt = template.replace("{input}", user_text.strip()) if "{input}" in template else template + "\n\n" + user_text

    api_key = os.environ.get(args.api_key_env, "")
    body = json.dumps({
        "model": args.model,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")

    req = urllib.request.Request(
        args.base_url.rstrip("/") + "/chat/completions",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.load(resp)
    print(data["choices"][0]["message"]["content"])


if __name__ == "__main__":
    main()