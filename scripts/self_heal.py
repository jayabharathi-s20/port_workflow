"""Patches the known bug in app.py: adds the missing age check.

Exits 0 if a fix was applied (or was already present), 1 if the known
marker wasn't found (so the workflow can tell Port the fix failed and a
human review is needed).
"""
import sys

MARKER = "    # TODO (DEMO-1): reject signups where age < 18\n"
FIX = (
    "    if age < 18:\n"
    "        raise ValueError(\"underage\")\n"
)


def main():
    with open("app.py") as f:
        content = f.read()

    if "if age < 18:" in content:
        print("fix already applied")
        return 0

    if MARKER not in content:
        print("could not locate fix marker", file=sys.stderr)
        return 1

    content = content.replace(MARKER, FIX)
    with open("app.py", "w") as f:
        f.write(content)

    print("applied age check fix")
    return 0


if __name__ == "__main__":
    sys.exit(main())
