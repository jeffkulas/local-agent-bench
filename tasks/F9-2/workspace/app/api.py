import json

from app import users


def user_json(user_id):
    return json.dumps(users.get_user(user_id))
