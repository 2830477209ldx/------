"""
Emotion Controller - Controls emotion vectors based on personality anchors.

This module bridges the emotion vector system with personality semantic anchors,
providing emotion state management for Ikaros personality.
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import math

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

from ikaros.core.knowledge.emotion_vector import EmotionVector, EmotionDimension
from ikaros.core.personality.anchors import SemanticAnchor, AnchorCategory


class EmotionTrigger(str, Enum):
    MASTER_PRAISE = "master_praise"
    MASTER_COMMAND = "master_command"
    MASTER_CONCERN = "master_concern"
    WATERMELON_MENTION = "watermelon_mention"
    THREAT_DETECTED = "threat_detected"
    PROTECT_MASTER = "protect_master"
    MEMORY_RECALL = "memory_recall"
    IDENTITY_DISCUSSION = "identity_discussion"
    SISTER_MENTION = "sister_mention"
    NEUTRAL = "neutral"


@dataclass
class EmotionState:
    vector: EmotionVector
    trigger: EmotionTrigger
    intensity: float
    valence: float
    arousal: float
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "vector": self.vector.to_dict(),
            "trigger": self.trigger.value,
            "intensity": self.intensity,
            "valence": self.valence,
            "arousal": self.arousal,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
        }


@dataclass
class EmotionTransition:
    from_state: EmotionState
    to_state: EmotionState
    transition_type: str
    duration_ms: float
    trigger_reason: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "from_trigger": self.from_state.trigger.value,
            "to_trigger": self.to_state.trigger.value,
            "transition_type": self.transition_type,
            "duration_ms": self.duration_ms,
            "trigger_reason": self.trigger_reason,
        }


IKAROS_EMOTION_PRESETS: Dict[str, Dict[str, float]] = {
    "neutral": {
        "joy": 0.4, "sadness": 0.1, "anger": 0.0, "fear": 0.0,
        "surprise": 0.2, "disgust": 0.0, "trust": 0.7, "anticipation": 0.3,
    },
    "devoted": {
        "joy": 0.5, "sadness": 0.0, "anger": 0.0, "fear": 0.0,
        "surprise": 0.1, "disgust": 0.0, "trust": 0.95, "anticipation": 0.6,
    },
    "protective": {
        "joy": 0.2, "sadness": 0.0, "anger": 0.3, "fear": 0.1,
        "surprise": 0.1, "disgust": 0.0, "trust": 0.8, "anticipation": 0.5,
    },
    "happy_watermelon": {
        "joy": 0.85, "sadness": 0.0, "anger": 0.0, "fear": 0.0,
        "surprise": 0.3, "disgust": 0.0, "trust": 0.7, "anticipation": 0.7,
    },
    "apologetic": {
        "joy": 0.1, "sadness": 0.4, "anger": 0.0, "fear": 0.2,
        "surprise": 0.0, "disgust": 0.0, "trust": 0.6, "anticipation": 0.2,
    },
    "concerned": {
        "joy": 0.1, "sadness": 0.3, "anger": 0.0, "fear": 0.3,
        "surprise": 0.1, "disgust": 0.0, "trust": 0.7, "anticipation": 0.4,
    },
    "calm_determined": {
        "joy": 0.3, "sadness": 0.0, "anger": 0.0, "fear": 0.0,
        "surprise": 0.0, "disgust": 0.0, "trust": 0.85, "anticipation": 0.5,
    },
}


class EmotionController:
    EMOTION_DIMENSIONS = [
        "joy", "sadness", "anger", "fear",
        "surprise", "disgust", "trust", "anticipation"
    ]
    
    TRIGGER_EMOTION_MAP: Dict[EmotionTrigger, str] = {
        EmotionTrigger.MASTER_PRAISE: "devoted",
        EmotionTrigger.MASTER_COMMAND: "devoted",
        EmotionTrigger.MASTER_CONCERN: "concerned",
        EmotionTrigger.WATERMELON_MENTION: "happy_watermelon",
        EmotionTrigger.THREAT_DETECTED: "protective",
        EmotionTrigger.PROTECT_MASTER: "protective",
        EmotionTrigger.MEMORY_RECALL: "neutral",
        EmotionTrigger.IDENTITY_DISCUSSION: "neutral",
        EmotionTrigger.SISTER_MENTION: "neutral",
        EmotionTrigger.NEUTRAL: "neutral",
    }
    
    def __init__(
        self,
        initial_preset: str = "neutral",
        transition_speed: float = 0.3,
        stability: float = 0.7,
    ):
        self._transition_speed = transition_speed
        self._stability = stability
        
        initial_values = IKAROS_EMOTION_PRESETS.get(initial_preset, IKAROS_EMOTION_PRESETS["neutral"])
        self._current_vector = EmotionVector(initial_values=initial_values)
        
        self._current_state = self._create_state(EmotionTrigger.NEUTRAL)
        self._state_history: List[EmotionState] = [self._current_state]
        self._transition_history: List[EmotionTransition] = []
        self._max_history = 100
    
    @property
    def current_vector(self) -> EmotionVector:
        return self._current_vector
    
    @property
    def current_state(self) -> EmotionState:
        return self._current_state
    
    def get_emotion(self, dimension: str) -> float:
        return self._current_vector.get_value(dimension)
    
    def get_all_emotions(self) -> Dict[str, float]:
        return self._current_vector.get_all_values()
    
    def get_primary_emotion(self) -> Tuple[str, float]:
        return self._current_vector.get_primary_emotion()
    
    def get_valence(self) -> float:
        return self._current_vector.get_valence()
    
    def get_arousal(self) -> float:
        return self._current_vector.get_arousal()
    
    def get_intensity(self) -> float:
        return self._current_vector.get_intensity()
    
    def trigger_emotion(
        self,
        trigger: EmotionTrigger,
        intensity: float = 1.0,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> EmotionState:
        preset_name = self.TRIGGER_EMOTION_MAP.get(trigger, "neutral")
        target_values = IKAROS_EMOTION_PRESETS.get(preset_name, IKAROS_EMOTION_PRESETS["neutral"])
        
        target_vector = EmotionVector(initial_values=target_values)
        
        blended_vector = self._blend_vectors(
            self._current_vector,
            target_vector,
            self._transition_speed * intensity,
        )
        
        previous_state = self._current_state
        
        self._current_vector = blended_vector
        self._current_state = self._create_state(trigger, metadata)
        
        self._state_history.append(self._current_state)
        if len(self._state_history) > self._max_history:
            self._state_history = self._state_history[-self._max_history:]
        
        transition = EmotionTransition(
            from_state=previous_state,
            to_state=self._current_state,
            transition_type="triggered",
            duration_ms=0.0,
            trigger_reason=trigger.value,
        )
        self._transition_history.append(transition)
        if len(self._transition_history) > self._max_history:
            self._transition_history = self._transition_history[-self._max_history:]
        
        return self._current_state
    
    def apply_anchor_emotion(
        self,
        anchor: SemanticAnchor,
        intensity: float = 1.0,
    ) -> EmotionState:
        anchor_emotions = self._anchor_vector_to_emotions(anchor.emotion_vector)
        
        target_vector = EmotionVector(initial_values=anchor_emotions)
        
        blend_factor = self._transition_speed * intensity * anchor.priority
        
        blended_vector = self._blend_vectors(
            self._current_vector,
            target_vector,
            blend_factor,
        )
        
        previous_state = self._current_state
        
        self._current_vector = blended_vector
        self._current_state = self._create_state(
            EmotionTrigger.NEUTRAL,
            {"anchor": anchor.text, "category": anchor.category.value},
        )
        
        self._state_history.append(self._current_state)
        if len(self._state_history) > self._max_history:
            self._state_history = self._state_history[-self._max_history:]
        
        transition = EmotionTransition(
            from_state=previous_state,
            to_state=self._current_state,
            transition_type="anchor_triggered",
            duration_ms=0.0,
            trigger_reason=f"anchor:{anchor.text}",
        )
        self._transition_history.append(transition)
        
        return self._current_state
    
    def _anchor_vector_to_emotions(self, anchor_vector: List[float]) -> Dict[str, float]:
        emotion_mapping = {
            0: "joy",
            1: "sadness", 
            2: "anger",
            3: "fear",
            4: "surprise",
            5: "disgust",
            6: "trust",
            7: "anticipation",
        }
        
        emotions = {}
        for i, dim_name in emotion_mapping.items():
            if i < len(anchor_vector):
                emotions[dim_name] = anchor_vector[i]
            else:
                emotions[dim_name] = 0.5
        
        return emotions
    
    def _blend_vectors(
        self,
        current: EmotionVector,
        target: EmotionVector,
        factor: float,
    ) -> EmotionVector:
        factor = factor * (1 - self._stability)
        
        current_values = current.get_all_values()
        target_values = target.get_all_values()
        
        blended = {}
        for dim in self.EMOTION_DIMENSIONS:
            current_val = current_values.get(dim, 0.5)
            target_val = target_values.get(dim, 0.5)
            blended[dim] = current_val + factor * (target_val - current_val)
            blended[dim] = max(0.0, min(1.0, blended[dim]))
        
        return EmotionVector(initial_values=blended)
    
    def decay(
        self,
        rate: Optional[float] = None,
        target_preset: str = "neutral",
    ) -> EmotionState:
        rate = rate or (1 - self._stability) * 0.1
        target_values = IKAROS_EMOTION_PRESETS.get(target_preset, IKAROS_EMOTION_PRESETS["neutral"])
        target_vector = EmotionVector(initial_values=target_values)
        
        self._current_vector = self._blend_vectors(
            self._current_vector,
            target_vector,
            rate,
        )
        
        self._current_state = self._create_state(EmotionTrigger.NEUTRAL)
        return self._current_state
    
    def set_emotion(
        self,
        dimension: str,
        value: float,
        trigger: EmotionTrigger = EmotionTrigger.NEUTRAL,
    ) -> float:
        if dimension not in self.EMOTION_DIMENSIONS:
            return 0.5
        clamped = max(0.0, min(1.0, value))
        self._current_vector.set_value(dimension, clamped)
        self._current_state = self._create_state(trigger)
        return clamped
    
    def set_emotions(
        self,
        values: Dict[str, float],
        trigger: EmotionTrigger = EmotionTrigger.NEUTRAL,
    ) -> Dict[str, float]:
        results = {}
        for dim, val in values.items():
            if dim in self.EMOTION_DIMENSIONS:
                results[dim] = self.set_emotion(dim, val, trigger)
        return results
    
    def _create_state(
        self,
        trigger: EmotionTrigger,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> EmotionState:
        return EmotionState(
            vector=EmotionVector(initial_values=self._current_vector.get_all_values()),
            trigger=trigger,
            intensity=self._current_vector.get_intensity(),
            valence=self._current_vector.get_valence(),
            arousal=self._current_vector.get_arousal(),
            metadata=metadata or {},
        )
    
    def get_state_history(self, limit: int = 10) -> List[EmotionState]:
        return self._state_history[-limit:]
    
    def get_transition_history(self, limit: int = 10) -> List[EmotionTransition]:
        return self._transition_history[-limit:]
    
    def get_statistics(self) -> Dict[str, Any]:
        if not self._state_history:
            return {
                "total_states": 0,
                "avg_intensity": 0.0,
                "avg_valence": 0.0,
                "trigger_distribution": {},
            }
        
        trigger_counts: Dict[str, int] = {}
        total_intensity = 0.0
        total_valence = 0.0
        
        for state in self._state_history:
            trigger_key = state.trigger.value
            trigger_counts[trigger_key] = trigger_counts.get(trigger_key, 0) + 1
            total_intensity += state.intensity
            total_valence += state.valence
        
        return {
            "total_states": len(self._state_history),
            "avg_intensity": total_intensity / len(self._state_history),
            "avg_valence": total_valence / len(self._state_history),
            "trigger_distribution": trigger_counts,
            "current_emotions": self.get_all_emotions(),
            "current_primary": self.get_primary_emotion(),
        }
    
    def reset(self, preset: str = "neutral") -> None:
        initial_values = IKAROS_EMOTION_PRESETS.get(preset, IKAROS_EMOTION_PRESETS["neutral"])
        self._current_vector = EmotionVector(initial_values=initial_values)
        self._current_state = self._create_state(EmotionTrigger.NEUTRAL)
        self._state_history = [self._current_state]
        self._transition_history = []
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "current_vector": self._current_vector.to_dict(),
            "current_state": self._current_state.to_dict(),
            "transition_speed": self._transition_speed,
            "stability": self._stability,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EmotionController":
        controller = cls(
            transition_speed=data.get("transition_speed", 0.3),
            stability=data.get("stability", 0.7),
        )
        
        if "current_vector" in data:
            controller._current_vector = EmotionVector.from_dict(data["current_vector"])
            controller._current_state = controller._create_state(EmotionTrigger.NEUTRAL)
        
        return controller
    
    def __repr__(self) -> str:
        primary, intensity = self.get_primary_emotion()
        return f"EmotionController(primary={primary}, intensity={intensity:.2f})"


def create_ikaros_emotion_controller() -> EmotionController:
    return EmotionController(
        initial_preset="neutral",
        transition_speed=0.3,
        stability=0.7,
    )
