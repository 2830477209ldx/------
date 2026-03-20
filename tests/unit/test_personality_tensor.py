"""
Unit tests for PersonalityTensor.

Tests cover:
- Dimension pairs and mutual exclusion
- Tensor initialization
- Value setting and getting
- Evolution dynamics
- Interaction matrix
"""

import pytest
import numpy as np

from ikaros.core.personality.tensor import (
    PersonalityTensor,
    TensorDimension,
    TensorState,
    DimensionInteraction,
    TensorEvolutionRecord,
)


class TestPersonalityTensorDimensions:
    
    def test_dimension_pairs_defined(self):
        assert len(PersonalityTensor.DIMENSION_PAIRS) == 8
        
    def test_dimension_names_count(self):
        assert len(PersonalityTensor.DIMENSION_NAMES) == 16
        
    def test_dimension_pairs_are_mutually_exclusive(self):
        for dim_a, dim_b in PersonalityTensor.DIMENSION_PAIRS:
            assert dim_a in PersonalityTensor.DIMENSION_NAMES
            assert dim_b in PersonalityTensor.DIMENSION_NAMES
            
    def test_all_dimensions_have_bounds(self):
        for dim in PersonalityTensor.DIMENSION_NAMES:
            assert dim in PersonalityTensor.DEFAULT_BOUNDS
            
    def test_all_dimensions_have_default_values(self):
        for dim in PersonalityTensor.DIMENSION_NAMES:
            assert dim in PersonalityTensor.DEFAULT_VALUES
            
    def test_obedience_high_default(self):
        assert PersonalityTensor.DEFAULT_VALUES["Obedience"] >= 0.8
        
    def test_autonomy_low_default(self):
        assert PersonalityTensor.DEFAULT_VALUES["Autonomy"] <= 0.2


class TestPersonalityTensorInitialization:
    
    def test_default_initialization(self):
        tensor = PersonalityTensor()
        assert tensor.shape == (8, 4, 100)
        
    def test_custom_dimensions(self):
        tensor = PersonalityTensor(dimensions=16)
        assert tensor._dimensions == 16
        
    def test_custom_time_steps(self):
        tensor = PersonalityTensor(time_steps=50)
        assert tensor._time_steps == 50
        
    def test_initial_values(self):
        initial = {"Obedience": 0.9, "Logic": 0.8}
        tensor = PersonalityTensor(initial_values=initial)
        assert tensor.get_value("Obedience") == 0.9
        assert tensor.get_value("Logic") == 0.8


class TestPersonalityTensorValues:
    
    def test_get_current_values(self):
        tensor = PersonalityTensor()
        values = tensor.get_current_values()
        assert isinstance(values, dict)
        assert len(values) == 8
        
    def test_get_value(self):
        tensor = PersonalityTensor()
        value = tensor.get_value("Obedience")
        assert 0.3 <= value <= 1.0
        
    def test_set_value_within_bounds(self):
        tensor = PersonalityTensor()
        result = tensor.set_value("Obedience", 0.7)
        assert result == 0.7
        assert tensor.get_value("Obedience") == 0.7
        
    def test_set_value_clamped_below(self):
        tensor = PersonalityTensor()
        result = tensor.set_value("Obedience", 0.1)
        assert result == 0.3
        
    def test_set_value_clamped_above(self):
        tensor = PersonalityTensor()
        result = tensor.set_value("Obedience", 1.5)
        assert result == 1.0
        
    def test_set_target(self):
        tensor = PersonalityTensor()
        result = tensor.set_target("Obedience", 0.9)
        assert result == 0.9


class TestPersonalityTensorEvolution:
    
    def test_evolve_single_step(self):
        tensor = PersonalityTensor()
        tensor.set_target("Obedience", 0.9)
        initial = tensor.get_value("Obedience")
        tensor.evolve(steps=1)
        final = tensor.get_value("Obedience")
        assert final != initial
        
    def test_evolve_multiple_steps(self):
        tensor = PersonalityTensor()
        tensor.set_target("Obedience", 1.0)
        for _ in range(10):
            tensor.evolve()
        value = tensor.get_value("Obedience")
        assert value >= 0.85
        
    def test_evolution_increases_step(self):
        tensor = PersonalityTensor()
        initial_step = tensor.current_step
        for _ in range(5):
            tensor.evolve()
        assert tensor.current_step == initial_step + 5
        
    def test_evolution_records_history(self):
        tensor = PersonalityTensor()
        tensor.evolve(steps=3)
        history = tensor.get_history()
        assert len(history) == 1


class TestPersonalityTensorInteractions:
    
    def test_interactions_initialized(self):
        tensor = PersonalityTensor()
        interactions = tensor.get_interactions()
        assert interactions.shape == (8, 8)
        
    def test_set_interaction(self):
        tensor = PersonalityTensor()
        tensor.set_interaction("Obedience", "Logic", 0.5)
        interactions = tensor.get_interactions()
        assert interactions[6, 2] == 0.5


class TestPersonalityTensorStatistics:
    
    def test_get_statistics(self):
        tensor = PersonalityTensor()
        stats = tensor.get_statistics()
        assert "current_values" in stats
        assert "entropy" in stats
        assert "velocities" in stats
        
    def test_get_entropy(self):
        tensor = PersonalityTensor()
        entropy = tensor.get_entropy()
        assert 0.0 <= entropy <= 1.0
        
    def test_get_velocity(self):
        tensor = PersonalityTensor()
        tensor.evolve(steps=1)
        velocity = tensor.get_velocity("Obedience")
        assert isinstance(velocity, float)


class TestPersonalityTensorSerialization:
    
    def test_to_dict(self):
        tensor = PersonalityTensor()
        data = tensor.to_dict()
        assert "tensor" in data
        assert "interactions" in data
        assert "dimensions" in data
        
    def test_from_dict(self):
        tensor = PersonalityTensor()
        data = tensor.to_dict()
        restored = PersonalityTensor.from_dict(data)
        assert restored.get_value("Obedience") == tensor.get_value("Obedience")


class TestTensorDimension:
    
    def test_all_dimensions_exist(self):
        for dim in TensorDimension:
            assert dim.value in PersonalityTensor.DIMENSION_NAMES


class TestTensorState:
    
    def test_state_values(self):
        assert TensorState.CURRENT == 0
        assert TensorState.TARGET == 1
        assert TensorState.MIN.value == 2
        assert TensorState.MAX.value == 3
