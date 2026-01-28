# Pokemon Ability API
## Flip Data Engineer - Technical Test

Simple FastAPI app to fetch Pokemon ability data from PokeAPI and store it in PostgreSQL.

## Data Architecture

![Data Architecture Diagram](docs/data_diagram.jpg)

📄 **More detail:** [PokeAPI Data Architecture Documentation (PDF)](docs/PokeAPI_Data_Architecture_Documentation.pdf)

## What it does

1. Receives a request with `pokemon_ability_id`
2. Fetches ability data from PokeAPI
3. Normalizes the effect entries
4. Stores them in PostgreSQL database
5. Returns the data along with list of Pokemon that have this ability

## Quick Start

### Using Docker (easiest way)

```bash
docker-compose up -d
```

This starts both the API and PostgreSQL database. API will be available at http://localhost:8000

### Manual Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or .\venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Make sure PostgreSQL is running and create database
# Update .env file with your database credentials

# Run the app
uvicorn app.main:app --reload
```

## API Usage

### Main Endpoint

**POST /pokemon-ability**

Fetch and store a Pokemon ability.

```bash
curl -X POST http://localhost:8000/pokemon-ability \
  -H "Content-Type: application/json" \
  -d '{"pokemon_ability_id": "150"}'
```

Example response:
```json
{
  "raw_id": "a1b2c3d4e5f6g",
  "user_id": "1234567",
  "returned_entries": [
    {
      "effect": "This Pokemon transforms into a random opponent...",
      "language": {"name": "en", "url": "https://pokeapi.co/api/v2/language/9/"},
      "short_effect": "Transforms upon entering battle."
    }
  ],
  "pokemon_list": ["ditto"]
}
```

### Other Endpoints

- `GET /` - API info
- `GET /entries` - View stored entries
- `GET /health` - Health check
- `GET /docs` - Swagger UI documentation

## Project Structure

```
app/
├── main.py       # API endpoints and business logic
├── database.py   # Database connection
├── models.py     # SQLAlchemy models
└── schemas.py    # Pydantic schemas
```

## Database

Uses PostgreSQL with a single table `effect_entries`:

| Column | Type | Description |
|--------|------|-------------|
| id | int | Primary key |
| raw_id | varchar(13) | Random identifier |
| user_id | varchar(7) | Random user ID |
| pokemon_ability_id | int | Ability ID from PokeAPI |
| effect | text | Full effect description |
| language | text | Language info as JSON |
| language_name | varchar(10) | Language code (en, de, etc) |
| short_effect | text | Short description |

Has unique constraint on `(pokemon_ability_id, language_name)` to prevent duplicates.

## Environment Variables

Create a `.env` file:

```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=pokemon_db
DB_USER=postgres
DB_PASSWORD=postgres
```

## Tech Stack

- **FastAPI** - Web framework
- **PostgreSQL** - Database
- **SQLAlchemy** - ORM
- **httpx** - HTTP client for calling PokeAPI
- **Docker** - Containerization
