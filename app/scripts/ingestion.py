import csv
import json
from pathlib import Path

from ..db.base import Genre, Movie
from ..db.session import get_session_maker

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
TOP_CAST = 10

def read_csv(filename: str) -> list[dict]:
    with open(DATA_DIR / filename, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def run_ingestion() -> None:
    """
    Reads CSV information for movie data and ingests into SQL database.
    """
    with get_session_maker()() as db:
        if db.query(Movie).first():
            return

        credits = {row["movie_id"]: row for row in read_csv("tmdb_5000_credits.csv")}
        genres: dict[str, Genre] = {}

        for row in read_csv("tmdb_5000_movies.csv"):
            credit = credits[row["id"]]
            cast = json.loads(credit["cast"])
            crew = json.loads(credit["crew"])
            directors = [c["name"] for c in crew if c["job"] == "Director"]
            release_date = row["release_date"]

            movie = Movie(
                id=int(row["id"]),
                title=row["title"],
                year=int(release_date[:4]) if release_date else None,
                overview=row["overview"],
                director=", ".join(directors),
                cast=", ".join(c["name"] for c in cast[:TOP_CAST]),
                rating=float(row["vote_average"]),
            )

            for item in json.loads(row["genres"]):
                name = item["name"]
                if name not in genres:
                    genres[name] = Genre(name=name)
                movie.genres.append(genres[name])

            db.add(movie)

        db.commit()