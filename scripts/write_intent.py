"""Writes an intent file by having Claude analyze the ticket/PR description
and the current PR diff.

This is the "writes intent file based on requirements" step from the Port
workflow. It calls Claude directly (no templating) given:
  --title      the PR / ticket title
  --body       the PR / ticket description (stands in for the Jira ticket
               body until this repo is wired to a real Jira ticket read)
  --pr-number  the PR number, used to name the intent file
"""
import argparse
import os
import subprocess

import anthropic

MODEL = "claude-opus-5"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True)
    parser.add_argument("--body", default="")
    parser.add_argument("--pr-number", required=True)
    args = parser.parse_args()

    diff = subprocess.run(
        ["git", "diff", "origin/main...HEAD", "--", ".", ":(exclude)intent/"],
        capture_output=True, text=True, check=True,
    ).stdout

    client = anthropic.Anthropic()
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=(
            "You are a senior engineer writing an intent document for a "
            "pull request. The intent document explains, for a reviewer, "
            "what the ticket asked for and whether the diff actually "
            "implements it. Be specific and reference real function/file "
            "names from the diff."
        ),
        messages=[{
            "role": "user",
            "content": (
                f"Ticket/PR title: {args.title}\n"
                f"Ticket/PR description:\n{args.body or '(none provided)'}\n\n"
                f"Diff against main:\n```diff\n{diff}\n```\n\n"
                "Write a concise Markdown intent document with:\n"
                "1. Requirement - one or two sentences restating the ask\n"
                "2. What changed - reference the actual function(s)/file(s) in the diff\n"
                "3. Test coverage needed - what a generated test suite should verify\n"
                "Do not add a top-level title; start directly with '## Requirement'."
            ),
        }],
    )

    intent_body = "".join(b.text for b in response.content if b.type == "text").strip()

    os.makedirs("intent", exist_ok=True)
    path = f"intent/PR-{args.pr_number}.md"
    with open(path, "w") as f:
        f.write(f"# Intent for PR #{args.pr_number}: {args.title}\n\n")
        f.write(intent_body + "\n")

    print(f"wrote {path}")


if __name__ == "__main__":
    main()
