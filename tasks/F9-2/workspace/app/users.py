"""User records (an in-memory stand-in for the database)."""
_USERS = {1: "Ann", 2: "Bea", 3: "Cy"}


def get_user(user_id):
    """The user with this id, as a dict; KeyError if there is none."""
    return {"id": user_id, "name": _USERS[user_id]}


def get_user_count():
    return len(_USERS)


def all_ids():
    return sorted(_USERS)
