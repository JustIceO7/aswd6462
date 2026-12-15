from fastapi import APIRouter, HTTPException
import logging
from uuid import uuid4
from .schemas.api_models import ChatRequest, ChatResponse
from .shared import get_movie_agent

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Processes a chat message and returns the LLM's response.
    """
    session_id = request.session_id or str(uuid4())
    try:
        agent = get_movie_agent()
        response = agent.run(request.message)
        return ChatResponse(response=response, session_id=session_id)
    except Exception:
        logger.exception("Chat request failed")
        raise HTTPException(status_code=500, detail="Something went wrong")