from sqlalchemy import Column, Float, ForeignKey, Integer, String, Table, Text
from sqlalchemy.orm import DeclarativeBase, relationship

class Base(DeclarativeBase):
    pass

movie_genres = Table(
    "movie_genres",
    Base.metadata,
    Column("movie_id", Integer, ForeignKey("movies.id"), primary_key=True),
    Column("genre_id", Integer, ForeignKey("genres.id"), primary_key=True),
)

class Movie(Base):
    """
    Represents a movie and its associated information.
    """
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False, index=True)
    year = Column(Integer, nullable=True, index=True)
    overview = Column(Text, nullable=True)
    director = Column(String, nullable=True)
    cast = Column(Text, nullable=True)
    rating = Column(Float, nullable=True)

    genres = relationship("Genre", secondary=movie_genres, back_populates="movies")

class Genre(Base):
    """
    Represents a movie genre and its associated movies.
    """
    __tablename__ = "genres"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False, unique=True)

    movies = relationship("Movie", secondary=movie_genres, back_populates="genres")