def can_edit_comment(user, comment):
    return user["id"] == comment["author_id"] or user["role"] == "admin"


def can_view_comment(user, comment):
    return True
