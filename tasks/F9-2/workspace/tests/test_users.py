from app import users
from app.users import get_user


def test_get_user():
    assert get_user(1) == {"id": 1, "name": "Ann"}


def test_count():
    assert users.get_user_count() == 3
