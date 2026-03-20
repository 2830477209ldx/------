"""
Pytest fixtures for Ikaros tests.
"""

import pytest
import numpy as np

from ikaros.core.personality import PersonalityMatrix, PersonalityConstraints
from ikaros.core.personality.tensor import PersonalityTensor
from ikaros.core.knowledge import KnowledgeGraph, EmotionVector
from ikaros.core.memory import ShortTermMemory, LongTermMemory, EmotionalMemory


@pytest.fixture
def personality_matrix():
    return PersonalityMatrix()


@pytest.fixture
def personality_tensor():
    return PersonalityTensor()


@pytest.fixture
def personality_constraints():
    return PersonalityConstraints()


@pytest.fixture
def knowledge_graph():
    return KnowledgeGraph("test")


@pytest.fixture
def emotion_vector():
    return EmotionVector()


@pytest.fixture
def short_term_memory():
    return ShortTermMemory()


@pytest.fixture
def long_term_memory():
    return LongTermMemory("test")


@pytest.fixture
def emotional_memory():
    return EmotionalMemory("test")
