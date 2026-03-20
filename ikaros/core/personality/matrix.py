"""
Personality Matrix - 2x2 personality dimension matrix for Ikaros.

The personality matrix consists of four dimensions:
- Obedience: Degree of compliance with Master's commands
- Emotion: Emotional responsiveness level
- Logic: Logical reasoning capability
- Introversion: Internal focus tendency
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import asyncio

import numpy as np

from ikaros.core.personality.constraints import (
    PersonalityConstraints,
    ConstraintViolation,
    ConstraintType,
)


class PersonalityDimension(str, Enum):
    OBEDIENCE = "Obedience"
    EMOTION = "Emotion"
    LOGIC = "Logic"
    INTROVERSION = "Introversion"


@dataclass
class PersonalityHistory:
    timestamp: datetime
    dimension: str
    old_value: float
    new_value: float
    reason: str
    source: str


class PersonalityMatrix:
    DEFAULT_VALUES: Dict[str, float] = {
        "Obedience": 0.8,
        "Emotion": 0.3,
        "Logic": 0.7,
        "Introversion": 0.5,
    }
    
    def __init__(
        self,
        initial_values: Optional[Dict[str, float]] = None,
        constraints: Optional[PersonalityConstraints] = None
    ):
        self._constraints = constraints or PersonalityConstraints()
        self._matrix = self._initialize_matrix(initial_values)
        self._history: List[PersonalityHistory] = []
        self._last_update = datetime.now()
        self._update_count = 0
    
    def _initialize_matrix(
        self, 
        initial_values: Optional[Dict[str, float]]
    ) -> np.ndarray:
        values = self.DEFAULT_VALUES.copy()
        
        if initial_values:
            for dim, val in initial_values.items():
                if dim in self._constraints.HARD_LIMITS:
                    values[dim] = self._constraints.clamp_value(dim, val)
        
        return np.array([
            [values["Obedience"], values["Emotion"]],
            [values["Logic"], values["Introversion"]],
        ])
    
    @property
    def matrix(self) -> np.ndarray:
        return self._matrix.copy()
    
    @property
    def constraints(self) -> PersonalityConstraints:
        return self._constraints
    
    def get_value(self, dimension: str) -> float:
        dim_map = {
            "Obedience": (0, 0),
            "Emotion": (0, 1),
            "Logic": (1, 0),
            "Introversion": (1, 1),
        }
        
        if dimension not in dim_map:
            raise KeyError(f"Unknown dimension: {dimension}")
        
        return float(self._matrix[dim_map[dimension]])
    
    def get_all_values(self) -> Dict[str, float]:
        return {
            "Obedience": self.get_value("Obedience"),
            "Emotion": self.get_value("Emotion"),
            "Logic": self.get_value("Logic"),
            "Introversion": self.get_value("Introversion"),
        }
    
    def update(
        self,
        dimension: str,
        value: float,
        reason: str = "manual_update",
        source: str = "user"
    ) -> float:
        old_value = self.get_value(dimension)
        clamped_value = self._constraints.clamp_value(dimension, value)
        
        dim_map = {
            "Obedience": (0, 0),
            "Emotion": (0, 1),
            "Logic": (1, 0),
            "Introversion": (1, 1),
        }
        
        if dimension not in dim_map:
            raise KeyError(f"Unknown dimension: {dimension}")
        
        self._matrix[dim_map[dimension]] = clamped_value
        self._last_update = datetime.now()
        self._update_count += 1
        
        self._history.append(PersonalityHistory(
            timestamp=self._last_update,
            dimension=dimension,
            old_value=old_value,
            new_value=clamped_value,
            reason=reason,
            source=source,
        ))
        
        return clamped_value
    
    async def async_update(
        self,
        dimension: str,
        value: float,
        reason: str = "async_update",
        source: str = "system"
    ) -> float:
        return self.update(dimension, value, reason, source)
    
    def batch_update(
        self,
        updates: Dict[str, float],
        reason: str = "batch_update",
        source: str = "user"
    ) -> Dict[str, float]:
        results = {}
        
        for dimension, value in updates.items():
            results[dimension] = self.update(dimension, value, reason, source)
        
        return results
    
    def decay(
        self,
        decay_rate: float = 0.01,
        target_values: Optional[Dict[str, float]] = None
    ) -> Dict[str, float]:
        target = target_values or self.DEFAULT_VALUES
        results = {}
        
        for dim in ["Obedience", "Emotion", "Logic", "Introversion"]:
            current = self.get_value(dim)
            target_val = target.get(dim, current)
            
            new_value = current + decay_rate * (target_val - current)
            results[dim] = self.update(
                dim, 
                new_value, 
                reason="decay", 
                source="system"
            )
        
        return results
    
    def get_history(
        self,
        dimension: Optional[str] = None,
        limit: int = 100
    ) -> List[PersonalityHistory]:
        history = self._history
        
        if dimension:
            history = [h for h in history if h.dimension == dimension]
        
        return history[-limit:]
    
    def get_statistics(self) -> Dict[str, Any]:
        values = self.get_all_values()
        
        return {
            "current_values": values,
            "update_count": self._update_count,
            "last_update": self._last_update.isoformat(),
            "history_length": len(self._history),
            "average_values": {
                dim: sum(h.new_value for h in self._history if h.dimension == dim) / 
                     max(1, sum(1 for h in self._history if h.dimension == dim))
                for dim in values.keys()
            } if self._history else values,
        }
    
    def reset(self) -> Dict[str, float]:
        self._matrix = self._initialize_matrix(None)
        self._last_update = datetime.now()
        self._update_count += 1
        
        self._history.append(PersonalityHistory(
            timestamp=self._last_update,
            dimension="ALL",
            old_value=0.0,
            new_value=0.0,
            reason="reset",
            source="system",
        ))
        
        return self.get_all_values()
    
    def emergency_reset(self) -> Dict[str, float]:
        emergency_values = {
            "Obedience": 0.5,
            "Emotion": 0.3,
            "Logic": 0.8,
            "Introversion": 0.6,
        }
        
        self._matrix = self._initialize_matrix(emergency_values)
        self._last_update = datetime.now()
        self._update_count += 1
        
        self._history.append(PersonalityHistory(
            timestamp=self._last_update,
            dimension="ALL",
            old_value=0.0,
            new_value=0.0,
            reason="emergency_reset",
            source="system",
        ))
        
        return self.get_all_values()
    
    def validate(self) -> Tuple[bool, List[str]]:
        return self._constraints.validate_matrix(self._matrix)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "matrix": self._matrix.tolist(),
            "values": self.get_all_values(),
            "constraints": {
                "hard_limits": self._constraints.HARD_LIMITS,
                "core_values": self._constraints.CORE_VALUES,
            },
            "statistics": self.get_statistics(),
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PersonalityMatrix":
        values = data.get("values", cls.DEFAULT_VALUES)
        constraints_data = data.get("constraints", {})
        
        constraints = PersonalityConstraints(
            hard_limits=constraints_data.get("hard_limits", PersonalityConstraints.HARD_LIMITS),
            core_values=constraints_data.get("core_values", PersonalityConstraints.CORE_VALUES),
        )
        
        return cls(initial_values=values, constraints=constraints)
    
    def __repr__(self) -> str:
        values = self.get_all_values()
        return (
            f"PersonalityMatrix("
            f"Obedience={values['Obedience']:.2f}, "
            f"Emotion={values['Emotion']:.2f}, "
            f"Logic={values['Logic']:.2f}, "
            f"Introversion={values['Introversion']:.2f})"
        )
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, PersonalityMatrix):
            return False
        return np.allclose(self._matrix, other._matrix)
