"""
Simple test script to verify Ikaros core modules.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


def main():
    print("=" * 60)
    print("Ikaros Personality System - Simple Test")
    print("=" * 60)
    
    print("\n[1] Testing imports...")
    
    try:
        from ikaros.core.personality.matrix import PersonalityMatrix
        print("    [OK] PersonalityMatrix imported")
    except Exception as e:
        print(f"    [FAIL] PersonalityMatrix: {e}")
        return False
    
    try:
        from ikaros.core.personality.constraints import PersonalityConstraints
        print("    [OK] PersonalityConstraints imported")
    except Exception as e:
        print(f"    [FAIL] PersonalityConstraints: {e}")
        return False
    
    try:
        from ikaros.core.personality.anchors import IKAROS_CORE_ANCHORS
        print("    [OK] IKAROS_CORE_ANCHORS imported")
    except Exception as e:
        print(f"    [FAIL] IKAROS_CORE_ANCHORS: {e}")
        return False
    
    try:
        from ikaros.core.knowledge.graph import KnowledgeGraph
        print("    [OK] KnowledgeGraph imported")
    except Exception as e:
        print(f"    [FAIL] KnowledgeGraph: {e}")
        return False
    
    try:
        from ikaros.core.knowledge.emotion_vector import EmotionVector
        print("    [OK] EmotionVector imported")
    except Exception as e:
        print(f"    [FAIL] EmotionVector: {e}")
        return False
    
    print("\n[2] Testing PersonalityMatrix...")
    matrix = PersonalityMatrix()
    values = matrix.get_all_values()
    print(f"    Obedience: {values['Obedience']:.2f}")
    print(f"    Emotion: {values['Emotion']:.2f}")
    
    print("\n[3] Testing Anchor Matcher...")
    from ikaros.core.personality.anchor_matcher import create_ikaros_matcher
    matcher = create_ikaros_matcher()
    result = matcher.match("Master你好")
    print(f"    Matches: {len(result.matches)}")
    
    print("\n" + "=" * 60)
    print("All tests passed!")
    print("=" * 60)
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
