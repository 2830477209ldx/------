"""
Emotion Vector - 8-dimensional emotion representation for Ikaros.

The 8 dimensions are:
- Joy (喜悦)
- Sadness (悲伤)
- Anger (愤怒)
- Fear (恐惧)
- Surprise (惊讶)
- Disgust (厌恶)
- Trust (信任)
- Anticipation (期待)
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import asyncio

import numpy as np


class EmotionDimension(str, Enum):
    JOY = "joy"
    SADNESS = "sadness"
    ANGER = "anger"
    FEAR = "fear"
    SURPRISE = "surprise"
    DISGUST = "disgust"
    TRUST = "trust"
    ANTICIPATION = "anticipation"


@dataclass
class EmotionState:
    vector: np.ndarray
    timestamp: datetime
    trigger: str
    intensity: float
    primary_emotion: str
    secondary_emotions: List[str]


@dataclass
class FusionConfig:
    method: str = "weighted"
    decay_rate: float = 0.1
    attention_threshold: float = 0.5
    max_intensity: float = 1.0
    normalize: bool = True


class EmotionVector:
    DIMENSIONS = [
        "joy", "sadness", "anger", "fear",
        "surprise", "disgust", "trust", "anticipation"
    ]
    
    OPPOSITES = {
        "joy": "sadness",
        "sadness": "joy",
        "anger": "fear",
        "fear": "anger",
        "surprise": "disgust",
        "disgust": "surprise",
        "trust": "anticipation",
        "anticipation": "trust",
    }
    
    DEFAULT_VALUES: Dict[str, float] = {
        "joy": 0.5,
        "sadness": 0.2,
        "anger": 0.1,
        "fear": 0.1,
        "surprise": 0.3,
        "disgust": 0.1,
        "trust": 0.6,
        "anticipation": 0.4,
    }
    
    def __init__(
        self,
        initial_values: Optional[Dict[str, float]] = None,
        config: Optional[FusionConfig] = None
    ):
        self._vector = self._initialize_vector(initial_values)
        self._config = config or FusionConfig()
        self._history: List[EmotionState] = []
        self._last_update = datetime.now()
        self._decay_task: Optional[asyncio.Task] = None
    
    def _initialize_vector(
        self, 
        initial_values: Optional[Dict[str, float]]
    ) -> np.ndarray:
        values = self.DEFAULT_VALUES.copy()
        
        if initial_values:
            for dim, val in initial_values.items():
                if dim in self.DIMENSIONS:
                    values[dim] = max(0.0, min(1.0, val))
        
        return np.array([values[dim] for dim in self.DIMENSIONS])
    
    @property
    def vector(self) -> np.ndarray:
        return self._vector.copy()
    
    @property
    def config(self) -> FusionConfig:
        return self._config
    
    def __len__(self) -> int:
        return len(self.DIMENSIONS)
    
    def __getitem__(self, dimension: str) -> float:
        if dimension not in self.DIMENSIONS:
            raise KeyError(f"Unknown dimension: {dimension}")
        
        idx = self.DIMENSIONS.index(dimension)
        return float(self._vector[idx])
    
    def __setitem__(self, dimension: str, value: float) -> None:
        if dimension not in self.DIMENSIONS:
            raise KeyError(f"Unknown dimension: {dimension}")
        
        idx = self.DIMENSIONS.index(dimension)
        self._vector[idx] = max(0.0, min(1.0, value))
        self._last_update = datetime.now()
    
    def get_value(self, dimension: str) -> float:
        return self[dimension]
    
    def set_value(
        self, 
        dimension: str, 
        value: float,
        trigger: str = "manual"
    ) -> float:
        old_value = self[dimension]
        clamped = max(0.0, min(1.0, value))
        
        self[dimension] = clamped
        
        self._record_state(trigger)
        
        return clamped
    
    def get_all_values(self) -> Dict[str, float]:
        return {dim: self[dim] for dim in self.DIMENSIONS}
    
    def set_all_values(
        self,
        values: Dict[str, float],
        trigger: str = "batch_update"
    ) -> Dict[str, float]:
        results = {}
        
        for dim, val in values.items():
            if dim in self.DIMENSIONS:
                results[dim] = self.set_value(dim, val, trigger)
        
        return results
    
    def get_primary_emotion(self) -> Tuple[str, float]:
        values = self.get_all_values()
        primary = max(values, key=values.get)
        return primary, values[primary]
    
    def get_secondary_emotions(
        self, 
        threshold: float = 0.3
    ) -> List[Tuple[str, float]]:
        values = self.get_all_values()
        primary, _ = self.get_primary_emotion()
        
        secondary = [
            (dim, val) 
            for dim, val in values.items()
            if dim != primary and val >= threshold
        ]
        
        return sorted(secondary, key=lambda x: x[1], reverse=True)
    
    def get_intensity(self) -> float:
        return float(np.linalg.norm(self._vector))
    
    def get_valence(self) -> float:
        positive = self["joy"] + self["trust"] + self["anticipation"]
        negative = self["sadness"] + self["anger"] + self["fear"] + self["disgust"]
        
        return positive - negative
    
    def get_arousal(self) -> float:
        high_arousal = self["anger"] + self["fear"] + self["surprise"] + self["joy"]
        low_arousal = self["sadness"] + self["trust"] + self["disgust"]
        
        return high_arousal - low_arousal
    
    def fuse(
        self,
        other: "EmotionVector",
        weight: float = 0.5,
        method: Optional[str] = None
    ) -> "EmotionVector":
        method = method or self._config.method
        
        if method == "weighted":
            fused = self._fuse_weighted(other, weight)
        elif method == "attention":
            fused = self._fuse_attention(other, weight)
        elif method == "context":
            fused = self._fuse_context(other, weight)
        else:
            fused = self._fuse_weighted(other, weight)
        
        if self._config.normalize:
            fused = fused.normalize()
        
        return fused
    
    def _fuse_weighted(
        self,
        other: "EmotionVector",
        weight: float
    ) -> "EmotionVector":
        new_vector = (1 - weight) * self._vector + weight * other._vector
        
        return EmotionVector.from_array(new_vector, self._config)
    
    def _fuse_attention(
        self,
        other: "EmotionVector",
        weight: float
    ) -> "EmotionVector":
        attention = np.exp(self._vector) / np.sum(np.exp(self._vector))
        
        new_vector = (1 - weight) * self._vector + weight * attention * other._vector
        
        return EmotionVector.from_array(new_vector, self._config)
    
    def _fuse_context(
        self,
        other: "EmotionVector",
        weight: float
    ) -> "EmotionVector":
        context_gate = np.tanh(self._vector + other._vector)
        
        new_vector = context_gate * (
            (1 - weight) * self._vector + weight * other._vector
        )
        
        return EmotionVector.from_array(new_vector, self._config)
    
    def normalize(self) -> "EmotionVector":
        norm = np.linalg.norm(self._vector)
        
        if norm > 0:
            normalized = self._vector / norm
        else:
            normalized = self._vector
        
        return EmotionVector.from_array(normalized, self._config)
    
    def decay(
        self,
        rate: Optional[float] = None,
        target: Optional[Dict[str, float]] = None
    ) -> "EmotionVector":
        rate = rate or self._config.decay_rate
        target = target or self.DEFAULT_VALUES
        
        target_vector = np.array([target.get(dim, 0.5) for dim in self.DIMENSIONS])
        
        new_vector = self._vector + rate * (target_vector - self._vector)
        
        return EmotionVector.from_array(new_vector, self._config)
    
    def amplify(
        self,
        factor: float = 1.2
    ) -> "EmotionVector":
        new_vector = self._vector * factor
        new_vector = np.clip(new_vector, 0.0, 1.0)
        
        return EmotionVector.from_array(new_vector, self._config)
    
    def suppress(
        self,
        factor: float = 0.8
    ) -> "EmotionVector":
        new_vector = self._vector * factor
        
        return EmotionVector.from_array(new_vector, self._config)
    
    def shift(
        self,
        from_dim: str,
        to_dim: str,
        amount: float = 0.1
    ) -> "EmotionVector":
        if from_dim not in self.DIMENSIONS or to_dim not in self.DIMENSIONS:
            raise KeyError("Invalid dimension")
        
        new_vector = self._vector.copy()
        
        from_idx = self.DIMENSIONS.index(from_dim)
        to_idx = self.DIMENSIONS.index(to_dim)
        
        transfer = min(amount, new_vector[from_idx])
        new_vector[from_idx] -= transfer
        new_vector[to_idx] = min(1.0, new_vector[to_idx] + transfer)
        
        return EmotionVector.from_array(new_vector, self._config)
    
    def balance_opposites(self) -> "EmotionVector":
        new_vector = self._vector.copy()
        
        for dim, opposite in self.OPPOSITES.items():
            idx = self.DIMENSIONS.index(dim)
            opp_idx = self.DIMENSIONS.index(opposite)
            
            total = new_vector[idx] + new_vector[opp_idx]
            if total > 1.0:
                new_vector[idx] = new_vector[idx] / total
                new_vector[opp_idx] = new_vector[opp_idx] / total
        
        return EmotionVector.from_array(new_vector, self._config)
    
    def _record_state(self, trigger: str) -> None:
        state = EmotionState(
            vector=self._vector.copy(),
            timestamp=datetime.now(),
            trigger=trigger,
            intensity=self.get_intensity(),
            primary_emotion=self.get_primary_emotion()[0],
            secondary_emotions=[e[0] for e in self.get_secondary_emotions()],
        )
        
        self._history.append(state)
    
    def get_history(self, limit: int = 100) -> List[EmotionState]:
        return self._history[-limit:]
    
    def get_statistics(self) -> Dict[str, Any]:
        values = self.get_all_values()
        
        return {
            "values": values,
            "primary_emotion": self.get_primary_emotion(),
            "secondary_emotions": self.get_secondary_emotions(),
            "intensity": self.get_intensity(),
            "valence": self.get_valence(),
            "arousal": self.get_arousal(),
            "last_update": self._last_update.isoformat(),
            "history_length": len(self._history),
        }
    
    def reset(self) -> Dict[str, float]:
        self._vector = self._initialize_vector(None)
        self._last_update = datetime.now()
        self._history = []
        
        return self.get_all_values()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "values": self.get_all_values(),
            "config": {
                "method": self._config.method,
                "decay_rate": self._config.decay_rate,
                "normalize": self._config.normalize,
            },
            "statistics": self.get_statistics(),
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EmotionVector":
        config = FusionConfig(
            method=data.get("config", {}).get("method", "weighted"),
            decay_rate=data.get("config", {}).get("decay_rate", 0.1),
            normalize=data.get("config", {}).get("normalize", True),
        )
        
        return cls(initial_values=data.get("values"), config=config)
    
    @classmethod
    def from_array(
        cls,
        array: np.ndarray,
        config: Optional[FusionConfig] = None
    ) -> "EmotionVector":
        values = {dim: float(array[i]) for i, dim in enumerate(cls.DIMENSIONS)}
        return cls(initial_values=values, config=config)
    
    @classmethod
    def random(cls, seed: Optional[int] = None) -> "EmotionVector":
        if seed is not None:
            np.random.seed(seed)
        
        random_values = np.random.random(len(cls.DIMENSIONS))
        return cls.from_array(random_values)
    
    @classmethod
    def neutral(cls) -> "EmotionVector":
        return cls(initial_values={dim: 0.5 for dim in cls.DIMENSIONS})
    
    def __repr__(self) -> str:
        primary, intensity = self.get_primary_emotion()
        return f"EmotionVector(primary={primary}, intensity={intensity:.2f})"
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, EmotionVector):
            return False
        return np.allclose(self._vector, other._vector)
    
    def __add__(self, other: "EmotionVector") -> "EmotionVector":
        new_vector = self._vector + other._vector
        new_vector = np.clip(new_vector, 0.0, 1.0)
        return EmotionVector.from_array(new_vector, self._config)
    
    def __sub__(self, other: "EmotionVector") -> "EmotionVector":
        new_vector = self._vector - other._vector
        new_vector = np.clip(new_vector, 0.0, 1.0)
        return EmotionVector.from_array(new_vector, self._config)
    
    def __mul__(self, scalar: float) -> "EmotionVector":
        new_vector = self._vector * scalar
        new_vector = np.clip(new_vector, 0.0, 1.0)
        return EmotionVector.from_array(new_vector, self._config)
