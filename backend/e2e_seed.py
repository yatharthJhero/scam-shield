"""Creates the admin account used by the browser tests. Refuses to run in production."""

from app.core.config import get_settings
from app.create_admin import save_admin

if __name__ == "__main__":
    if get_settings().environment == "production":
        raise SystemExit("This is for tests only.")
    save_admin("e2e-reviewer", "e2e-only-password")
