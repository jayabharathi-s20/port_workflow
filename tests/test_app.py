import pytest

from app import validate_signup


def test_valid_signup():
    assert validate_signup({"email": "a@b.com", "age": 25}) is True


def test_invalid_email_rejected():
    with pytest.raises(ValueError):
        validate_signup({"email": "not-an-email", "age": 25})


def test_underage_signup_rejected():
    # Fails until DEMO-1's age check is implemented in app.py.
    with pytest.raises(ValueError):
        validate_signup({"email": "a@b.com", "age": 15})
