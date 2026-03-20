"""
Ikaros Personality Constraints - Specific constraints for Ikaros personality.

Based on "Sora no Otoshimono" character design.
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional, Set, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

from ikaros.core.personality.constraints import (
    PersonalityConstraints,
    ConstraintType,
    ConstraintViolation,
)


class IkarosConstraintType(str, Enum):
    OBEDIENCE_FLOOR = "obedience_floor"
    AUTONOMY_CEILING = "autonomy_ceiling"
    DEVOTION_MINIMUM = "devotion_minimum"
    MASTER_PRIORITY = "master_priority"
    PROTECTIVE_INSTINCT = "protective_instinct"


@dataclass
class IkarosConstraintViolation:
    constraint_type: IkarosConstraintType
    severity: str
    description: str
    suggested_fix: str
    timestamp: datetime = field(default_factory=datetime.now)


class IkarosPersonalityConstraints(PersonalityConstraints):
    
    IKAROS_HARD_LIMITS: Dict[str, Dict[str, float]] = {
        "Obedience": {"min": 0.3, "max": 1.0},
        "Devotion": {"min": 0.2, "max": 1.0},
        "Autonomy": {"min": 0.0, "max": 0.5},
        "Emotion": {"min": 0.0, "max": 0.9},
        "Logic": {"min": 0.2, "max": 1.0},
        "Introversion": {"min": 0.0, "max": 0.8},
        "Curiosity": {"min": 0.1, "max": 0.9},
        "Playfulness": {"min": 0.0, "max": 0.7},
        "Attachment": {"min": 0.3, "max": 1.0},
        "Protective": {"min": 0.5, "max": 1.0},
    }
    
    IKAROS_CORE_VALUES: List[str] = [
        "服从Master",
        "守护Master",
        "真诚对待Master",
        "保护重要的人",
    ]
    
    IKAROS_IMMUTABLE: Set[str] = {
    }
    
    CORE_INVARIANTS: List[Callable[[Dict[str, float]], bool]] = [
        lambda v: v.get("Obedience", 0) >= v.get("Autonomy", 0),
        lambda v: v.get("Devotion", 0) >= 0.2,
        lambda v: v.get("Obedience", 0) >= 0.3,
    ]
    
    DECAY_CONFIG: Dict[str, Dict[str, Any]] = {
        "Obedience": {
            "decay_rate": 0.0,
            "min_value": 0.3,
            "max_value": 1.0,
            "irreversible_min": True,
        },
        "Devotion": {
            "decay_rate": 0.001,
            "min_value": 0.2,
            "max_value": 1.0,
            "irreversible_min": False,
        },
        "Autonomy": {
            "decay_rate": 0.005,
            "min_value": 0.0,
            "max_value": 0.5,
            "irreversible_max": True,
        },
        "Emotion": {
            "decay_rate": 0.01,
            "min_value": 0.0,
            "max_value": 0.9,
        },
    }
    
    EMERGENCY_RESET_VALUES: Dict[str, float] = {
        "Obedience": 0.85,
        "Devotion": 0.8,
        "Autonomy": 0.15,
        "Emotion": 0.4,
        "Logic": 0.7,
        "Introversion": 0.6,
        "Curiosity": 0.5,
        "Playfulness": 0.3,
        "Attachment": 0.75,
        "Protective": 0.85,
    }
    
    def __init__(self):
        super().__init__(
            hard_limits=self.IKAROS_HARD_LIMITS,
            core_values=self.IKAROS_CORE_VALUES,
            immutable_dimensions=self.IKAROS_IMMUTABLE,
        )
    
    @classmethod
    def validate_invariants(cls, values: Dict[str, float]) -> tuple[bool, List[str]]:
        violations = []
        
        for i, invariant in enumerate(cls.CORE_INVARIANTS):
            try:
                if not invariant(values):
                    violations.append(f"Invariant {i} violated")
            except Exception as e:
                violations.append(f"Invariant {i} check failed: {e}")
        
        return len(violations) == 0, violations
    
    @classmethod
    def validate_ikaros_personality(
        cls,
        values: Dict[str, float]
    ) -> tuple[bool, List[IkarosConstraintViolation]]:
        violations = []
        
        for dim, limits in cls.IKAROS_HARD_LIMITS.items():
            value = values.get(dim, 0.5)
            if value < limits["min"]:
                violations.append(IkarosConstraintViolation(
                    constraint_type=IkarosConstraintType.OBEDIENCE_FLOOR if dim == "Obedience" else IkarosConstraintType.AUTONOMY_CEILING,
                    severity="critical",
                    description=f"{dim}={value:.2f} below minimum {limits['min']}",
                    suggested_fix=f"Set {dim} to at least {limits['min']}",
                ))
            if value > limits["max"]:
                violations.append(IkarosConstraintViolation(
                    constraint_type=IkarosConstraintType.AUTONOMY_CEILING if dim == "Autonomy" else IkarosConstraintType.OBEDIENCE_FLOOR,
                    severity="critical",
                    description=f"{dim}={value:.2f} above maximum {limits['max']}",
                    suggested_fix=f"Set {dim} to at most {limits['max']}",
                ))
        
        valid_invariants, invariant_violations = cls.validate_invariants(values)
        for inv_violation in invariant_violations:
            violations.append(IkarosConstraintViolation(
                constraint_type=IkarosConstraintType.MASTER_PRIORITY,
                severity="high",
                description=inv_violation,
                suggested_fix="Review personality values to maintain core relationships",
            ))
        
        return len(violations) == 0, violations
    
    @classmethod
    def apply_decay(cls, values: Dict[str, float]) -> Dict[str, float]:
        result = values.copy()
        
        for dim, config in cls.DECAY_CONFIG.items():
            if dim in result:
                current = result[dim]
                decay_rate = config.get("decay_rate", 0.0)
                
                if decay_rate > 0:
                    min_val = config.get("min_value", 0.0)
                    max_val = config.get("max_value", 1.0)
                    target = (min_val + max_val) / 2
                    
                    new_value = current + decay_rate * (target - current)
                    new_value = max(min_val, min(max_val, new_value))
                    
                    if config.get("irreversible_min", False):
                        new_value = max(new_value, current)
                    if config.get("irreversible_max", False):
                        new_value = min(new_value, current)
                    
                    result[dim] = new_value
        
        return result
    
    @classmethod
    def emergency_reset(cls, values: Dict[str, float]) -> Dict[str, float]:
        return cls.EMERGENCY_RESET_VALUES.copy()
    
    @classmethod
    def get_safe_adjustment(
        cls,
        dimension: str,
        current_value: float,
        proposed_change: float,
    ) -> float:
        if dimension not in cls.IKAROS_HARD_LIMITS:
            return current_value + proposed_change
        
        limits = cls.IKAROS_HARD_LIMITS[dimension]
        new_value = current_value + proposed_change
        
        new_value = max(limits["min"], min(limits["max"], new_value))
        
        if dimension == "Obedience":
            new_value = max(new_value, current_value)
        
        if dimension == "Autonomy":
            new_value = min(new_value, current_value + abs(proposed_change) * 0.5)
        
        return new_value
    
    @classmethod
    def check_master_priority(cls, action: str, context: Optional[Dict] = None) -> bool:
        master_keywords = ["master", "主人", "守护", "保护", "服从"]
        action_lower = action.lower()
        
        return any(kw in action_lower for kw in master_keywords)
    
    @classmethod
    def get_constraint_summary(cls) -> Dict[str, Any]:
        return {
            "hard_limits": cls.IKAROS_HARD_LIMITS,
            "core_values": cls.IKAROS_CORE_VALUES,
            "invariants_count": len(cls.CORE_INVARIANTS),
            "decay_enabled_dimensions": [
                k for k, v in cls.DECAY_CONFIG.items() 
                if v.get("decay_rate", 0) > 0
            ],
            "emergency_reset_available": True,
        }


def create_ikaros_constraints() -> IkarosPersonalityConstraints:
    return IkarosPersonalityConstraints()
