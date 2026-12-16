"""Self-healing / triage agent.

Reads the current app.py and the failing pytest output, asks Claude for a
corrected app.py, and writes it back. Returns exit code 0 if Claude produced
a change, 1 if it could not (so the workflow can fall back to human review).
"""
import argparse
import sys

import anthropic

MODEL = "claude-opus-5"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--test-output", required=True, help="Path to a file with the pytest failure output")
    parser.add_argument("--attempt", required=True, type=int)
    args = parser.parse_args()

    with open("app.py") as f:
        app_source = f.read()
    with open(args.test_output) as f:
        failure_output = f.read()

    client = anthropic.Anthropic()
    response = client.messages.create(
        model=MODEL,
        max_tokens=2048,
        system=(
            "You are a triage/self-healing agent. You are given a Python "
            "module and a failing pytest run against it. Diagnose the root "
            "cause and output ONLY the complete corrected contents of "
            "app.py - no markdown fences, no commentary. If you cannot "
            "determine a safe fix, output exactly the single line "
            "NO_FIX_POSSIBLE and nothing else."
        ),
        messages=[{
            "role": "user",
            "content": (
                f"This is retry attempt {args.attempt} of 2.\n\n"
                f"Current app.py:\n```python\n{app_source}\n```\n\n"
                f"Failing pytest output:\n```\n{failure_output}\n```\n\n"
                "Return the full corrected app.py."
            ),
        }],
    )

    patched = "".join(b.text for b in response.content if b.type == "text").strip()
    if patched.startswith("```"):
        patched = patched.split("\n", 1)[1]
        patched = patched.rsplit("```", 1)[0].strip()

    if patched == "NO_FIX_POSSIBLE" or not patched:
        print("self-heal: Claude could not determine a fix")
        return 1

    with open("app.py", "w") as f:
        f.write(patched + "\n")

    print("self-heal: applied a candidate fix to app.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
