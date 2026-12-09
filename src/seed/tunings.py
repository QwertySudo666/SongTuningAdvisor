from sqlalchemy.dialects.postgresql import insert
from sqlmodel import Session
from models.tuning import Tuning
from seed.constants import DROP_D_TUNING_ID, E_STANDARD_TUNING_ID, TEST_USER_ID_1


def seed_tunings(session: Session) -> None:
    tunings = [
        {
            "id": str(E_STANDARD_TUNING_ID),
            "creator_id": str(TEST_USER_ID_1),
            "name": "E Standard",
            "notes": [
                {"name": "E", "octave": 2},
                {"name": "A", "octave": 2},
                {"name": "D", "octave": 3},
                {"name": "G", "octave": 3},
                {"name": "B", "octave": 3},
                {"name": "E", "octave": 4}
            ]
        },
        {
            "id": str(DROP_D_TUNING_ID),
            "creator_id": str(TEST_USER_ID_1),
            "name": "Drop D",
            "notes": [
                {"name": "D", "octave": 2},
                {"name": "A", "octave": 2},
                {"name": "D", "octave": 3},
                {"name": "G", "octave": 3},
                {"name": "B", "octave": 3},
                {"name": "E", "octave": 4}
            ],
        },
    ]

    stmt = insert(Tuning).values(tunings).on_conflict_do_nothing(index_elements=["id"])
    session.connection().execute(stmt)
    session.commit()
    print("Tunings seeded!")
