"""
Unit tests for PersonalityConstraints.

Tests cover:
- Constraint validation
- Value clamping
- Matrix validation
- Core value protection
"""

import pytest
import numpy as np

from ikaros.core.personality.constraints import (
    PersonalityConstraints,
    ConstraintViolation,
    ConstraintType,
)


class TestPersonalityConstraints:
    
    def test_hard_limits_defined(self):
        assert PersonalityConstraints.HARD_LIMITS is not None
        assert len(PersonalityConstraints.HARD_LIMITS) > 0
        
    def test_core_values_defined(self):
        assert PersonalityConstraints.CORE_VALUES is not None
        assert len(PersonalityConstraints.CORE_VALUES) > 0
        
    def test_validate_value_within_bounds(self):
        result = PersonalityConstraints.validate_value("Obedience", 0.5)
        assert result is True
        
    def test_validate_value_below_min(self):
        result = PersonalityConstraints.validate_value("Obedience", 0.1)
        assert result is False
        
    def test_validate_value_above_max(self):
        result = PersonalityConstraints.validate_value("Obedience", 1.5)
        assert result is False
        
    def test_validate_value_unknown_dimension(self):
        result = PersonalityConstraints.validate_value("Unknown", 0.5)
        assert result is True
        
    def test_clamp_value_within_bounds(self):
        result = PersonalityConstraints.clamp_value("Obedience", 0.5)
        assert result == 0.5
        
    def test_clamp_value_below_min(self):
        result = PersonalityConstraints.clamp_value("Obedience", 0.1)
        assert result == 0.3
        
    def test_clamp_value_above_max(self):
        result = PersonalityConstraints.clamp_value("Obedience", 1.5)
        assert result == 1.0
        
    def test_clamp_value_unknown_dimension(self):
        result = PersonalityConstraints.clamp_value("Unknown", 1.5)
        assert result == 1.5
        
    def test_validate_matrix_valid(self):
        matrix = np.array([[0.8, 0.3], [0.7, 0.5]])
        is_valid, violations = PersonalityConstraints.validate_matrix(matrix)
        assert is_valid is True
        assert len(violations) == 0
        
    def test_validate_matrix_invalid(self):
        matrix = np.array([[0.1, 0.3], [0.7, 0.5]])
        is_valid, violations = PersonalityConstraints.validate_matrix(matrix)
        assert is_valid is False
        assert len(violations) > 0
        
    def test_get_allowed_range(self):
        range_dict = PersonalityConstraints.get_allowed_range("Obedience")
        assert "min" in range_dict
        assert "max" in range_dict
        assert range_dict["min"] == 0.3
        assert range_dict["max"] == 1.0
        
    def test_get_allowed_range_unknown_dimension(self):
        range_dict = PersonalityConstraints.get_allowed_range("Unknown")
        assert range_dict["min"] == 0.0
        assert range_dict["max"] == 1.0
        
    def test_get_preferred_range(self):
        range_dict = PersonalityConstraints.get_preferred_range("Obedience")
        assert "min" in range_dict
        assert "max" in range_dict
        
    def test_suggest_correction_below(self):
        result = PersonalityConstraints.suggest_correction("Obedience", 0.1)
        assert result >= 0.3
        
    def test_suggest_correction_above(self):
        result = PersonalityConstraints.suggest_correction("Obedience", 1.5)
        assert result <= 1.0
        
    def test_is_immutable(self):
        result = PersonalityConstraints.is_immutable("Obedience")
        assert isinstance(result, bool)
        
    def test_to_dict(self):
        data = PersonalityConstraints().to_dict()
        assert "hard_limits" in data
        assert "soft_limits" in data
        assert "core_values" in data
        
    def test_from_dict(self):
        data = {
            "hard_limits": {"TestDim": {"min": 0.0, "max": 1.0}},
            "soft_limits": {},
            "core_values": ["test_value"],
            "immutable_dimensions": [],
        }
        constraints = PersonalityConstraints.from_dict(data)
        assert "TestDim" in constraints.HARD_LIMITS


class TestConstraintViolation:
    
    def test_creation(self):
        violation = ConstraintViolation(
            dimension="Obedience",
            constraint_type=ConstraintType.HARD_LIMIT,
            expected={"min": 0.3, "max": 1.0},
            actual=0.1,
            message="Test violation"
        )
        assert violation.dimension == "Obedience"
        assert violation.constraint_type == ConstraintType.HARD_LIMIT
        assert violation.actual == 0.1


class TestConstraintType:
    
    def test_values(self):
        assert ConstraintType.HARD_LIMIT.value == "hard_limit"
        assert ConstraintType.SOFT_LIMIT.value == "soft_limit"
        assert ConstraintType.CORE_VALUE.value == "core_value"
        assert ConstraintType.IMMUTABLE.value == "immutable"
