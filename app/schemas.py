"""
Pydantic schemas for request/response validation
"""

from pydantic import BaseModel
from typing import List, Optional, Any


class AbilityRequest(BaseModel):
    """Request body for /pokemon-ability endpoint"""
    raw_id: Optional[str] = None
    user_id: Optional[str] = None
    pokemon_ability_id: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "raw_id": "7dsa8d7sa9dsa",
                "user_id": "5199434",
                "pokemon_ability_id": "150"
            }
        }


class EffectEntryOut(BaseModel):
    """Effect entry in response"""
    effect: str
    language: Any  # dict with name and url
    short_effect: str


class AbilityResponse(BaseModel):
    """Response from /pokemon-ability endpoint"""
    raw_id: str
    user_id: str
    returned_entries: List[EffectEntryOut]
    pokemon_list: List[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "raw_id": "7dsa8d7sa9dsa",
                "user_id": "5199434",
                "returned_entries": [
                    {
                        "effect": "This Pokemon transforms...",
                        "language": {"name": "en", "url": "https://pokeapi.co/api/v2/language/9/"},
                        "short_effect": "Transforms upon entering battle."
                    }
                ],
                "pokemon_list": ["ditto"]
            }
        }
