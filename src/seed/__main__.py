import typer
from sqlmodel import Session

from repositories.db_config import engine
from seed.tunings import seed_tunings
from seed.users import seed_users

app = typer.Typer()


@app.command()
def tunings():
  with Session(engine) as session:
    seed_tunings(session)


@app.command()
def users():
  with Session(engine) as session:
    seed_users(session)


@app.command()
def all():
  with Session(engine) as session:
    seed_users(session)
    seed_tunings(session)


if __name__ == "__main__":
  app()

# uv run python -m seed all
# uv run python -m seed tunings
# uv run python -m seed users
