from typing import Sequence

from sqlalchemy import text
from sqlmodel import select, Session

from models.tuning import Tuning
from repositories.db_config import SessionDep
from schemas.stats import UserTuningStatsResponse


class TuningRepository:
    def __init__(self, session: SessionDep):
        self.session = session

    def save(self, db_tuning, session: Session):
        session.add(db_tuning)

    def get_by_id(self, session: Session, tuning_id: str) -> Tuning | None:
        return session.get(Tuning, tuning_id)

    def fetch_all(self, session: Session):
        return session.exec(select(Tuning)).all()

    def get_user_tuning_stats(
            self, session: Session, user_id: str
    ) -> Sequence[UserTuningStatsResponse]:
        query = text("""
                SELECT
                    t.id AS tuning_id,
                    t.name AS tuning_name,
                    COUNT(s.id) AS songs,
                    CAST(
                        ROUND(
                            (COUNT(s.id) * 100.0) / NULLIF(SUM(COUNT(s.id)) OVER (), 0)
                        ) AS INTEGER
                    ) AS percent
                FROM user_songs us
                JOIN songs s ON s.id = us.song_id
                JOIN tunings t ON t.id = s.tuning_id
                WHERE us.user_id = :user_id
                GROUP BY t.id, t.name
                ORDER BY songs DESC, t.name ASC
                """)
        raw_results = (
            session.connection().execute(query, {"user_id": user_id}).mappings().all()
        )

        return [UserTuningStatsResponse(**row) for row in raw_results]
