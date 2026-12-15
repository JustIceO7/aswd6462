"""
Tests that the search movies tool used by the MovieAgent works as expected.
"""
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base, Movie, Genre
from app.db.repository import MovieRepository

@pytest.fixture
def repository():
    """
    Sample database mock.
    """
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(engine)

    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()

    action = Genre(name="Action")
    sci_fi = Genre(name="Sci-Fi")
    crime = Genre(name="Crime")
    adventure = Genre(name="Adventure")
    drama = Genre(name="Drama")
    romance = Genre(name="Romance")

    inception = Movie(
        title="Inception",
        year=2010,
        director="Christopher Nolan",
        cast="Leonardo DiCaprio, Joseph Gordon-Levitt",
        rating=8.8,
        genres=[action, sci_fi],
    )

    dark_knight = Movie(
        title="The Dark Knight",
        year=2008,
        director="Christopher Nolan",
        cast="Christian Bale, Heath Ledger",
        rating=9.0,
        genres=[action, crime],
    )

    interstellar = Movie(
        title="Interstellar",
        year=2014,
        director="Christopher Nolan",
        cast="Matthew McConaughey",
        rating=8.6,
        genres=[adventure, sci_fi],
    )

    titanic = Movie(
        title="Titanic",
        year=1997,
        director="James Cameron",
        cast="Leonardo DiCaprio, Kate Winslet",
        rating=7.9,
        genres=[drama, romance],
    )

    db.add_all([inception, dark_knight, interstellar, titanic])
    db.commit()

    yield MovieRepository(db)

    db.close()
    Base.metadata.drop_all(engine)
    engine.dispose()

def test_search_by_title(repository):
    results = repository.search_movies(title="inception")

    assert len(results) == 1
    assert results[0]["title"] == "Inception"

def test_search_by_genre(repository):
    results = repository.search_movies(genre="Action")

    assert {movie["title"] for movie in results} == {
        "Inception",
        "The Dark Knight",
    }

def test_search_by_actor(repository):
    results = repository.search_movies(actor="Leonardo DiCaprio")

    assert {movie["title"] for movie in results} == {
        "Inception",
        "Titanic",
    }

def test_search_by_director(repository):
    results = repository.search_movies(director="Christopher Nolan")

    assert len(results) == 3

def test_search_by_year_range(repository):
    results = repository.search_movies(year_from=2008, year_to=2010)

    assert {movie["title"] for movie in results} == {
        "Inception",
        "The Dark Knight",
    }

def test_search_by_rating_range(repository):
    results = repository.search_movies(rating_min=8.5, rating_max=9.0)

    assert len(results) == 3

def test_sort_by_rating(repository):
    results = repository.search_movies(sort_by="rating")

    ratings = [movie["rating"] for movie in results]

    assert ratings == sorted(ratings, reverse=True)

def test_sort_by_year(repository):
    results = repository.search_movies(sort_by="year")

    years = [movie["year"] for movie in results]

    assert years == sorted(years, reverse=True)

def test_limit_results(repository):
    results = repository.search_movies(limit=2)

    assert len(results) == 2

def test_search_no_results(repository):
    results = repository.search_movies(title="Avatar")

    assert results == []
