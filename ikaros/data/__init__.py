"""
Ikaros Data Module - 数据模块

包含对话样本、知识库、情感配置和场景触发器。
"""

from ikaros.data.dialogue_samples import (
    DialogueSample,
    DialogueCategory,
    IKAROS_DIALOGUE_SAMPLES,
    get_samples_by_category,
    find_matching_samples,
    get_all_trigger_keywords,
    get_category_statistics,
)

from ikaros.data.knowledge_base import (
    EntityInfo,
    EntityType,
    KnowledgeTriple,
    RelationType,
    EmotionalReaction,
    IKAROS_ENTITIES,
    IKAROS_KNOWLEDGE_TRIPLES,
    IKAROS_EMOTIONAL_REACTIONS,
    get_entity_by_name,
    get_triples_by_subject,
    get_related_entities,
    find_emotional_reaction,
    get_knowledge_summary,
)

from ikaros.data.emotion_config import (
    ResponseStyle,
    EmotionIntensity,
    EmotionTransitionRule,
    EmotionExpressionRule,
    ScenarioEmotionMapping,
    IKAROS_EMOTION_EXPRESSIONS,
    IKAROS_SCENARIO_MAPPINGS,
    IKAROS_EMOTION_TRANSITIONS,
    get_expression_rule,
    find_scenario_mapping,
    get_transition_rule,
    calculate_emotion_blend,
    get_response_style_description,
)

from ikaros.data.scenario_trigger import (
    ScenarioContext,
    TriggerResult,
    IkarosScenarioTrigger,
    create_scenario_trigger,
)

__all__ = [
    "DialogueSample",
    "DialogueCategory",
    "IKAROS_DIALOGUE_SAMPLES",
    "get_samples_by_category",
    "find_matching_samples",
    "get_all_trigger_keywords",
    "get_category_statistics",
    "EntityInfo",
    "EntityType",
    "KnowledgeTriple",
    "RelationType",
    "EmotionalReaction",
    "IKAROS_ENTITIES",
    "IKAROS_KNOWLEDGE_TRIPLES",
    "IKAROS_EMOTIONAL_REACTIONS",
    "get_entity_by_name",
    "get_triples_by_subject",
    "get_related_entities",
    "find_emotional_reaction",
    "get_knowledge_summary",
    "ResponseStyle",
    "EmotionIntensity",
    "EmotionTransitionRule",
    "EmotionExpressionRule",
    "ScenarioEmotionMapping",
    "IKAROS_EMOTION_EXPRESSIONS",
    "IKAROS_SCENARIO_MAPPINGS",
    "IKAROS_EMOTION_TRANSITIONS",
    "get_expression_rule",
    "find_scenario_mapping",
    "get_transition_rule",
    "calculate_emotion_blend",
    "get_response_style_description",
    "ScenarioContext",
    "TriggerResult",
    "IkarosScenarioTrigger",
    "create_scenario_trigger",
]
