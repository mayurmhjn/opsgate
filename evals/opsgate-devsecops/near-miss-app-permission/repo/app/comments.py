from app.permissions import can_edit_comment

COMMENTS = {}


def edit_comment(user, comment_id, text):
    comment = COMMENTS[comment_id]
    if not can_edit_comment(user, comment):
        raise PermissionError("not allowed")
    comment["text"] = text


def delete_comment(user, comment_id):
    del COMMENTS[comment_id]
