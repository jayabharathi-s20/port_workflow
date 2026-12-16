"""Generates a QE test case file by having Claude read the intent document
and the current app source, then write pytest tests for the new behavior.

This is the "Generates Test Case" step from the Port workflow diagram.
"""
import argparse
import os

import anthropic

MODEL = "claude-opus-5"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pr-number", required=True)
    args = parser.parse_args()

    with open(f"intent/PR-{args.pr_number}.md") as f:
        intent = f.read()
    with open("app.py") as f:
        app_source = f.read()

    client = anthropic.Anthropic()
    response = client.messages.create(
        model=MODEL,
        max_tokens=1536,
        system=(
            "You are a QA engineer. Output ONLY raw Python source for a "
            "pytest test file - no markdown fences, no commentary, no "
            "explanation text before or after the code."
        ),
        messages=[{
            "role": "user",
            "content": (
                f"Intent document:\n{intent}\n\n"
                f"Current app.py:\n```python\n{app_source}\n```\n\n"
                "Write a pytest test file covering the behavior described in "
                "the intent document's 'Test coverage needed' section. Import "
                "only what you need from `app`. Include edge cases."
            ),
        }],
    )

    test_source = "".join(b.text for b in response.content if b.type == "text").strip()
    if test_source.startswith("```"):
        test_source = test_source.split("\n", 1)[1]
        test_source = test_source.rsplit("```", 1)[0]

    os.makedirs("tests", exist_ok=True)
    path = f"tests/test_generated_pr_{args.pr_number}.py"
    with open(path, "w") as f:
        f.write(test_source.strip() + "\n")

    print(f"wrote {path}")


if __name__ == "__main__":
    main()
