"""Writes an intent file describing what the AI agent plans to change.

In a real setup this would be produced by an LLM reading the Jira ticket.
For the demo it just templates the inputs so Port has a real artifact to
link back to the ticket.
"""
import argparse
import os


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--key", required=True)
    parser.add_argument("--summary", required=True)
    args = parser.parse_args()

    os.makedirs("intent", exist_ok=True)
    path = f"intent/{args.key}.md"
    with open(path, "w") as f:
        f.write(f"# Intent for {args.key}\n\n")
        f.write(f"**Requirement:** {args.summary}\n\n")
        f.write("## Planned change\n")
        f.write("- Add an age >= 18 check to `validate_signup` in `app.py`\n")
        f.write("- Raise `ValueError('underage')` when the check fails\n")

    print(f"wrote {path}")


if __name__ == "__main__":
    main()
