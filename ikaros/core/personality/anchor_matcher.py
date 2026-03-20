"""
Semantic Anchor Matcher - Matches input text against personality semantic anchors.

Supports both keyword matching and semantic similarity matching.
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import re

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

from ikaros.core.personality.anchors import (
    SemanticAnchor,
    AnchorCategory,
    IKAROS_CORE_ANCHORS,
)


@dataclass
class AnchorMatch:
    anchor: SemanticAnchor
    matched_text: str
    similarity: float
    position: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "anchor_text": self.anchor.text,
            "anchor_category": self.anchor.category.value,
            "matched_text": self.matched_text,
            "similarity": self.similarity,
            "position": self.position,
            "emotion_vector": self.anchor.emotion_vector,
            "personality_weights": self.anchor.personality_weights,
        }


@dataclass
class MatchResult:
    input_text: str
    matches: List[AnchorMatch]
    fused_emotion_vector: List[float]
    fused_personality_weights: Dict[str, float]
    confidence: float
    timestamp: datetime = field(default_factory=datetime.now)
    
    def get_primary_match(self) -> Optional[AnchorMatch]:
        if not self.matches:
            return None
        return max(self.matches, key=lambda m: m.similarity * m.anchor.priority)
    
    def get_matches_by_category(self, category: AnchorCategory) -> List[AnchorMatch]:
        return [m for m in self.matches if m.anchor.category == category]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "input_text": self.input_text,
            "matches": [m.to_dict() for m in self.matches],
            "fused_emotion_vector": self.fused_emotion_vector,
            "fused_personality_weights": self.fused_personality_weights,
            "confidence": self.confidence,
            "timestamp": self.timestamp.isoformat(),
        }


class SemanticAnchorMatcher:
    def __init__(
        self,
        anchors: Optional[List[SemanticAnchor]] = None,
        similarity_threshold: float = 0.6,
        use_semantic_matching: bool = True,
    ):
        self._anchors = anchors or IKAROS_CORE_ANCHORS
        self._similarity_threshold = similarity_threshold
        self._use_semantic_matching = use_semantic_matching
        self._embedding_cache: Dict[str, Any] = {}
        self._match_history: List[MatchResult] = []
        self._max_history = 100
    
    @property
    def anchors(self) -> List[SemanticAnchor]:
        return self._anchors
    
    def add_anchor(self, anchor: SemanticAnchor) -> None:
        self._anchors.append(anchor)
    
    def match(self, input_text: str) -> MatchResult:
        matches = self._find_matches(input_text)
        
        fused_emotion = self._fuse_emotion_vectors(matches)
        fused_weights = self._fuse_personality_weights(matches)
        
        confidence = self._calculate_confidence(matches)
        
        result = MatchResult(
            input_text=input_text,
            matches=matches,
            fused_emotion_vector=fused_emotion,
            fused_personality_weights=fused_weights,
            confidence=confidence,
        )
        
        self._match_history.append(result)
        if len(self._match_history) > self._max_history:
            self._match_history = self._match_history[-self._max_history:]
        
        return result
    
    def _find_matches(self, input_text: str) -> List[AnchorMatch]:
        matches = []
        input_lower = input_text.lower()
        
        for anchor in self._anchors:
            match_result = self._match_anchor(anchor, input_lower, input_text)
            if match_result:
                matches.append(match_result)
        
        matches.sort(key=lambda m: m.similarity * m.anchor.priority, reverse=True)
        
        return matches
    
    def _match_anchor(
        self,
        anchor: SemanticAnchor,
        input_lower: str,
        input_original: str,
    ) -> Optional[AnchorMatch]:
        best_match = None
        best_similarity = 0.0
        best_position = -1
        
        if anchor.text.lower() in input_lower:
            pos = input_lower.find(anchor.text.lower())
            similarity = anchor.priority
            if similarity > best_similarity:
                best_similarity = similarity
                best_match = anchor.text
                best_position = pos
        
        for variation in anchor.context_variations:
            variation_lower = variation.lower()
            if variation_lower in input_lower:
                pos = input_lower.find(variation_lower)
                similarity = anchor.priority * self._calculate_variation_similarity(
                    variation, anchor.text
                )
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_match = variation
                    best_position = pos
        
        if best_match and best_similarity >= self._similarity_threshold:
            return AnchorMatch(
                anchor=anchor,
                matched_text=best_match,
                similarity=best_similarity,
                position=best_position,
            )
        
        return None
    
    def _calculate_variation_similarity(self, variation: str, original: str) -> float:
        if variation.lower() == original.lower():
            return 1.0
        
        if len(variation) < 2 or len(original) < 2:
            return 0.8
        
        common_chars = sum(1 for c in variation.lower() if c in original.lower())
        max_len = max(len(variation), len(original))
        
        return 0.7 + 0.3 * (common_chars / max_len)
    
    def _fuse_emotion_vectors(self, matches: List[AnchorMatch]) -> List[float]:
        if not matches:
            return [0.5] * 8
        
        if not HAS_NUMPY:
            return self._fuse_emotion_vectors_simple(matches)
        
        vectors = []
        weights = []
        
        for match in matches:
            vectors.append(np.array(match.anchor.emotion_vector))
            weights.append(match.similarity * match.anchor.priority)
        
        total_weight = sum(weights)
        if total_weight == 0:
            return [0.5] * 8
        
        fused = np.zeros(8)
        for vec, w in zip(vectors, weights):
            fused += vec * (w / total_weight)
        
        return fused.clip(0, 1).tolist()
    
    def _fuse_emotion_vectors_simple(self, matches: List[AnchorMatch]) -> List[float]:
        if not matches:
            return [0.5] * 8
        
        total_weight = sum(m.similarity * m.anchor.priority for m in matches)
        if total_weight == 0:
            return [0.5] * 8
        
        fused = [0.0] * 8
        for match in matches:
            weight = match.similarity * match.anchor.priority / total_weight
            for i, val in enumerate(match.anchor.emotion_vector):
                fused[i] += val * weight
        
        return [min(1.0, max(0.0, v)) for v in fused]
    
    def _fuse_personality_weights(self, matches: List[AnchorMatch]) -> Dict[str, float]:
        if not matches:
            return {}
        
        fused: Dict[str, float] = {}
        weight_sums: Dict[str, float] = {}
        
        for match in matches:
            contribution = match.similarity * match.anchor.priority
            for key, value in match.anchor.personality_weights.items():
                if key not in fused:
                    fused[key] = 0.0
                    weight_sums[key] = 0.0
                fused[key] += value * contribution
                weight_sums[key] += contribution
        
        for key in fused:
            if weight_sums[key] > 0:
                fused[key] /= weight_sums[key]
        
        return {k: min(1.0, max(0.0, v)) for k, v in fused.items()}
    
    def _calculate_confidence(self, matches: List[AnchorMatch]) -> float:
        if not matches:
            return 0.0
        
        if len(matches) == 1:
            return matches[0].similarity * matches[0].anchor.priority
        
        similarities = [m.similarity * m.anchor.priority for m in matches]
        max_sim = max(similarities)
        avg_sim = sum(similarities) / len(similarities)
        
        return 0.6 * max_sim + 0.4 * avg_sim
    
    def get_match_history(self, limit: int = 10) -> List[MatchResult]:
        return self._match_history[-limit:]
    
    def get_statistics(self) -> Dict[str, Any]:
        if not self._match_history:
            return {
                "total_matches": 0,
                "avg_confidence": 0.0,
                "most_matched_anchors": [],
            }
        
        anchor_counts: Dict[str, int] = {}
        total_confidence = 0.0
        
        for result in self._match_history:
            total_confidence += result.confidence
            for match in result.matches:
                key = match.anchor.text
                anchor_counts[key] = anchor_counts.get(key, 0) + 1
        
        sorted_anchors = sorted(
            anchor_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]
        
        return {
            "total_matches": len(self._match_history),
            "avg_confidence": total_confidence / len(self._match_history),
            "most_matched_anchors": sorted_anchors,
            "unique_anchors_matched": len(anchor_counts),
        }
    
    def clear_history(self) -> None:
        self._match_history = []
    
    def __repr__(self) -> str:
        return f"SemanticAnchorMatcher(anchors={len(self._anchors)}, threshold={self._similarity_threshold})"


def create_ikaros_matcher(
    similarity_threshold: float = 0.6,
    use_semantic_matching: bool = True,
) -> SemanticAnchorMatcher:
    return SemanticAnchorMatcher(
        anchors=IKAROS_CORE_ANCHORS,
        similarity_threshold=similarity_threshold,
        use_semantic_matching=use_semantic_matching,
    )
