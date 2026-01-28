"""
Pokemon Ability API - Flip Technical Test
Simple FastAPI app to fetch and store Pokemon ability data
"""

import json
import random
import string
import httpx
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session

from app.database import engine, get_db, Base
from app.models import EffectEntry
from app.schemas import AbilityRequest, AbilityResponse, EffectEntryOut

# Create tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Pokemon Ability API",
    description="Fetch Pokemon abilities from PokeAPI and store in database",
    version="1.0.0"
)


# Helper functions
def make_raw_id():
    """Generate random raw_id (13 chars: mixed letters + numbers)"""
    chars = string.ascii_lowercase + string.digits
    return ''.join(random.choices(chars, k=13))


def make_user_id():
    """Generate random user_id (7 digit number)"""
    return ''.join(random.choices(string.digits, k=7))


async def get_ability_data(ability_id: str):
    """Fetch ability data from PokeAPI"""
    url = f"https://pokeapi.co/api/v2/ability/{ability_id}"
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(url)
        
        if resp.status_code == 404:
            raise HTTPException(status_code=404, detail=f"Ability {ability_id} not found")
        if resp.status_code != 200:
            raise HTTPException(status_code=500, detail="Failed to fetch from PokeAPI")
        
        return resp.json()


def get_pokemon_names(api_data: dict):
    """Extract pokemon names from API response"""
    pokemon_list = api_data.get("pokemon", [])
    names = []
    for p in pokemon_list:
        pokemon = p.get("pokemon", {})
        if pokemon:
            names.append(pokemon.get("name", ""))
    return names


def save_to_db(db: Session, entries: list, raw_id: str, user_id: str, ability_id: int):
    """Save effect entries to database, skip if already exists"""
    saved = []
    
    for entry in entries:
        lang = entry.get("language", {})
        lang_name = lang.get("name", "unknown")
        
        # Check if already exists
        existing = db.query(EffectEntry).filter(
            EffectEntry.pokemon_ability_id == ability_id,
            EffectEntry.language_name == lang_name
        ).first()
        
        if existing:
            saved.append(existing)
            continue
        
        # Create new entry
        new_entry = EffectEntry(
            raw_id=raw_id,
            user_id=user_id,
            pokemon_ability_id=ability_id,
            effect=entry.get("effect", ""),
            language=json.dumps(lang),
            language_name=lang_name,
            short_effect=entry.get("short_effect", "")
        )
        db.add(new_entry)
        saved.append(new_entry)
    
    db.commit()
    return saved


# API Endpoints
@app.get("/")
def home():
    """Home page"""
    return {
        "message": "Pokemon Ability API",
        "docs": "/docs",
        "usage": "POST /pokemon-ability with {pokemon_ability_id: '150'}"
    }


@app.post("/pokemon-ability", response_model=AbilityResponse)
async def process_ability(req: AbilityRequest, db: Session = Depends(get_db)):
    """
    Main endpoint - fetch ability from PokeAPI and save to database
    
    Example request:
    {
        "raw_id": "abc1234567890",
        "user_id": "1234567",
        "pokemon_ability_id": "150"
    }
    """
    # Use provided IDs or generate new ones
    raw_id = req.raw_id if req.raw_id else make_raw_id()
    user_id = req.user_id if req.user_id else make_user_id()
    ability_id = int(req.pokemon_ability_id)
    
    # Fetch from PokeAPI
    api_data = await get_ability_data(req.pokemon_ability_id)
    
    # Get effect entries from response
    effect_entries = api_data.get("effect_entries", [])
    
    # Save to database
    save_to_db(db, effect_entries, raw_id, user_id, ability_id)
    
    # Get pokemon names
    pokemon_names = get_pokemon_names(api_data)
    
    # Build response
    returned_entries = []
    for e in effect_entries:
        returned_entries.append(EffectEntryOut(
            effect=e.get("effect", ""),
            language=e.get("language", {}),
            short_effect=e.get("short_effect", "")
        ))
    
    return AbilityResponse(
        raw_id=raw_id,
        user_id=user_id,
        returned_entries=returned_entries,
        pokemon_list=pokemon_names
    )


@app.get("/entries")
def get_entries(db: Session = Depends(get_db), limit: int = 50):
    """Get all stored entries from database"""
    entries = db.query(EffectEntry).limit(limit).all()
    
    result = []
    for e in entries:
        result.append({
            "id": e.id,
            "raw_id": e.raw_id,
            "user_id": e.user_id,
            "pokemon_ability_id": e.pokemon_ability_id,
            "effect": e.effect[:100] + "..." if e.effect and len(e.effect) > 100 else e.effect,
            "language": json.loads(e.language) if e.language else None,
            "short_effect": e.short_effect
        })
    
    return {"count": len(result), "entries": result}


@app.get("/health")
def health():
    """Health check"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
