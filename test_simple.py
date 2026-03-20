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
        from ikaros.core.personality.matrix import PersonalityMatrix, PersonalityConstraints
        print("    [OK] PersonalityMatrix imported")
    except Exception as e:
        print(f"    [FAIL] PersonalityMatrix: {e}")
        return False
    
    try:
        from ikaros.core.personality.tensor import PersonalityTensor
        print("    [OK] PersonalityTensor imported")
    except Exception as e:
        print(f"    [FAIL] PersonalityTensor: {e}")
        return False
    
    try:
        from ikaros.core.knowledge.emotion_vector import EmotionVector
        print("    [OK] EmotionVector imported")
    except Exception as e:
        print(f"    [FAIL] EmotionVector: {e}")
        return False
    
    print("\n[2] Testing PersonalityMatrix...")
    try:
        matrix = PersonalityMatrix()
        values = matrix.get_all_values()
        print(f"    Values: {values}")
        print("    [OK] PersonalityMatrix works")
    except Exception as e:
        print(f"    [FAIL] {e}")
        return False
    
    print("\n[3] Testing PersonalityTensor...")
    try:
        tensor = PersonalityTensor(dimensions=8, states=4, time_steps=10)
        values = tensor.get_current_values()
        print(f"    Shape: {tensor.shape}")
        print(f"    Current values: {values}")
        print("    [OK] PersonalityTensor works")
    except Exception as e:
        print(f"    [FAIL] {e}")
        return False
    
    print("\n[4] Testing EmotionVector...")
    try:
        emotion = EmotionVector()
        values = emotion.get_all_values()
        primary, intensity = emotion.get_primary_emotion()
        print(f"    Values: {values}")
        print(f"    Primary: {primary} ({intensity:.2f})")
        print("    [OK] EmotionVector works")
    except Exception as e:
        print(f"    [FAIL] {e}")
        return False
    
    print("\n[5] Testing PersonalityConstraints...")
    try:
        valid = PersonalityConstraints.validate_value("Obedience", 0.5)
        print(f"    validate_value('Obedience', 0.5) = {valid}")
        clamped = PersonalityConstraints.clamp_value("Obedience", 1.5)
        print(f"    clamp_value('Obedience', 1.5) = {clamped}")
        print("    [OK] PersonalityConstraints works")
    except Exception as e:
        print(f"    [FAIL] {e}")
        return False
    
    print("\n" + "=" * 60)
    print("All tests passed!")
    print("=" * 60)
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
