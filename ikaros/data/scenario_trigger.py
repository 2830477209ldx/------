"""
Ikaros Scenario Trigger - 场景触发器

整合对话样本、知识库、情感配置，实现完整的场景响应。
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime

from ikaros.data.dialogue_samples import (
    DialogueSample,
    DialogueCategory,
    find_matching_samples,
    get_samples_by_category,
)
from ikaros.data.knowledge_base import (
    EntityInfo,
    KnowledgeTriple,
    EmotionalReaction,
    IKAROS_ENTITIES,
    find_emotional_reaction,
    get_entity_by_name,
    get_related_entities,
    get_triples_by_subject,
)
from ikaros.data.emotion_config import (
    ScenarioEmotionMapping,
    EmotionExpressionRule,
    EmotionTransitionRule,
    find_scenario_mapping,
    get_expression_rule,
    get_transition_rule,
)


@dataclass
class ScenarioContext:
    user_input: str
    matched_dialogues: List[DialogueSample]
    matched_scenario: Optional[ScenarioEmotionMapping]
    emotional_reaction: Optional[EmotionalReaction]
    related_entities: List[str]
    knowledge_context: List[KnowledgeTriple]
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_input": self.user_input,
            "matched_dialogues_count": len(self.matched_dialogues),
            "matched_scenario": self.matched_scenario.scenario if self.matched_scenario else None,
            "emotional_reaction": self.emotional_reaction.trigger if self.emotional_reaction else None,
            "related_entities": self.related_entities,
            "knowledge_context_count": len(self.knowledge_context),
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass
class TriggerResult:
    context: ScenarioContext
    primary_emotion: str
    emotion_intensity: float
    emotion_blend: Dict[str, float]
    expression_rule: Optional[EmotionExpressionRule]
    suggested_response_style: str
    personality_modifiers: Dict[str, float]
    sample_responses: List[str]
    confidence: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "context": self.context.to_dict(),
            "primary_emotion": self.primary_emotion,
            "emotion_intensity": self.emotion_intensity,
            "emotion_blend": self.emotion_blend,
            "expression_rule": self.expression_rule.to_dict() if self.expression_rule else None,
            "suggested_response_style": self.suggested_response_style,
            "personality_modifiers": self.personality_modifiers,
            "sample_responses": self.sample_responses,
            "confidence": self.confidence,
        }


class IkarosScenarioTrigger:
    
    def __init__(self):
        self._trigger_history: List[TriggerResult] = []
        self._max_history = 100
    
    def analyze(self, user_input: str) -> TriggerResult:
        context = self._build_context(user_input)
        
        emotion, intensity, blend = self._determine_emotion(context)
        
        expression = self._get_expression_rule(emotion, intensity)
        
        style = self._determine_response_style(context, expression)
        
        modifiers = self._calculate_personality_modifiers(context)
        
        samples = self._get_sample_responses(context)
        
        confidence = self._calculate_confidence(context)
        
        result = TriggerResult(
            context=context,
            primary_emotion=emotion,
            emotion_intensity=intensity,
            emotion_blend=blend,
            expression_rule=expression,
            suggested_response_style=style,
            personality_modifiers=modifiers,
            sample_responses=samples,
            confidence=confidence,
        )
        
        self._trigger_history.append(result)
        if len(self._trigger_history) > self._max_history:
            self._trigger_history = self._trigger_history[-self._max_history:]
        
        return result
    
    def _build_context(self, user_input: str) -> ScenarioContext:
        dialogues = find_matching_samples(user_input)
        
        scenario = find_scenario_mapping(user_input)
        
        reaction = find_emotional_reaction(user_input)
        
        entities = self._extract_entities(user_input)
        
        knowledge = self._get_knowledge_context(entities)
        
        return ScenarioContext(
            user_input=user_input,
            matched_dialogues=dialogues,
            matched_scenario=scenario,
            emotional_reaction=reaction,
            related_entities=entities,
            knowledge_context=knowledge,
        )
    
    def _extract_entities(self, text: str) -> List[str]:
        found = []
        
        for entity in IKAROS_ENTITIES:
            if entity.name in text:
                found.append(entity.name)
            for alias in entity.aliases:
                if alias in text:
                    found.append(entity.name)
                    break
        
        return list(set(found))
    
    def _get_knowledge_context(self, entities: List[str]) -> List[KnowledgeTriple]:
        triples = []
        
        for entity_name in entities:
            entity_triples = get_triples_by_subject(entity_name)
            triples.extend(entity_triples)
        
        return triples
    
    def _determine_emotion(
        self,
        context: ScenarioContext,
    ) -> Tuple[str, float, Dict[str, float]]:
        primary = "neutral"
        intensity = 0.5
        blend: Dict[str, float] = {"neutral": 0.5}
        
        if context.emotional_reaction:
            primary = context.emotional_reaction.primary_emotion
            intensity = context.emotional_reaction.emotion_intensity
            blend = context.emotional_reaction.internal_state.copy()
        
        if context.matched_scenario:
            scenario_primary = context.matched_scenario.primary_emotion
            scenario_secondary = context.matched_scenario.secondary_emotions
            
            if scenario_primary:
                primary = scenario_primary
            
            for emotion, value in scenario_secondary.items():
                blend[emotion] = max(blend.get(emotion, 0), value)
        
        if context.matched_dialogues:
            for dialogue in context.matched_dialogues:
                for trait, value in dialogue.personality_traits.items():
                    if trait in ["joy", "sadness", "fear", "anger", "trust"]:
                        blend[trait] = max(blend.get(trait, 0), value * 0.8)
        
        return primary, intensity, blend
    
    def _get_expression_rule(
        self,
        emotion: str,
        intensity: float,
    ) -> Optional[EmotionExpressionRule]:
        return get_expression_rule(emotion, intensity)
    
    def _determine_response_style(
        self,
        context: ScenarioContext,
        expression: Optional[EmotionExpressionRule],
    ) -> str:
        if context.matched_scenario:
            from ikaros.data.emotion_config import ResponseStyle
            style = context.matched_scenario.response_style
            descriptions = {
                ResponseStyle.QUIET: "安静简洁",
                ResponseStyle.GENTLE: "温和关心",
                ResponseStyle.FIRM: "坚定果断",
                ResponseStyle.EXCITED: "兴奋期待",
                ResponseStyle.WORRIED: "担忧关切",
                ResponseStyle.APOLOGETIC: "歉意谦卑",
                ResponseStyle.DEVOTED: "奉献忠诚",
            }
            return descriptions.get(style, "正常")
        
        if expression:
            return expression.voice_description
        
        return "平静温和"
    
    def _calculate_personality_modifiers(
        self,
        context: ScenarioContext,
    ) -> Dict[str, float]:
        modifiers: Dict[str, float] = {}
        
        if context.matched_scenario:
            modifiers.update(context.matched_scenario.personality_modifiers)
        
        if context.emotional_reaction:
            for key, value in context.emotional_reaction.internal_state.items():
                if key in ["obedience", "devotion", "protective", "care"]:
                    modifiers[key] = max(modifiers.get(key, 0), value)
        
        for dialogue in context.matched_dialogues:
            for trait, value in dialogue.personality_traits.items():
                if trait in modifiers:
                    modifiers[trait] = max(modifiers[trait], value)
                else:
                    modifiers[trait] = value
        
        return modifiers
    
    def _get_sample_responses(self, context: ScenarioContext) -> List[str]:
        samples = []
        
        if context.matched_dialogues:
            for dialogue in context.matched_dialogues[:3]:
                samples.append(dialogue.ikaros_response)
        
        if context.matched_scenario:
            samples.extend(context.matched_scenario.sample_responses[:2])
        
        return samples[:5]
    
    def _calculate_confidence(self, context: ScenarioContext) -> float:
        score = 0.0
        
        if context.matched_dialogues:
            score += 0.3 * min(len(context.matched_dialogues), 3)
        
        if context.matched_scenario:
            score += 0.3
        
        if context.emotional_reaction:
            score += 0.2
        
        if context.related_entities:
            score += 0.1 * min(len(context.related_entities), 2)
        
        if context.knowledge_context:
            score += 0.1
        
        return min(score, 1.0)
    
    def get_history(self, limit: int = 10) -> List[TriggerResult]:
        return self._trigger_history[-limit:]
    
    def get_statistics(self) -> Dict[str, Any]:
        if not self._trigger_history:
            return {
                "total_triggers": 0,
                "avg_confidence": 0.0,
                "emotion_distribution": {},
            }
        
        emotion_counts: Dict[str, int] = {}
        total_confidence = 0.0
        
        for result in self._trigger_history:
            emotion_counts[result.primary_emotion] = emotion_counts.get(result.primary_emotion, 0) + 1
            total_confidence += result.confidence
        
        return {
            "total_triggers": len(self._trigger_history),
            "avg_confidence": total_confidence / len(self._trigger_history),
            "emotion_distribution": emotion_counts,
        }
    
    def clear_history(self) -> None:
        self._trigger_history = []


def create_scenario_trigger() -> IkarosScenarioTrigger:
    return IkarosScenarioTrigger()
