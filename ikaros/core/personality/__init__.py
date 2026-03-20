"""Personality system components for Ikaros."""

from ikaros.core.personality.matrix import PersonalityMatrix, PersonalityDimension
from ikaros.core.personality.constraints import (
    PersonalityConstraints,
    ConstraintViolation,
    ConstraintType,
)
from ikaros.core.personality.anchors import (
    SemanticAnchor,
    AnchorCategory,
    IKAROS_CORE_ANCHORS,
    get_anchors_by_category,
    get_anchor_by_text,
)
from ikaros.core.personality.anchor_matcher import (
    SemanticAnchorMatcher,
    AnchorMatch,
    MatchResult,
    create_ikaros_matcher,
)
from ikaros.core.personality.emotion_controller import (
    EmotionController,
    EmotionTrigger,
    EmotionState,
    EmotionTransition,
    IKAROS_EMOTION_PRESETS,
    create_ikaros_emotion_controller,
)
from ikaros.core.personality.ikaros_constraints import (
    IkarosPersonalityConstraints,
    IkarosConstraintType,
    IkarosConstraintViolation,
    create_ikaros_constraints,
)

__all__ = [
    "PersonalityMatrix",
    "PersonalityDimension",
    "PersonalityConstraints",
    "ConstraintViolation",
    "ConstraintType",
    "SemanticAnchor",
    "AnchorCategory",
    "IKAROS_CORE_ANCHORS",
    "get_anchors_by_category",
    "get_anchor_by_text",
    "SemanticAnchorMatcher",
    "AnchorMatch",
    "MatchResult",
    "create_ikaros_matcher",
    "EmotionController",
    "EmotionTrigger",
    "EmotionState",
    "EmotionTransition",
    "IKAROS_EMOTION_PRESETS",
    "create_ikaros_emotion_controller",
    "IkarosPersonalityConstraints",
    "IkarosConstraintType",
    "IkarosConstraintViolation",
    "create_ikaros_constraints",
]
