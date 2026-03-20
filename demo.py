# -*- coding: utf-8 -*-
"""
Ikaros 功能演示
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


def demo():
    print("=" * 70)
    print("Ikaros Personality System Demo")
    print("=" * 70)
    
    # 1. Personality Matrix
    print("\n[1] Personality Matrix")
    print("-" * 40)
    
    from ikaros.core.personality import PersonalityMatrix
    
    matrix = PersonalityMatrix()
    values = matrix.get_all_values()
    print(f"Obedience: {values['Obedience']:.2f}")
    print(f"Emotion: {values['Emotion']:.2f}")
    print(f"Logic: {values['Logic']:.2f}")
    print(f"Introversion: {values['Introversion']:.2f}")
    
    # 2. Semantic Anchors
    print("\n[2] Semantic Anchors")
    print("-" * 40)
    
    from ikaros.core.personality import IKAROS_CORE_ANCHORS, create_ikaros_matcher
    
    print(f"Total anchors: {len(IKAROS_CORE_ANCHORS)}")
    
    print("\nMatching test:")
    matcher = create_ikaros_matcher()
    for inp in ["Master hello", "watermelon", "protect me"]:
        result = matcher.match(inp)
        if result.matches:
            primary = result.get_primary_match()
            print(f"  '{inp}' -> {primary.anchor.text}")
    
    # 3. Emotion Controller
    print("\n[3] Emotion Controller")
    print("-" * 40)
    
    from ikaros.core.personality import create_ikaros_emotion_controller, EmotionTrigger
    
    controller = create_ikaros_emotion_controller()
    primary, intensity = controller.get_primary_emotion()
    print(f"Initial: {primary}, {intensity:.2f}")
    
    controller.trigger_emotion(EmotionTrigger.WATERMELON_MENTION)
    primary, intensity = controller.get_primary_emotion()
    print(f"After watermelon: {primary}, {intensity:.2f}")
    
    # 4. Personality Engine
    print("\n[4] Personality Engine (Mock)")
    print("-" * 40)
    
    from ikaros.personality_engine import create_ikaros_engine
    
    engine = create_ikaros_engine(llm_backend="ollama")
    engine.initialize()
    
    result = engine.process("Master, hello")
    print(f"Input: {result.user_input}")
    print(f"Response: {result.response[:50]}...")
    
    print("\n" + "=" * 70)
    print("Demo Complete!")
    print("=" * 70)


if __name__ == "__main__":
    demo()
