from sqlmodel import select

from models.user import User
from repositories.db_config import SessionDep


class UserRepository:
    def __init__(self, session: SessionDep):
        self.session = session

    def get_by_id(self, user_id: str) -> User | None:
        return self.session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email)
        return self.session.exec(statement).first()

    def add(self, user: User) -> User:
        self.session.add(user)
        return user
