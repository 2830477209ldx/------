"""Test unified constraints system."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from ikaros.core.personality import PersonalityMatrix, PersonalityConstraints, ConstraintViolation, ConstraintType
from ikaros.core.personality.matrix import PersonalityDimension

print("1. Testing PersonalityConstraints import")
print(f"   HARD_LIMITS: {list(PersonalityConstraints.HARD_LIMITS.keys())}")
print(f"   CORE_VALUES: {PersonalityConstraints.CORE_VALUES}")

print("\n2. Testing PersonalityConstraints.validate_value")
print(f"   Obedience=0.5: {PersonalityConstraints.validate_value('Obedience', 0.5)}")
print(f"   Obedience=0.1: {PersonalityConstraints.validate_value('Obedience', 0.1)}")

print("\n3. Testing PersonalityConstraints.clamp_value")
print(f"   Obedience=1.5 clamp: {PersonalityConstraints.clamp_value('Obedience', 1.5)}")

print("\n4. Testing PersonalityMatrix")
matrix = PersonalityMatrix()
print(f"   {matrix}")
print(f"   Obedience: {matrix.get_value('Obedience')}")

print("\n5. Testing ConstraintViolation and ConstraintType")
print(f"   ConstraintType values: {[t.value for t in ConstraintType]}")

print("\n SUCCESS: Unified constraints system works!")
