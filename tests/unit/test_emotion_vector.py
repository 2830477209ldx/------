"""
Tests for EmotionVector.
"""

import pytest
import numpy as np
from datetime import datetime

from ikaros.core.knowledge.emotion_vector import (
    EmotionVector,
    EmotionDimension,
    EmotionState,
    FusionConfig,
)


class TestEmotionVectorBasics:
    @pytest.fixture
    def vector(self) -> EmotionVector:
        return EmotionVector()
    
    @pytest.fixture
    def custom_vector(self) -> EmotionVector:
        return EmotionVector(initial_values={
            "joy": 0.8,
            "sadness": 0.1,
            "anger": 0.2,
            "fear": 0.1,
            "surprise": 0.5,
            "disgust": 0.1,
            "trust": 0.7,
            "anticipation": 0.6,
        })
    
    def test_initial_values(self, vector: EmotionVector):
        assert vector["joy"] == 0.5
        assert vector["sadness"] == 0.2
        assert vector["anger"] == 0.1
        assert vector["fear"] == 0.1
    
    def test_custom_initial_values(self, custom_vector: EmotionVector):
        assert custom_vector["joy"] == 0.8
        assert custom_vector["sadness"] == 0.1
        assert custom_vector["trust"] == 0.7
    
    def test_length(self, vector: EmotionVector):
        assert len(vector) == 8
    
    def test_get_value(self, vector: EmotionVector):
        assert vector.get_value("joy") == 0.5
        assert vector.get_value("sadness") == 0.2
    
    def test_set_value(self, vector: EmotionVector):
        result = vector.set_value("joy", 0.9)
        assert result == 0.9
        assert vector["joy"] == 0.9
    
    def test_set_value_clamped(self, vector: EmotionVector):
        result = vector.set_value("joy", 1.5)
        assert result == 1.0
        
        result = vector.set_value("joy", -0.1)
        assert result == 0.0
    
    def test_get_all_values(self, vector: EmotionVector):
        values = vector.get_all_values()
        
        assert len(values) == 8
        assert "joy" in values
        assert "sadness" in values
        assert all(0 <= v <= 1 for v in values.values())
    
    def test_set_all_values(self, vector: EmotionVector):
        results = vector.set_all_values({
            "joy": 0.7,
            "sadness": 0.3,
        })
        
        assert results["joy"] == 0.7
        assert results["sadness"] == 0.3
    
    def test_unknown_dimension_raises(self, vector: EmotionVector):
        with pytest.raises(KeyError):
            _ = vector["unknown"]
        
        with pytest.raises(KeyError):
            vector.set_value("unknown", 0.5)


class TestEmotionVectorAnalysis:
    @pytest.fixture
    def vector(self) -> EmotionVector:
        return EmotionVector(initial_values={
            "joy": 0.8,
            "sadness": 0.1,
            "anger": 0.2,
            "fear": 0.1,
            "surprise": 0.4,
            "disgust": 0.1,
            "trust": 0.7,
            "anticipation": 0.5,
        })
    
    def test_get_primary_emotion(self, vector: EmotionVector):
        primary, intensity = vector.get_primary_emotion()
        
        assert primary == "joy"
        assert intensity == 0.8
    
    def test_get_secondary_emotions(self, vector: EmotionVector):
        secondary = vector.get_secondary_emotions(threshold=0.3)
        
        assert len(secondary) > 0
        assert all(v >= 0.3 for _, v in secondary)
    
    def test_get_intensity(self, vector: EmotionVector):
        intensity = vector.get_intensity()
        
        assert intensity > 0
        assert isinstance(intensity, float)
    
    def test_get_valence(self, vector: EmotionVector):
        valence = vector.get_valence()
        
        assert isinstance(valence, float)
    
    def test_get_arousal(self, vector: EmotionVector):
        arousal = vector.get_arousal()
        
        assert isinstance(arousal, float)


class TestEmotionVectorFusion:
    @pytest.fixture
    def vector_a(self) -> EmotionVector:
        return EmotionVector(initial_values={"joy": 0.8, "sadness": 0.1})
    
    @pytest.fixture
    def vector_b(self) -> EmotionVector:
        return EmotionVector(initial_values={"joy": 0.4, "sadness": 0.6})
    
    def test_fuse_weighted(self, vector_a: EmotionVector, vector_b: EmotionVector):
        fused = vector_a.fuse(vector_b, weight=0.5, method="weighted")
        
        assert 0.4 < fused["joy"] < 0.8
        assert 0.1 < fused["sadness"] < 0.6
    
    def test_fuse_attention(self, vector_a: EmotionVector, vector_b: EmotionVector):
        fused = vector_a.fuse(vector_b, weight=0.5, method="attention")
        
        assert 0 <= fused["joy"] <= 1
        assert 0 <= fused["sadness"] <= 1
    
    def test_fuse_context(self, vector_a: EmotionVector, vector_b: EmotionVector):
        fused = vector_a.fuse(vector_b, weight=0.5, method="context")
        
        assert 0 <= fused["joy"] <= 1
        assert 0 <= fused["sadness"] <= 1
    
    def test_fuse_different_weights(self, vector_a: EmotionVector, vector_b: EmotionVector):
        fused_25 = vector_a.fuse(vector_b, weight=0.25)
        fused_75 = vector_a.fuse(vector_b, weight=0.75)
        
        assert fused_25["joy"] > fused_75["joy"]


class TestEmotionVectorOperations:
    @pytest.fixture
    def vector(self) -> EmotionVector:
        return EmotionVector(initial_values={"joy": 0.6, "sadness": 0.3})
    
    def test_normalize(self, vector: EmotionVector):
        normalized = vector.normalize()
        
        assert isinstance(normalized, EmotionVector)
    
    def test_decay(self, vector: EmotionVector):
        vector.set_value("joy", 0.9)
        
        decayed = vector.decay(rate=0.5)
        
        assert decayed["joy"] < 0.9
    
    def test_amplify(self, vector: EmotionVector):
        amplified = vector.amplify(factor=1.5)
        
        assert amplified["joy"] >= vector["joy"]
    
    def test_suppress(self, vector: EmotionVector):
        suppressed = vector.suppress(factor=0.5)
        
        assert suppressed["joy"] <= vector["joy"]
    
    def test_shift(self, vector: EmotionVector):
        shifted = vector.shift("joy", "sadness", amount=0.2)
        
        assert shifted["joy"] < vector["joy"]
        assert shifted["sadness"] > vector["sadness"]
    
    def test_balance_opposites(self):
        vector = EmotionVector(initial_values={
            "joy": 0.8,
            "sadness": 0.7,
        })
        
        balanced = vector.balance_opposites()
        
        assert balanced["joy"] + balanced["sadness"] <= 1.0


class TestEmotionVectorArithmetic:
    @pytest.fixture
    def vector_a(self) -> EmotionVector:
        return EmotionVector(initial_values={"joy": 0.6})
    
    @pytest.fixture
    def vector_b(self) -> EmotionVector:
        return EmotionVector(initial_values={"joy": 0.3})
    
    def test_addition(self, vector_a: EmotionVector, vector_b: EmotionVector):
        result = vector_a + vector_b
        
        assert result["joy"] == pytest.approx(0.9)
    
    def test_subtraction(self, vector_a: EmotionVector, vector_b: EmotionVector):
        result = vector_a - vector_b
        
        assert result["joy"] == pytest.approx(0.3)
    
    def test_multiplication(self, vector_a: EmotionVector):
        result = vector_a * 0.5
        
        assert result["joy"] == pytest.approx(0.3)
    
    def test_equality(self):
        v1 = EmotionVector(initial_values={"joy": 0.5})
        v2 = EmotionVector(initial_values={"joy": 0.5})
        
        assert v1 == v2


class TestEmotionVectorSerialization:
    def test_to_dict(self):
        vector = EmotionVector(initial_values={"joy": 0.7})
        
        data = vector.to_dict()
        
        assert "values" in data
        assert "config" in data
        assert "statistics" in data
        assert data["values"]["joy"] == 0.7
    
    def test_from_dict(self):
        data = {
            "values": {
                "joy": 0.8,
                "sadness": 0.2,
            },
            "config": {
                "method": "weighted",
                "decay_rate": 0.1,
            }
        }
        
        vector = EmotionVector.from_dict(data)
        
        assert vector["joy"] == 0.8
        assert vector["sadness"] == 0.2
    
    def test_from_array(self):
        array = np.array([0.5] * 8)
        
        vector = EmotionVector.from_array(array)
        
        assert vector["joy"] == 0.5
    
    def test_roundtrip(self):
        original = EmotionVector(initial_values={"joy": 0.75, "sadness": 0.25})
        
        data = original.to_dict()
        restored = EmotionVector.from_dict(data)
        
        assert restored["joy"] == original["joy"]
        assert restored["sadness"] == original["sadness"]


class TestEmotionVectorFactory:
    def test_random(self):
        vector = EmotionVector.random(seed=42)
        
        assert isinstance(vector, EmotionVector)
        assert all(0 <= v <= 1 for v in vector.get_all_values().values())
    
    def test_neutral(self):
        vector = EmotionVector.neutral()
        
        for dim in EmotionVector.DIMENSIONS:
            assert vector[dim] == 0.5
    
    def test_random_reproducible(self):
        v1 = EmotionVector.random(seed=42)
        v2 = EmotionVector.random(seed=42)
        
        assert v1 == v2


class TestEmotionVectorHistory:
    @pytest.fixture
    def vector(self) -> EmotionVector:
        return EmotionVector()
    
    def test_history_tracking(self, vector: EmotionVector):
        vector.set_value("joy", 0.7, trigger="test_1")
        vector.set_value("joy", 0.8, trigger="test_2")
        
        history = vector.get_history()
        
        assert len(history) == 2
    
    def test_history_limit(self, vector: EmotionVector):
        for i in range(200):
            vector.set_value("joy", 0.5 + i * 0.001)
        
        history = vector.get_history(limit=50)
        
        assert len(history) == 50
    
    def test_statistics(self, vector: EmotionVector):
        stats = vector.get_statistics()
        
        assert "values" in stats
        assert "primary_emotion" in stats
        assert "intensity" in stats
        assert "valence" in stats
        assert "arousal" in stats


class TestEmotionVectorReset:
    def test_reset(self):
        vector = EmotionVector(initial_values={"joy": 0.9})
        
        result = vector.reset()
        
        assert result["joy"] == 0.5
        assert len(vector.get_history()) == 0


class TestEmotionVectorRepr:
    def test_repr(self):
        vector = EmotionVector(initial_values={"joy": 0.8})
        
        repr_str = repr(vector)
        
        assert "EmotionVector" in repr_str
        assert "joy" in repr_str
