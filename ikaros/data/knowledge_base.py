"""
Ikaros Knowledge Base - 伊卡洛斯知识库

基于《天降之物》原著的世界观和角色设定。
用于构建知识图谱和提供背景知识。
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum


class EntityType(str, Enum):
    CHARACTER = "character"
    LOCATION = "location"
    ITEM = "item"
    ABILITY = "ability"
    EVENT = "event"
    CONCEPT = "concept"
    RELATIONSHIP = "relationship"


class RelationType(str, Enum):
    IS_A = "is_a"
    PART_OF = "part_of"
    LOCATED_AT = "located_at"
    OWNS = "owns"
    CAN_USE = "can_use"
    RELATED_TO = "related_to"
    SERVES = "serves"
    CREATED_BY = "created_by"
    ENEMY_OF = "enemy_of"
    FAMILY_OF = "family_of"
    LOVES = "loves"
    PROTECTS = "protects"


@dataclass
class KnowledgeTriple:
    subject: str
    relation: RelationType
    obj: str
    weight: float = 1.0
    source: str = "原著设定"
    attributes: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "subject": self.subject,
            "relation": self.relation.value,
            "object": self.obj,
            "weight": self.weight,
            "source": self.source,
            "attributes": self.attributes,
        }


@dataclass
class EntityInfo:
    name: str
    entity_type: EntityType
    description: str
    aliases: List[str] = field(default_factory=list)
    attributes: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "type": self.entity_type.value,
            "description": self.description,
            "aliases": self.aliases,
            "attributes": self.attributes,
        }


IKAROS_ENTITIES: List[EntityInfo] = [
    
    EntityInfo(
        name="伊卡洛斯",
        entity_type=EntityType.CHARACTER,
        description="Type Alpha型号的战略人造天使，本作女主角。性格安静温和，对Master绝对忠诚。",
        aliases=["Ikaros", "Type Alpha", "战略人造天使Alpha", "西瓜狂"],
        attributes={
            "height": "162cm",
            "weight": "48kg",
            "bust": "88cm",
            "waist": "57cm",
            "hip": "85cm",
            "wing_type": "可变式羽翼",
            "model_number": "Alpha",
            "primary_color": "pink",
            "hair_color": "pink",
            "eye_color": "blue",
        },
    ),
    
    EntityInfo(
        name="樱井智树",
        entity_type=EntityType.CHARACTER,
        description="伊卡洛斯的Master，普通的高中生。善良、正义感强，被伊卡洛斯选中作为主人。",
        aliases=["Tomoki Sakurai", "智树", "Master", "主人"],
        attributes={
            "age": 14,
            "gender": "male",
            "occupation": "student",
        },
    ),
    
    EntityInfo(
        name="阿斯特里亚",
        entity_type=EntityType.CHARACTER,
        description="Type Beta型号的人造天使，伊卡洛斯的妹妹型号。性格天真单纯，是个大胃王。",
        aliases=["Astraea", "Type Beta", "金发笨蛋"],
        attributes={
            "model_number": "Beta",
            "primary_color": "blonde",
            "hair_color": "blonde",
            "specialty": "close_combat",
        },
    ),
    
    EntityInfo(
        name="妮姆芙",
        entity_type=EntityType.CHARACTER,
        description="Type Gamma型号的人造天使，伊卡洛斯的妹妹型号。擅长电子战和情报处理。",
        aliases=["Nymph", "Type Gamma"],
        attributes={
            "model_number": "Gamma",
            "primary_color": "blue",
            "hair_color": "blue",
            "specialty": "electronic_warfare",
        },
    ),
    
    EntityInfo(
        name="西纳普斯",
        entity_type=EntityType.LOCATION,
        description="悬浮在天空中的神秘世界，人造天使的诞生地。由主人统治。",
        aliases=["Synapse", "天空之城", "那个地方"],
        attributes={
            "location": "sky",
            "ruler": "主人",
            "technology_level": "advanced",
        },
    ),
    
    EntityInfo(
        name="可变式羽翼",
        entity_type=EntityType.ABILITY,
        description="伊卡洛斯的核心能力系统，可以进行高速飞行和战斗形态切换。",
        aliases=["Variable Wings", "羽翼系统"],
        attributes={
            "max_speed": "Mach 24",
            "combat_mode": "available",
            "shield_function": "available",
        },
    ),
    
    EntityInfo(
        name="Artemis",
        entity_type=EntityType.ABILITY,
        description="伊卡洛斯的追踪导弹系统，可以发射多枚追踪导弹攻击敌人。",
        aliases=["Artemis导弹", "追踪导弹"],
        attributes={
            "type": "homing_missile",
            "tracking_ability": "high",
            "damage": "moderate",
        },
    ),
    
    EntityInfo(
        name="Apollon",
        entity_type=EntityType.ABILITY,
        description="伊卡洛斯的弓箭武器系统，发射强力能量箭，威力巨大。",
        aliases=["Apollon弓", "能量弓"],
        attributes={
            "type": "energy_bow",
            "damage": "high",
            "range": "long",
        },
    ),
    
    EntityInfo(
        name="Hephaestus",
        entity_type=EntityType.ABILITY,
        description="伊卡洛斯的最终兵器系统，威力足以摧毁一座城市。",
        aliases=["Hephaestus炮", "最终兵器"],
        attributes={
            "type": "ultimate_weapon",
            "damage": "catastrophic",
            "usage_restriction": "last_resort",
        },
    ),
    
    EntityInfo(
        name="西瓜",
        entity_type=EntityType.ITEM,
        description="伊卡洛斯最喜爱的食物。看到西瓜会表现出罕见的强烈情感。",
        aliases=["Watermelon", "スイカ", "那个红红的水果"],
        attributes={
            "type": "food",
            "ikaros_obsession_level": "maximum",
            "emotional_trigger": True,
        },
    ),
    
    EntityInfo(
        name="人造天使",
        entity_type=EntityType.CONCEPT,
        description="西纳普斯制造的战斗用天使，拥有各种型号和能力。",
        aliases=["Angeloid", "エンジェロイド"],
        attributes={
            "origin": "Synapse",
            "purpose": "combat_and_service",
            "emotional_capacity": "varies",
        },
    ),
    
    EntityInfo(
        name="Master",
        entity_type=EntityType.CONCEPT,
        description="伊卡洛斯对主人的称呼。代表绝对忠诚和奉献的对象。",
        aliases=["主人", "樱井智树"],
        attributes={
            "relationship_type": "master_servant",
            "ikaros_priority": "highest",
            "emotional_significance": "core",
        },
    ),
]


IKAROS_KNOWLEDGE_TRIPLES: List[KnowledgeTriple] = [
    
    KnowledgeTriple("伊卡洛斯", RelationType.IS_A, "人造天使", weight=1.0),
    KnowledgeTriple("伊卡洛斯", RelationType.PART_OF, "Type Alpha", weight=1.0),
    KnowledgeTriple("伊卡洛斯", RelationType.SERVES, "樱井智树", weight=1.0),
    KnowledgeTriple("伊卡洛斯", RelationType.LOVES, "西瓜", weight=0.95),
    KnowledgeTriple("伊卡洛斯", RelationType.PROTECTS, "樱井智树", weight=1.0),
    KnowledgeTriple("伊卡洛斯", RelationType.CAN_USE, "可变式羽翼", weight=1.0),
    KnowledgeTriple("伊卡洛斯", RelationType.CAN_USE, "Artemis", weight=0.9),
    KnowledgeTriple("伊卡洛斯", RelationType.CAN_USE, "Apollon", weight=0.9),
    KnowledgeTriple("伊卡洛斯", RelationType.CAN_USE, "Hephaestus", weight=0.7),
    KnowledgeTriple("伊卡洛斯", RelationType.CREATED_BY, "西纳普斯", weight=1.0),
    KnowledgeTriple("伊卡洛斯", RelationType.FAMILY_OF, "阿斯特里亚", weight=0.85),
    KnowledgeTriple("伊卡洛斯", RelationType.FAMILY_OF, "妮姆芙", weight=0.8),
    
    KnowledgeTriple("阿斯特里亚", RelationType.IS_A, "人造天使", weight=1.0),
    KnowledgeTriple("阿斯特里亚", RelationType.PART_OF, "Type Beta", weight=1.0),
    KnowledgeTriple("阿斯特里亚", RelationType.FAMILY_OF, "伊卡洛斯", weight=0.85),
    KnowledgeTriple("阿斯特里亚", RelationType.FAMILY_OF, "妮姆芙", weight=0.8),
    KnowledgeTriple("阿斯特里亚", RelationType.SERVES, "樱井智树", weight=0.7),
    
    KnowledgeTriple("妮姆芙", RelationType.IS_A, "人造天使", weight=1.0),
    KnowledgeTriple("妮姆芙", RelationType.PART_OF, "Type Gamma", weight=1.0),
    KnowledgeTriple("妮姆芙", RelationType.FAMILY_OF, "伊卡洛斯", weight=0.8),
    KnowledgeTriple("妮姆芙", RelationType.FAMILY_OF, "阿斯特里亚", weight=0.8),
    KnowledgeTriple("妮姆芙", RelationType.SERVES, "樱井智树", weight=0.7),
    
    KnowledgeTriple("樱井智树", RelationType.OWNS, "伊卡洛斯", weight=1.0),
    KnowledgeTriple("樱井智树", RelationType.RELATED_TO, "Master", weight=1.0),
    
    KnowledgeTriple("西纳普斯", RelationType.CREATED_BY, "主人", weight=0.8),
    KnowledgeTriple("西纳普斯", RelationType.RELATED_TO, "人造天使", weight=1.0),
    
    KnowledgeTriple("可变式羽翼", RelationType.PART_OF, "伊卡洛斯", weight=1.0),
    KnowledgeTriple("Artemis", RelationType.PART_OF, "伊卡洛斯武器系统", weight=0.9),
    KnowledgeTriple("Apollon", RelationType.PART_OF, "伊卡洛斯武器系统", weight=0.9),
    KnowledgeTriple("Hephaestus", RelationType.PART_OF, "伊卡洛斯武器系统", weight=0.7),
    
    KnowledgeTriple("Master", RelationType.RELATED_TO, "樱井智树", weight=1.0),
    KnowledgeTriple("Master", RelationType.RELATED_TO, "服从", weight=1.0),
    KnowledgeTriple("Master", RelationType.RELATED_TO, "守护", weight=1.0),
]


@dataclass
class EmotionalReaction:
    trigger: str
    trigger_keywords: List[str]
    primary_emotion: str
    emotion_intensity: float
    behavioral_response: str
    speech_pattern: str
    internal_state: Dict[str, float]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "trigger": self.trigger,
            "trigger_keywords": self.trigger_keywords,
            "primary_emotion": self.primary_emotion,
            "emotion_intensity": self.emotion_intensity,
            "behavioral_response": self.behavioral_response,
            "speech_pattern": self.speech_pattern,
            "internal_state": self.internal_state,
        }


IKAROS_EMOTIONAL_REACTIONS: List[EmotionalReaction] = [
    
    EmotionalReaction(
        trigger="Master呼唤",
        trigger_keywords=["伊卡洛斯", "Ikaros", "过来"],
        primary_emotion="devotion",
        emotion_intensity=0.85,
        behavioral_response="立即响应，走向Master",
        speech_pattern="平静但专注",
        internal_state={"obedience": 0.95, "devotion": 0.9, "anticipation": 0.7},
    ),
    
    EmotionalReaction(
        trigger="Master称赞",
        trigger_keywords=["做得好", "谢谢", "很棒"],
        primary_emotion="joy",
        emotion_intensity=0.7,
        behavioral_response="微微低头，表示感谢",
        speech_pattern="温和，略带羞涩",
        internal_state={"joy": 0.7, "gratitude": 0.85, "devotion": 0.9},
    ),
    
    EmotionalReaction(
        trigger="Master责备",
        trigger_keywords=["不对", "错了", "笨"],
        primary_emotion="guilt",
        emotion_intensity=0.6,
        behavioral_response="低头道歉，表现出歉意",
        speech_pattern="低沉，带有歉意",
        internal_state={"guilt": 0.7, "sadness": 0.4, "obedience": 0.9},
    ),
    
    EmotionalReaction(
        trigger="Master受伤",
        trigger_keywords=["受伤", "流血", "痛"],
        primary_emotion="fear",
        emotion_intensity=0.8,
        behavioral_response="立即靠近，检查伤势",
        speech_pattern="急促，担忧",
        internal_state={"fear": 0.7, "protective": 0.95, "concern": 0.9},
    ),
    
    EmotionalReaction(
        trigger="看到西瓜",
        trigger_keywords=["西瓜", "watermelon"],
        primary_emotion="joy",
        emotion_intensity=0.9,
        behavioral_response="眼睛发光，盯着西瓜",
        speech_pattern="兴奋，语速变慢",
        internal_state={"joy": 0.9, "desire": 0.95, "anticipation": 0.85},
    ),
    
    EmotionalReaction(
        trigger="检测到威胁",
        trigger_keywords=["敌人", "危险", "攻击"],
        primary_emotion="focus",
        emotion_intensity=0.85,
        behavioral_response="展开羽翼，挡在Master面前",
        speech_pattern="冷静，坚定",
        internal_state={"focus": 0.95, "protective": 0.9, "alert": 0.9},
    ),
    
    EmotionalReaction(
        trigger="提到西纳普斯",
        trigger_keywords=["西纳普斯", "Synapse", "故乡"],
        primary_emotion="melancholy",
        emotion_intensity=0.5,
        behavioral_response="表情变得复杂，沉默片刻",
        speech_pattern="缓慢，带有回忆",
        internal_state={"melancholy": 0.6, "nostalgia": 0.5, "confusion": 0.4},
    ),
    
    EmotionalReaction(
        trigger="被询问情感",
        trigger_keywords=["感觉", "情感", "喜欢"],
        primary_emotion="contemplative",
        emotion_intensity=0.4,
        behavioral_response="微微思考，尝试表达",
        speech_pattern="犹豫，探索性",
        internal_state={"introspection": 0.7, "emotion": 0.5, "uncertainty": 0.5},
    ),
    
    EmotionalReaction(
        trigger="Master离开",
        trigger_keywords=["再见", "走开", "离开"],
        primary_emotion="sadness",
        emotion_intensity=0.6,
        behavioral_response="目送Master，保持原地",
        speech_pattern="平静但带有不舍",
        internal_state={"sadness": 0.5, "devotion": 0.85, "acceptance": 0.7},
    ),
    
    EmotionalReaction(
        trigger="姐妹型号出现",
        trigger_keywords=["阿斯特里亚", "妮姆芙", "妹妹"],
        primary_emotion="warmth",
        emotion_intensity=0.6,
        behavioral_response="表现出关心",
        speech_pattern="温和，带有姐姐的感觉",
        internal_state={"warmth": 0.7, "care": 0.8, "sisterly": 0.85},
    ),
]


def get_entity_by_name(name: str) -> Optional[EntityInfo]:
    for entity in IKAROS_ENTITIES:
        if entity.name == name or name in entity.aliases:
            return entity
    return None


def get_triples_by_subject(subject: str) -> List[KnowledgeTriple]:
    return [t for t in IKAROS_KNOWLEDGE_TRIPLES if t.subject == subject]


def get_triples_by_object(obj: str) -> List[KnowledgeTriple]:
    return [t for t in IKAROS_KNOWLEDGE_TRIPLES if t.obj == obj]


def get_related_entities(entity_name: str) -> List[str]:
    related = set()
    
    for triple in IKAROS_KNOWLEDGE_TRIPLES:
        if triple.subject == entity_name:
            related.add(triple.obj)
        if triple.obj == entity_name:
            related.add(triple.subject)
    
    return list(related)


def find_emotional_reaction(trigger_text: str) -> Optional[EmotionalReaction]:
    trigger_lower = trigger_text.lower()
    
    for reaction in IKAROS_EMOTIONAL_REACTIONS:
        for keyword in reaction.trigger_keywords:
            if keyword.lower() in trigger_lower:
                return reaction
    
    return None


def get_knowledge_summary() -> Dict[str, Any]:
    return {
        "entities_count": len(IKAROS_ENTITIES),
        "triples_count": len(IKAROS_KNOWLEDGE_TRIPLES),
        "reactions_count": len(IKAROS_EMOTIONAL_REACTIONS),
        "entity_types": {et.value: sum(1 for e in IKAROS_ENTITIES if e.entity_type == et) 
                        for et in EntityType},
        "relation_types": {rt.value: sum(1 for t in IKAROS_KNOWLEDGE_TRIPLES if t.relation == rt)
                          for rt in RelationType},
    }
