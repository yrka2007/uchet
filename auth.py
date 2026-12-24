from database import Database


class Auth:
    def __init__(self, db: Database):
        self.db = db

    def login(self, login, password):
        rows = self.db.query(
            """SELECT u.user_id, u.role_id, u.full_name, u.is_blocked, r.role_name
               FROM user_account u JOIN role r ON r.role_id = u.role_id
               WHERE u.login=%s AND u.password_hash=%s""",
            (login, password),
        )
        if not rows:
            return None
        user = rows[0]
        if user["is_blocked"]:
            return None
        return user