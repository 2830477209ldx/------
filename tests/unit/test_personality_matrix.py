"""
Tests for PersonalityMatrix.
"""

import pytest
import numpy as np
from datetime import datetime

from ikaros.core.personality.matrix import (
    PersonalityMatrix,
    PersonalityConstraints,
    PersonalityDimension,
    PersonalityHistory,
)


class TestPersonalityConstraints:
    def test_validate_value_within_bounds(self):
        assert PersonalityConstraints.validate_value("Obedience", 0.5) is True
        assert PersonalityConstraints.validate_value("Emotion", 0.0) is True
        assert PersonalityConstraints.validate_value("Logic", 1.0) is True
    
    def test_validate_value_out_of_bounds(self):
        assert PersonalityConstraints.validate_value("Obedience", 0.1) is False
        assert PersonalityConstraints.validate_value("Emotion", 1.5) is False
        assert PersonalityConstraints.validate_value("Logic", 0.1) is False
    
    def test_validate_value_unknown_dimension(self):
        assert PersonalityConstraints.validate_value("Unknown", 0.5) is True
    
    def test_clamp_value(self):
        assert PersonalityConstraints.clamp_value("Obedience", 0.1) == 0.3
        assert PersonalityConstraints.clamp_value("Emotion", 1.5) == 0.9
        assert PersonalityConstraints.clamp_value("Logic", 0.5) == 0.5
    
    def test_validate_matrix_valid(self):
        matrix = np.array([[0.8, 0.3], [0.7, 0.5]])
        valid, errors = PersonalityConstraints.validate_matrix(matrix)
        assert valid is True
        assert len(errors) == 0
    
    def test_validate_matrix_invalid(self):
        matrix = np.array([[0.1, 1.5], [0.1, 0.9]])
        valid, errors = PersonalityConstraints.validate_matrix(matrix)
        assert valid is False
        assert len(errors) > 0


class TestPersonalityMatrix:
    @pytest.fixture
    def matrix(self) -> PersonalityMatrix:
        return PersonalityMatrix()
    
    @pytest.fixture
    def custom_matrix(self) -> PersonalityMatrix:
        return PersonalityMatrix(initial_values={
            "Obedience": 0.9,
            "Emotion": 0.5,
            "Logic": 0.8,
            "Introversion": 0.3,
        })
    
    def test_initial_values(self, matrix: PersonalityMatrix):
        assert matrix.get_value("Obedience") == 0.8
        assert matrix.get_value("Emotion") == 0.3
        assert matrix.get_value("Logic") == 0.7
        assert matrix.get_value("Introversion") == 0.5
    
    def test_custom_initial_values(self, custom_matrix: PersonalityMatrix):
        assert custom_matrix.get_value("Obedience") == 0.9
        assert custom_matrix.get_value("Emotion") == 0.5
        assert custom_matrix.get_value("Logic") == 0.8
        assert custom_matrix.get_value("Introversion") == 0.3
    
    def test_update_within_bounds(self, matrix: PersonalityMatrix):
        result = matrix.update("Obedience", 0.9)
        assert result == 0.9
        assert matrix.get_value("Obedience") == 0.9
    
    def test_update_out_of_bounds_clamped(self, matrix: PersonalityMatrix):
        result = matrix.update("Obedience", 1.5)
        assert result == 1.0
        assert matrix.get_value("Obedience") == 1.0
        
        result = matrix.update("Obedience", 0.1)
        assert result == 0.3
        assert matrix.get_value("Obedience") == 0.3
    
    def test_update_unknown_dimension_raises(self, matrix: PersonalityMatrix):
        with pytest.raises(KeyError):
            matrix.update("Unknown", 0.5)
    
    def test_get_value_unknown_dimension_raises(self, matrix: PersonalityMatrix):
        with pytest.raises(KeyError):
            matrix.get_value("Unknown")
    
    def test_get_all_values(self, matrix: PersonalityMatrix):
        values = matrix.get_all_values()
        
        assert isinstance(values, dict)
        assert "Obedience" in values
        assert "Emotion" in values
        assert "Logic" in values
        assert "Introversion" in values
        assert len(values) == 4
    
    def test_batch_update(self, matrix: PersonalityMatrix):
        results = matrix.batch_update({
            "Obedience": 0.95,
            "Emotion": 0.4,
        })
        
        assert results["Obedience"] == 0.95
        assert results["Emotion"] == 0.4
        assert matrix.get_value("Obedience") == 0.95
        assert matrix.get_value("Emotion") == 0.4
    
    def test_decay(self, matrix: PersonalityMatrix):
        matrix.update("Obedience", 1.0)
        matrix.update("Emotion", 0.9)
        
        results = matrix.decay(decay_rate=0.5)
        
        assert results["Obedience"] < 1.0
        assert results["Emotion"] < 0.9
    
    def test_history_tracking(self, matrix: PersonalityMatrix):
        matrix.update("Obedience", 0.9, reason="test_update")
        matrix.update("Emotion", 0.5, reason="another_update")
        
        history = matrix.get_history()
        
        assert len(history) == 2
        assert history[0].dimension == "Obedience"
        assert history[0].reason == "test_update"
        assert history[1].dimension == "Emotion"
    
    def test_history_filter_by_dimension(self, matrix: PersonalityMatrix):
        matrix.update("Obedience", 0.9)
        matrix.update("Emotion", 0.5)
        matrix.update("Obedience", 0.85)
        
        history = matrix.get_history(dimension="Obedience")
        
        assert len(history) == 2
        assert all(h.dimension == "Obedience" for h in history)
    
    def test_get_statistics(self, matrix: PersonalityMatrix):
        stats = matrix.get_statistics()
        
        assert "current_values" in stats
        assert "update_count" in stats
        assert "last_update" in stats
        assert "history_length" in stats
    
    def test_reset(self, matrix: PersonalityMatrix):
        matrix.update("Obedience", 1.0)
        matrix.update("Emotion", 0.9)
        
        result = matrix.reset()
        
        assert result["Obedience"] == 0.8
        assert result["Emotion"] == 0.3
    
    def test_emergency_reset(self, matrix: PersonalityMatrix):
        matrix.update("Obedience", 0.3)
        matrix.update("Emotion", 0.9)
        
        result = matrix.emergency_reset()
        
        assert result["Obedience"] == 0.5
        assert result["Emotion"] == 0.3
    
    def test_validate(self, matrix: PersonalityMatrix):
        valid, errors = matrix.validate()
        assert valid is True
        assert len(errors) == 0
    
    def test_to_dict(self, matrix: PersonalityMatrix):
        data = matrix.to_dict()
        
        assert "matrix" in data
        assert "values" in data
        assert "constraints" in data
        assert "statistics" in data
    
    def test_from_dict(self):
        data = {
            "values": {
                "Obedience": 0.9,
                "Emotion": 0.4,
                "Logic": 0.8,
                "Introversion": 0.3,
            }
        }
        
        matrix = PersonalityMatrix.from_dict(data)
        
        assert matrix.get_value("Obedience") == 0.9
        assert matrix.get_value("Emotion") == 0.4
    
    def test_equality(self, matrix: PersonalityMatrix):
        other = PersonalityMatrix()
        assert matrix == other
        
        other.update("Obedience", 0.9)
        assert matrix != other
    
    def test_repr(self, matrix: PersonalityMatrix):
        repr_str = repr(matrix)
        assert "PersonalityMatrix" in repr_str
        assert "Obedience" in repr_str
    
    @pytest.mark.asyncio
    async def test_async_update(self, matrix: PersonalityMatrix):
        result = await matrix.async_update("Emotion", 0.5)
        assert result == 0.5
        assert matrix.get_value("Emotion") == 0.5


class TestPersonalityMatrixEdgeCases:
    def test_initial_values_out_of_bounds_clamped(self):
        matrix = PersonalityMatrix(initial_values={
            "Obedience": 1.5,
            "Emotion": -0.1,
        })
        
        assert matrix.get_value("Obedience") == 1.0
        assert matrix.get_value("Emotion") == 0.0
    
    def test_empty_initial_values(self):
        matrix = PersonalityMatrix(initial_values={})
        
        assert matrix.get_value("Obedience") == 0.8
        assert matrix.get_value("Emotion") == 0.3
    
    def test_partial_initial_values(self):
        matrix = PersonalityMatrix(initial_values={
            "Obedience": 0.9,
        })
        
        assert matrix.get_value("Obedience") == 0.9
        assert matrix.get_value("Emotion") == 0.3
    
    def test_history_limit(self, personality_matrix: PersonalityMatrix):
        for i in range(150):
            personality_matrix.update("Obedience", 0.5 + i * 0.001)
        
        history = personality_matrix.get_history()
        assert len(history) <= 100
    
    def test_matrix_property_is_copy(self, personality_matrix: PersonalityMatrix):
        original_value = personality_matrix.get_value("Obedience")
        matrix_copy = personality_matrix.matrix
        matrix_copy[0, 0] = 0.0
        
        assert personality_matrix.get_value("Obedience") == original_value
