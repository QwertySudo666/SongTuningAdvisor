from sqlalchemy.dialects.postgresql import insert
from sqlmodel import Session

from core.security import hash_password
from models.user import User
from seed.constants import TEST_USER_ID_1, TEST_USER_ID_2

# Local development credentials only. Never use these outside a dev database.
TEST_USER_PASSWORD = "password123"
TEST_USER_1_EMAIL = "alex@example.com"
TEST_USER_2_EMAIL = "sam@example.com"


def seed_users(session: Session) -> None:
    users_to_seed = [
        {
            "id": str(TEST_USER_ID_1),
            "email": TEST_USER_1_EMAIL,
            "hashed_password": hash_password(TEST_USER_PASSWORD),
            "name": "Alex",
            "is_active": True,
        },
        {
            "id": str(TEST_USER_ID_2),
            "email": TEST_USER_2_EMAIL,
            "hashed_password": hash_password(TEST_USER_PASSWORD),
            "name": "Sam",
            "is_active": True,
        },
    ]

    stmt = insert(User).values(users_to_seed)
    stmt = stmt.on_conflict_do_update(
        index_elements=["id"],
        set_={
            "email": stmt.excluded.email,
            "hashed_password": stmt.excluded.hashed_password,
            "name": stmt.excluded.name,
            "is_active": stmt.excluded.is_active,
        },
    )
    session.connection().execute(stmt)
    session.commit()
    print(
        f"Seeded users {TEST_USER_ID_1} ({TEST_USER_1_EMAIL}) and "
        f"{TEST_USER_ID_2} ({TEST_USER_2_EMAIL}); "
        f"password: {TEST_USER_PASSWORD}"
    )
