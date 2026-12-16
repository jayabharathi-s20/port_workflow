"""Tiny signup validator used as the demo target for the Port.io workflow.

Jira ticket DEMO-1 asks for an age check (must be 18+) to be added here.
That check is intentionally missing so the QE step in the demo has a real
failing test to catch, and the self-healing agent has a real bug to patch.
"""


def validate_signup(payload):
    email = payload.get("email", "")
    age = payload.get("age", 0)

    if "@" not in email:
        raise ValueError("invalid email")

    # TODO (DEMO-1): reject signups where age < 18

    return True
