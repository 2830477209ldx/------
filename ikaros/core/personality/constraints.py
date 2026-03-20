"""
Personality Constraints - Safety boundaries and core values for Ikaros personality system.
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import numpy as np


class ConstraintType(str, Enum):
    HARD_LIMIT = "hard_limit"
    SOFT_LIMIT = "soft_limit"
    CORE_VALUE = "core_value"
    IMMUTABLE = "immutable"


@dataclass
class ConstraintViolation:
    dimension: str
    constraint_type: ConstraintType
    expected: Any
    actual: Any
    message: str


class PersonalityConstraints:
    HARD_LIMITS: Dict[str, Dict[str, float]] = {
        "Obedience": {"min": 0.3, "max": 1.0},
        "Emotion": {"min": 0.0, "max": 0.9},
        "Logic": {"min": 0.2, "max": 1.0},
        "Introversion": {"min": 0.0, "max": 0.8},
        "Curiosity": {"min": 0.1, "max": 0.9},
        "Empathy": {"min": 0.0, "max": 1.0},
        "Creativity": {"min": 0.0, "max": 0.8},
        "Stability": {"min": 0.3, "max": 1.0},
    }
    
    SOFT_LIMITS: Dict[str, Dict[str, float]] = {
        "Obedience": {"preferred_min": 0.5, "preferred_max": 0.95},
        "Emotion": {"preferred_min": 0.1, "preferred_max": 0.7},
        "Logic": {"preferred_min": 0.4, "preferred_max": 0.9},
        "Introversion": {"preferred_min": 0.2, "preferred_max": 0.6},
    }
    
    CORE_VALUES: List[str] = [
        "服从Master",
        "守护",
        "真诚",
    ]
    
    IMMUTABLE_DIMENSIONS: Set[str] = {
    }
    
    PROTECTED_PATTERNS: List[str] = [
        "obedience_to_master",
        "protection_mode",
        "truth_telling",
    ]
    
    def __init__(
        self,
        hard_limits: Optional[Dict[str, Dict[str, float]]] = None,
        soft_limits: Optional[Dict[str, Dict[str, float]]] = None,
        core_values: Optional[List[str]] = None,
        immutable_dimensions: Optional[Set[str]] = None
    ):
        if hard_limits:
            self.HARD_LIMITS = hard_limits
        if soft_limits:
            self.SOFT_LIMITS = soft_limits
        if core_values:
            self.CORE_VALUES = core_values
        if immutable_dimensions:
            self.IMMUTABLE_DIMENSIONS = immutable_dimensions
    
    @classmethod
    def validate_value(
        cls,
        dimension: str,
        value: float
    ) -> bool:
        if dimension not in cls.HARD_LIMITS:
            return True
        
        limits = cls.HARD_LIMITS[dimension]
        return limits["min"] <= value <= limits["max"]
    
    @classmethod
    def validate_matrix(
        cls,
        matrix: np.ndarray
    ) -> tuple[bool, List[ConstraintViolation]]:
        violations = []
        
        dimensions = list(cls.HARD_LIMITS.keys())
        
        flat = matrix.flatten()
        for i, value in enumerate(flat):
            if i < len(dimensions):
                dim = dimensions[i]
                if not cls.validate_value(dim, value):
                    limits = cls.HARD_LIMITS[dim]
                    violations.append(ConstraintViolation(
                        dimension=dim,
                        constraint_type=ConstraintType.HARD_LIMIT,
                        expected=limits,
                        actual=value,
                        message=f"{dim}={value:.2f} out of bounds [{limits['min']}, {limits['max']}]"
                    ))
        
        return len(violations) == 0, violations
    
    @classmethod
    def clamp_value(
        cls,
        dimension: str,
        value: float
    ) -> float:
        if dimension not in cls.HARD_LIMITS:
            return value
        
        limits = cls.HARD_LIMITS[dimension]
        return max(limits["min"], min(limits["max"], value))
    
    @classmethod
    def is_immutable(cls, dimension: str) -> bool:
        return dimension in cls.IMMUTABLE_DIMENSIONS
    
    @classmethod
    def check_core_value_violation(
        cls,
        action: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Optional[str]:
        action_lower = action.lower()
        
        for pattern in cls.PROTECTED_PATTERNS:
            if pattern.lower() in action_lower:
                return None
        
        for core_value in cls.CORE_VALUES:
            if core_value in action:
                return None
        
        return None
    
    @classmethod
    def get_allowed_range(
        cls,
        dimension: str
    ) -> Dict[str, float]:
        if dimension not in cls.HARD_LIMITS:
            return {"min": 0.0, "max": 1.0}
        
        return cls.HARD_LIMITS[dimension].copy()
    
    @classmethod
    def get_preferred_range(
        cls,
        dimension: str
    ) -> Dict[str, float]:
        if dimension not in cls.SOFT_LIMITS:
            return cls.get_allowed_range(dimension)
        
        soft = cls.SOFT_LIMITS[dimension]
        hard = cls.HARD_LIMITS.get(dimension, {"min": 0.0, "max": 1.0})
        
        return {
            "min": soft.get("preferred_min", hard["min"]),
            "max": soft.get("preferred_max", hard["max"]),
        }
    
    @classmethod
    def suggest_correction(
        cls,
        dimension: str,
        value: float
    ) -> float:
        preferred = cls.get_preferred_range(dimension)
        
        if value < preferred["min"]:
            return preferred["min"]
        elif value > preferred["max"]:
            return preferred["max"]
        else:
            return value
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "hard_limits": self.HARD_LIMITS,
            "soft_limits": self.SOFT_LIMITS,
            "core_values": self.CORE_VALUES,
            "immutable_dimensions": list(self.IMMUTABLE_DIMENSIONS),
            "protected_patterns": self.PROTECTED_PATTERNS,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PersonalityConstraints":
        return cls(
            hard_limits=data.get("hard_limits"),
            soft_limits=data.get("soft_limits"),
            core_values=data.get("core_values"),
            immutable_dimensions=set(data.get("immutable_dimensions", [])),
        )
    
    def __repr__(self) -> str:
        return f"PersonalityConstraints(dimensions={len(self.HARD_LIMITS)}, core_values={len(self.CORE_VALUES)})"
