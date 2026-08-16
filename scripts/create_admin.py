"""
Secure way to create an admin or super_admin account.

This deliberately does NOT go through the public /api/auth/register
endpoint (which always forces role="user"). Run it directly on the
server / your own machine, where only someone with file & DB access
can invoke it — never expose this logic over HTTP.

Usage:
    python -m scripts.create_admin
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from getpass import getpass

from app.core.database import SessionLocal, Base, engine
from app.core.security import hash_password
from app.models.user import User, UserRole


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        print("=== Create Admin / Super Admin account ===")
        name = input("Name: ").strip()
        email = input("Email: ").strip()
        password = getpass("Password (min 8 chars): ")

        if len(password) < 8:
            print("Password must be at least 8 characters.")
            return

        role_choice = input("Role (admin/super_admin) [admin]: ").strip() or "admin"
        if role_choice not in ("admin", "super_admin"):
            print("Invalid role. Must be 'admin' or 'super_admin'.")
            return

        if db.query(User).filter(User.email == email).first():
            print(f"A user with email {email} already exists.")
            return

        user = User(
            name=name,
            email=email,
            hashed_password=hash_password(password),
            role=UserRole(role_choice),
        )
        db.add(user)
        db.commit()
        print(f"Created {role_choice} account for {email}.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
