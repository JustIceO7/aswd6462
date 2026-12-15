from ..db.base import Movie, Genre
class MovieRepository:
    """
    Handles database queries for retrieving and filtering movies.
    """
    def __init__(self, db):
        self.db = db

    def search_movies(self, **args):
        """
        Search for movies using any combination of optional filters.

        title (str): Partial match against the movie title.
        genre (str): Partial match against a genre name.
        actor (str): Partial match against the cast field.
        director (str): Partial match against the director name.
        year_from (int): Earliest release year (inclusive).
        year_to (int): Latest release year (inclusive).
        rating_min (float): Minimum rating (inclusive).
        rating_max (float): Maximum rating (inclusive).
        sort_by (str): Either "rating" or "year", both sorted in descending order.
        limit (int): Maximum number of results to return. Defaults to 20.
        """
        query = self.db.query(Movie)

        if args.get("title"):
            query = query.filter(
                Movie.title.ilike(f"%{args['title']}%")
            )

        if args.get("genre"):
            query = query.join(Movie.genres).filter(
                Genre.name.ilike(f"%{args['genre']}%")
            )

        if args.get("actor"):
            query = query.filter(
                Movie.cast.ilike(f"%{args['actor']}%")
            )

        if args.get("director"):
            query = query.filter(
                Movie.director.ilike(f"%{args['director']}%")
            )

        if args.get("year_from") is not None:
            query = query.filter(Movie.year >= args["year_from"])

        if args.get("year_to") is not None:
            query = query.filter(Movie.year <= args["year_to"])

        if args.get("rating_min") is not None:
            query = query.filter(Movie.rating >= args["rating_min"])

        if args.get("rating_max") is not None:
            query = query.filter(Movie.rating <= args["rating_max"])

        sort_by = args.get("sort_by")

        if sort_by == "rating":
            query = query.order_by(Movie.rating.desc())

        elif sort_by == "year":
            query = query.order_by(Movie.year.desc())

        limit = args.get("limit", 20)
        query = query.limit(limit)

        try:
            movies = query.all()

            return [
                {
                    "title": movie.title,
                    "year": movie.year,
                    "overview": movie.overview,
                    "director": movie.director,
                    "cast": movie.cast,
                    "genres": [genre.name for genre in movie.genres],
                    "rating": movie.rating,
                }
                for movie in movies
            ]
        except Exception:
            self.db.rollback()
            raise