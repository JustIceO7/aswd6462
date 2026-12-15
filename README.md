# Movie Agent API

A conversational movie assistant built with FastAPI and SQLite with SQLAlchemy. It uses structured movie data and LLM-powered responses to answer user queries. Referencing the **TMDB 5000 Movie Dataset**.

## Features
- Search movies by title, genre, actor, director, year and rating.
- Natural-language query handling.
- Tool calling to retrieve movie information from SQLite.

## Setup (Local)

1. Clone the repository.
   ```
   git clone https://github.com/JustIceO7/aswd6462.git
   ```
2. Create and activate a virtual environment.
   ```
   python -m venv venv
   ```

   ```
   venv/Scripts/activate
   ```
3. Install dependencies:

   ```
   pip install -r requirements.txt
   ```

4. Create a `.env` file using `.env.example` and add the required environment variables.
5. Start the API:

   ```
   uvicorn app.main:app --reload
   ```

### Alternative Docker Build

1.
   ```
   docker compose up --build
   ```

API documentation: `http://localhost:8000/docs`

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/chat` | Send a message to the movie agent. |
| GET | `/health` | Check API health. |

### Example Request

`POST /chat`

```json
{
  "message": "Tell me about Inception"
}
```

```json
{
  "response": "Inception was released in 2010 and directed by Christopher Nolan. It stars Leonardo DiCaprio.",
  "session_id": "example-session-id"
}
```

## Testing

Run tests using:

```
python -m pytest
```

Covering agent tool call verification and a simple end-to-end test for a valid response.

## Approach

The agent uses an LLM to interpret user queries and determine when to call the movie_search tool. The tool retrieves relevant information from SQLite, which is then used to generate a response. Database is automatically initialized and populated upon initial application run to simply the setup process.

A strong focus is placed on layered architecture and a separation of concerns, meaning database operations will only be performed through an interface exposed from the database module, LLM related tasks are the responsibility of the LLM related modules, etc. 

Current implementation provides no chat history context as such each API request will be treated as a fresh chat.  
Current implementation provides output of the agent once the full message has been built. (no streaming)   
Current implementation allows for only one LLM provider. (Gemini)