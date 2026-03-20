"""
Ikaros Personality Engine - Integrated personality system for Ikaros.

This is the main entry point that integrates all personality components:
- Semantic Anchor Matcher
- Emotion Controller
- Personality Constraints
- LLM Adapter
- Prompt Builder
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import yaml

from ikaros.core.personality.anchor_matcher import (
    MatchResult,
    create_ikaros_matcher,
)
from ikaros.core.personality.emotion_controller import (
    EmotionTrigger,
    EmotionState,
    create_ikaros_emotion_controller,
)
from ikaros.core.personality.ikaros_constraints import (
    IkarosPersonalityConstraints,
)
from ikaros.api.llm_adapter import (
    LLMConfig,
    LLMBackend,
    LLMResponse,
    create_llm_adapter,
)
from ikaros.api.prompt_builder import (
    IkarosPromptBuilder,
    PromptContext,
    BuiltPrompt,
    create_ikaros_prompt_builder,
)
from ikaros.data.scenario_trigger import (
    IkarosScenarioTrigger,
    TriggerResult,
    create_scenario_trigger,
)


@dataclass
class PersonalityState:
    personality_values: Dict[str, float]
    emotion_values: Dict[str, float]
    active_anchors: List[str]
    primary_emotion: str
    valence: float
    arousal: float
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "personality_values": self.personality_values,
            "emotion_values": self.emotion_values,
            "active_anchors": self.active_anchors,
            "primary_emotion": self.primary_emotion,
            "valence": self.valence,
            "arousal": self.arousal,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass
class InteractionResult:
    user_input: str
    response: str
    state: PersonalityState
    matched_anchors: List[Dict[str, Any]]
    prompt: Optional[BuiltPrompt] = None
    llm_response: Optional[LLMResponse] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_input": self.user_input,
            "response": self.response,
            "state": self.state.to_dict(),
            "matched_anchors": self.matched_anchors,
            "metadata": self.metadata,
        }


class IkarosPersonalityEngine:
    
    DEFAULT_PERSONALITY_VALUES = {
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
    
    def __init__(
        self,
        personality_values: Optional[Dict[str, float]] = None,
        llm_config: Optional[LLMConfig] = None,
        preset_path: Optional[str] = None,
    ):
        if preset_path:
            preset = self._load_preset(preset_path)
            personality_values = preset.get("personality", {}).get("matrix", personality_values)
            llm_config = self._build_llm_config_from_preset(preset, llm_config)
        
        self._personality_values = {**self.DEFAULT_PERSONALITY_VALUES, **(personality_values or {})}
        
        self._constraints = IkarosPersonalityConstraints()
        valid, violations = self._constraints.validate_ikaros_personality(self._personality_values)
        if not valid:
            self._personality_values = self._constraints.EMERGENCY_RESET_VALUES
        
        self._anchor_matcher = create_ikaros_matcher()
        self._emotion_controller = create_ikaros_emotion_controller()
        self._prompt_builder = create_ikaros_prompt_builder()
        self._llm_adapter = create_llm_adapter(llm_config)
        self._scenario_trigger = create_scenario_trigger()
        
        self._conversation_history: List[Dict[str, str]] = []
        self._interaction_count = 0
        self._initialized = False
    
    def _load_preset(self, path: str) -> Dict[str, Any]:
        preset_path = Path(path)
        if not preset_path.exists():
            return {}
        
        with open(preset_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    
    def _build_llm_config_from_preset(
        self,
        preset: Dict[str, Any],
        override_config: Optional[LLMConfig] = None,
    ) -> LLMConfig:
        if override_config:
            return override_config
        
        llm_config = preset.get("llm", {})
        default_backend = llm_config.get("default_backend", "ollama")
        backend_config = llm_config.get("backends", {}).get(default_backend, {})
        
        backend_map = {
            "ollama": LLMBackend.OLLAMA,
            "openai": LLMBackend.OPENAI,
            "local": LLMBackend.LOCAL_LLAMA,
        }
        
        return LLMConfig(
            backend=backend_map.get(default_backend, LLMBackend.OLLAMA),
            model_name=backend_config.get("model_name", "qwen2.5:14b"),
            base_url=backend_config.get("base_url"),
            temperature=backend_config.get("temperature", 0.7),
            max_tokens=backend_config.get("max_tokens", 2048),
        )
    
    def initialize(self) -> None:
        if self._initialized:
            return
        
        self._initialized = True
    
    def process(
        self,
        user_input: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> InteractionResult:
        if not self._initialized:
            self.initialize()
        
        self._interaction_count += 1
        
        match_result = self._anchor_matcher.match(user_input)
        
        trigger_result = self._scenario_trigger.analyze(user_input)
        
        self._update_emotions(match_result, trigger_result)
        
        self._update_personality(match_result, trigger_result)
        
        prompt = self._build_prompt(user_input, match_result, trigger_result)
        
        llm_response = self._generate_response(prompt)
        
        self._update_conversation_history(user_input, llm_response.content)
        
        state = self._get_current_state(match_result, trigger_result)
        
        return InteractionResult(
            user_input=user_input,
            response=llm_response.content,
            state=state,
            matched_anchors=[m.to_dict() for m in match_result.matches],
            prompt=prompt,
            llm_response=llm_response,
            metadata={
                "interaction_count": self._interaction_count,
                "match_confidence": match_result.confidence,
                "scenario": trigger_result.context.matched_scenario.scenario if trigger_result.context.matched_scenario else None,
                "primary_emotion": trigger_result.primary_emotion,
                "emotion_intensity": trigger_result.emotion_intensity,
            },
        )
    
    def _update_emotions(
        self,
        match_result: MatchResult,
        trigger_result: TriggerResult,
    ) -> None:
        if trigger_result.emotion_blend:
            for emotion, value in trigger_result.emotion_blend.items():
                self._emotion_controller.set_emotion(emotion, value)
        elif not match_result.matches:
            self._emotion_controller.decay()
            return
        
        primary_match = match_result.get_primary_match()
        if primary_match:
            self._emotion_controller.apply_anchor_emotion(
                primary_match.anchor,
                primary_match.similarity,
            )
    
    def _update_personality(
        self,
        match_result: MatchResult,
        trigger_result: TriggerResult,
    ) -> None:
        if trigger_result.personality_modifiers:
            for key, value in trigger_result.personality_modifiers.items():
                if key in self._personality_values:
                    current = self._personality_values[key]
                    adjustment = (value - current) * 0.2
                    new_value = self._constraints.get_safe_adjustment(
                        key, current, adjustment
                    )
                    self._personality_values[key] = new_value
        
        for match in match_result.matches:
            for key, value in match.anchor.personality_weights.items():
                if key in self._personality_values:
                    current = self._personality_values[key]
                    adjustment = (value - current) * 0.1 * match.similarity
                    
                    new_value = self._constraints.get_safe_adjustment(
                        key, current, adjustment
                    )
                    self._personality_values[key] = new_value
    
    def _build_prompt(
        self,
        user_input: str,
        match_result: MatchResult,
        trigger_result: TriggerResult,
    ) -> BuiltPrompt:
        context = PromptContext(
            user_input=user_input,
            personality_values=self._personality_values,
            emotion_values=self._emotion_controller.get_all_emotions(),
            matched_anchors=[m.to_dict() for m in match_result.matches],
            conversation_history=self._conversation_history,
            scenario=trigger_result.context.matched_scenario.scenario if trigger_result.context.matched_scenario else None,
            sample_responses=trigger_result.sample_responses,
            response_style=trigger_result.suggested_response_style,
        )
        
        return self._prompt_builder.build(context)
    
    def _generate_response(self, prompt: BuiltPrompt) -> LLMResponse:
        return self._llm_adapter.generate(prompt.full_prompt)
    
    def _update_conversation_history(
        self,
        user_input: str,
        response: str,
    ) -> None:
        self._conversation_history.append({
            "role": "user",
            "content": user_input,
        })
        self._conversation_history.append({
            "role": "assistant",
            "content": response,
        })
        
        max_history = self._prompt_builder._max_history_turns * 2
        if len(self._conversation_history) > max_history:
            self._conversation_history = self._conversation_history[-max_history:]
    
    def _get_current_state(
        self,
        match_result: MatchResult,
        trigger_result: TriggerResult,
    ) -> PersonalityState:
        primary_emotion = trigger_result.primary_emotion or "neutral"
        
        return PersonalityState(
            personality_values=self._personality_values.copy(),
            emotion_values=self._emotion_controller.get_all_emotions(),
            active_anchors=[m.anchor.text for m in match_result.matches],
            primary_emotion=primary_emotion,
            valence=self._emotion_controller.get_valence(),
            arousal=self._emotion_controller.get_arousal(),
        )
    
    def get_personality_value(self, dimension: str) -> float:
        return self._personality_values.get(dimension, 0.5)
    
    def set_personality_value(
        self,
        dimension: str,
        value: float,
    ) -> float:
        if dimension not in self.DEFAULT_PERSONALITY_VALUES:
            return self._personality_values.get(dimension, 0.5)
        
        new_value = self._constraints.get_safe_adjustment(
            dimension,
            self._personality_values.get(dimension, 0.5),
            value - self._personality_values.get(dimension, 0.5),
        )
        
        self._personality_values[dimension] = new_value
        return new_value
    
    def get_emotion_value(self, dimension: str) -> float:
        return self._emotion_controller.get_emotion(dimension)
    
    def trigger_emotion(
        self,
        trigger: EmotionTrigger,
        intensity: float = 1.0,
    ) -> EmotionState:
        return self._emotion_controller.trigger_emotion(trigger, intensity)
    
    def get_state(self) -> PersonalityState:
        match_result = self._anchor_matcher.match("")
        trigger_result = self._scenario_trigger.analyze("")
        return self._get_current_state(match_result, trigger_result)
    
    def reset(self) -> None:
        self._personality_values = self.DEFAULT_PERSONALITY_VALUES.copy()
        self._emotion_controller.reset()
        self._conversation_history = []
        self._interaction_count = 0
    
    def emergency_reset(self) -> None:
        self._personality_values = self._constraints.EMERGENCY_RESET_VALUES.copy()
        self._emotion_controller.reset("devoted")
        self._conversation_history = []
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "interaction_count": self._interaction_count,
            "personality_values": self._personality_values,
            "emotion_statistics": self._emotion_controller.get_statistics(),
            "anchor_statistics": self._anchor_matcher.get_statistics(),
            "conversation_turns": len(self._conversation_history) // 2,
            "initialized": self._initialized,
        }
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "personality_values": self._personality_values,
            "emotion_state": self._emotion_controller.to_dict(),
            "conversation_history": self._conversation_history,
            "interaction_count": self._interaction_count,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "IkarosPersonalityEngine":
        engine = cls(
            personality_values=data.get("personality_values"),
        )
        engine._conversation_history = data.get("conversation_history", [])
        engine._interaction_count = data.get("interaction_count", 0)
        return engine
    
    def __repr__(self) -> str:
        return (
            f"IkarosPersonalityEngine("
            f"interactions={self._interaction_count}, "
            f"obedience={self._personality_values.get('Obedience', 0):.2f})"
        )


def create_ikaros_engine(
    preset_path: Optional[str] = None,
    llm_backend: str = "ollama",
    model_name: Optional[str] = None,
) -> IkarosPersonalityEngine:
    backend_map = {
        "ollama": LLMBackend.OLLAMA,
        "openai": LLMBackend.OPENAI,
        "local": LLMBackend.LOCAL_LLAMA,
    }
    
    llm_config = LLMConfig(
        backend=backend_map.get(llm_backend, LLMBackend.OLLAMA),
        model_name=model_name or "qwen2.5:14b",
    )
    
    return IkarosPersonalityEngine(
        llm_config=llm_config,
        preset_path=preset_path,
    )
