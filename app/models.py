"""
Database models for storing Pokemon ability data
"""

from sqlalchemy import Column, Integer, String, Text, UniqueConstraint
from app.database import Base


class EffectEntry(Base):
    """
    Stores effect entries from Pokemon abilities
    
    Each ability can have multiple entries (one per language)
    We use unique constraint to avoid duplicates
    """
    __tablename__ = "effect_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    raw_id = Column(String(13))
    user_id = Column(String(7))
    pokemon_ability_id = Column(Integer, index=True)
    effect = Column(Text)
    language = Column(Text)  # JSON string
    language_name = Column(String(10))
    short_effect = Column(Text)

    # Prevent duplicate entries for same ability + language
    __table_args__ = (
        UniqueConstraint('pokemon_ability_id', 'language_name', name='unique_ability_lang'),
    )
