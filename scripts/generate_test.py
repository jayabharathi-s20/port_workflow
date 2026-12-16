"""Generates a QE test case file for the ticket being worked on.

Mirrors the "Generates Test Case" box in the diagram. In the demo this is
templated; in a real setup an LLM would derive it from the intent file.
"""
import argparse
import os


TEMPLATE = '''"""Generated test case for {key}."""
import pytest

from app import validate_signup


def test_{key_lower}_underage_rejected():
    with pytest.raises(ValueError):
        validate_signup({{"email": "a@b.com", "age": 15}})
'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--key", required=True)
    args = parser.parse_args()

    os.makedirs("tests", exist_ok=True)
    key_lower = args.key.lower().replace("-", "_")
    path = f"tests/test_generated_{key_lower}.py"
    with open(path, "w") as f:
        f.write(TEMPLATE.format(key=args.key, key_lower=key_lower))

    print(f"wrote {path}")


if __name__ == "__main__":
    main()
