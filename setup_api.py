"""Run migrations and bootstrap an administrator from a trusted terminal."""
import secrets

from alembic import command
from alembic.config import Config

from src.database import SessionLocal
from src.models import APIKey


def main():
    command.upgrade(Config("alembic.ini"), "head")
    with SessionLocal.begin() as db:
        if db.query(APIKey).filter_by(role="admin", is_active=True).first():
            print("An active administrator already exists.")
            return
        token = f"stk_{secrets.token_urlsafe(32)}"
        db.add(APIKey(key=token, name="Initial Admin Key", role="admin"))
    print("Save this administrator key securely. It will only be displayed once.")
    print(token)


if __name__ == "__main__":
    main()
