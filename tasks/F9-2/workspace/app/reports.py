from app import users


def summary():
    first = users.get_user(users.all_ids()[0])["name"]
    return f"{users.get_user_count()} users; first: {first}"
