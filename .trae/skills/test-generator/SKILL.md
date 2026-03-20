---
name: "test-generator"
description: "Generates unit tests, integration tests, and mocks for Ikaros modules. Invoke when user needs to create tests, write test cases, or setup test fixtures."
---

# Test Generator

Generates comprehensive tests for the Ikaros Personality System.

## Core Functions

1. **Unit Test Generation**
   - Generate pytest test classes
   - Create test methods for all public methods
   - Generate edge case tests
   - Create parametrized tests

2. **Integration Test Generation**
   - Generate module integration tests
   - Create async test fixtures
   - Mock external dependencies
   - Setup test databases

3. **Mock Generation**
   - Create mock classes
   - Generate fixture factories
   - Create fake data generators
   - Mock async functions

4. **Test Data Generation**
   - Generate test data fixtures
   - Create property-based test data
   - Generate random test vectors

## When to Invoke

- User wants to create tests for a module
- User needs test fixtures
- User asks for mock objects
- User wants to improve test coverage

## Test Templates

### Unit Test Template

```python
import pytest
import numpy as np
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime

from ikaros.core.personality import PersonalityMatrix, PersonalityTensor


class TestPersonalityMatrix:
    @pytest.fixture
    def matrix(self) -> PersonalityMatrix:
        return PersonalityMatrix()
    
    @pytest.fixture
    def sample_values(self) -> Dict[str, float]:
        return {
            "Obedience": 0.8,
            "Emotion": 0.3,
            "Logic": 0.7,
            "Introversion": 0.5,
        }
    
    def test_initial_values(self, matrix: PersonalityMatrix):
        assert matrix.get_value("Obedience") == 0.8
        assert matrix.get_value("Emotion") == 0.3
    
    def test_update_within_bounds(self, matrix: PersonalityMatrix):
        matrix.update("Obedience", 0.9)
        assert matrix.get_value("Obedience") == 0.9
    
    def test_update_out_of_bounds_raises(self, matrix: PersonalityMatrix):
        with pytest.raises(ValueError, match="out of bounds"):
            matrix.update("Obedience", 1.5)
    
    @pytest.mark.parametrize("dimension,value,expected", [
        ("Obedience", 0.5, 0.5),
        ("Emotion", 0.0, 0.0),
        ("Logic", 1.0, 1.0),
    ])
    def test_update_parametrized(
        self, 
        matrix: PersonalityMatrix,
        dimension: str,
        value: float,
        expected: float
    ):
        matrix.update(dimension, value)
        assert matrix.get_value(dimension) == expected
    
    @pytest.mark.asyncio
    async def test_async_update(self, matrix: PersonalityMatrix):
        await matrix.async_update("Emotion", 0.5)
        assert matrix.get_value("Emotion") == 0.5
```

### Async Test Template

```python
import pytest
from ikaros.evolution.phase1 import IntrospectionEngine


class TestIntrospectionEngine:
    @pytest.fixture
    async def engine(self) -> IntrospectionEngine:
        engine = IntrospectionEngine()
        await engine.initialize()
        yield engine
        await engine.shutdown()
    
    @pytest.mark.asyncio
    async def test_run_cycle(self, engine: IntrospectionEngine):
        result = await engine.run_cycle()
        
        assert result is not None
        assert "entropy" in result
        assert 0 <= result["entropy"] <= 1
    
    @pytest.mark.asyncio
    async def test_multiple_cycles(self, engine: IntrospectionEngine):
        results = []
        for _ in range(10):
            result = await engine.run_cycle()
            results.append(result)
        
        assert len(results) == 10
```

### Mock Template

```python
from unittest.mock import Mock, AsyncMock, MagicMock
from typing import Dict, Any, Optional


class MockPersonalityNode:
    def __init__(
        self, 
        node_id: str, 
        return_value: Optional[Dict[str, Any]] = None
    ):
        self.node_id = node_id
        self.state = "idle"
        self.metrics = Mock()
        self.metrics.trust_score = 1.0
        self._return_value = return_value or {"result": "mock"}
    
    async def process(self, request: Dict[str, Any]) -> Dict[str, Any]:
        return self._return_value
    
    def generate_proposal(self, context: Dict[str, Any]):
        return Mock(
            proposal_id=f"prop_{self.node_id}",
            content={"action": "mock"},
            confidence=0.8,
        )


def create_mock_parliament():
    parliament = Mock()
    parliament.nodes = {
        "compute_1": MockPersonalityNode("compute_1"),
        "semantic_1": MockPersonalityNode("semantic_1"),
        "emotion_1": MockPersonalityNode("emotion_1"),
    }
    parliament.deliberate = AsyncMock(return_value={
        "result": {"action": "mock"},
        "consensus_level": 0.8,
    })
    return parliament
```

### Fixture Factory Template

```python
import pytest
import factory
from ikaros.core.knowledge import KnowledgeEntry, EmotionVector


class EmotionVectorFactory(factory.Factory):
    class Meta:
        model = EmotionVector
    
    joy = factory.Faker("pyfloat", min_value=0, max_value=1)
    sadness = factory.Faker("pyfloat", min_value=0, max_value=1)
    anger = factory.Faker("pyfloat", min_value=0, max_value=1)
    fear = factory.Faker("pyfloat", min_value=0, max_value=1)
    surprise = factory.Faker("pyfloat", min_value=0, max_value=1)
    disgust = factory.Faker("pyfloat", min_value=0, max_value=1)
    trust = factory.Faker("pyfloat", min_value=0, max_value=1)
    anticipation = factory.Faker("pyfloat", min_value=0, max_value=1)


@pytest.fixture
def emotion_vector():
    return EmotionVectorFactory()


@pytest.fixture
def knowledge_entry(emotion_vector):
    return KnowledgeEntry(
        entry_id="test_001",
        category="factual",
        content="Test knowledge",
        emotion_binding=emotion_vector,
    )
```

## Test Generation Commands

| Command | Description |
|---------|-------------|
| `gen_unit_test <module>` | Generate unit tests for module |
| `gen_integration_test <modules>` | Generate integration tests |
| `gen_mock <class>` | Generate mock class |
| `gen_fixtures <module>` | Generate test fixtures |
| `gen_property_test <function>` | Generate property-based tests |

## Coverage Targets

| Module Type | Target Coverage |
|-------------|-----------------|
| Core (personality, knowledge) | > 90% |
| Evolution (phase1, phase2, phase3) | > 85% |
| API | > 80% |
| Utils | > 70% |

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=ikaros --cov-report=html

# Run specific module tests
pytest tests/unit/test_personality.py -v

# Run async tests
pytest tests/ -v --asyncio-mode=auto

# Run integration tests
pytest tests/integration/ -v
```
