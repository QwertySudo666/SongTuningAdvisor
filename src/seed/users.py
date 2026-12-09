from sqlalchemy.dialects.postgresql import insert
from sqlmodel import Session

from models.user import User
from seed.constants import TEST_USER_ID_1, TEST_USER_ID_2


def seed_users(session: Session) -> None:
    users_to_seed = [
        {"id": str(TEST_USER_ID_1)},
        {"id": str(TEST_USER_ID_2)},
    ]

    stmt = (
        insert(User)
        .values(users_to_seed)
        .on_conflict_do_nothing(index_elements=["id"])
    )
    session.connection().execute(stmt)
    session.commit()
    print(f"Users {TEST_USER_ID_1}, {TEST_USER_ID_2} seeded!")
