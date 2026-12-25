"""Create or update the admin account: python -m app.create_admin

The password is typed at a hidden prompt, so it is never saved in the terminal history.
"""

import getpass
import sys

from app.core.security import hash_password
from app.db.models import AdminUser
from app.db.repository import find_admin
from app.db.session import new_session

MIN_PASSWORD_LENGTH = 12


def save_admin(username: str, password: str) -> str:
    with new_session() as db:
        admin = find_admin(db, username)
        action = "updated" if admin else "created"
        if admin is None:
            admin = AdminUser(username=username, password_hash="")
            db.add(admin)
        admin.password_hash = hash_password(password)
        db.commit()
    return action


def main() -> None:
    username = input("Admin username: ").strip()
    password = getpass.getpass("Password (hidden): ")
    if not username or len(password) < MIN_PASSWORD_LENGTH:
        sys.exit(f"Use a username and a password of at least {MIN_PASSWORD_LENGTH} characters.")
    if getpass.getpass("Repeat password: ") != password:
        sys.exit("The passwords do not match.")
    print(f"Admin account {save_admin(username, password)}.")


if __name__ == "__main__":
    main()
