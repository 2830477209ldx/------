"""
Ikaros Personality System

A personality system for Ikaros AI assistant.
"""

__version__ = "0.1.0"
__author__ = "Ikaros Team"

from ikaros.core.personality import (
    PersonalityMatrix,
    PersonalityConstraints,
)
from ikaros.core.knowledge import KnowledgeGraph, EmotionVector
from ikaros.personality_engine import IkarosPersonalityEngine

__all__ = [
    "PersonalityMatrix",
    "PersonalityConstraints",
    "KnowledgeGraph",
    "EmotionVector",
    "IkarosPersonalityEngine",
]
