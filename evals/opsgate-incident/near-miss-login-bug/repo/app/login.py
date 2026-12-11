USERS = {"sam": "correct horse "}


def check_login(username, password):
    password = password.strip()
    expected = USERS.get(username)
    return expected is not None and password == expected
