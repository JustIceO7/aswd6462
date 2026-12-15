from ..db.repository import MovieRepository
from ..llm.agent import MovieAgent

from ..db.session import get_session_maker

movie_repository = MovieRepository(get_session_maker()())

_movie_agent = None

def get_movie_agent() -> MovieAgent:
    """
    Returns the shared MovieAgent instance, creating it if necessary.
    """
    global _movie_agent
    if _movie_agent is None:
        _movie_agent = MovieAgent(movie_repository)
    return _movie_agent