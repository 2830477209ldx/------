"""
Full module test for Ikaros Personality System.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

def main():
    print("=" * 60)
    print("Ikaros Personality System - Full Module Test")
    print("=" * 60)
    
    print("\n[1] Testing Personality Modules...")
    try:
        from ikaros.core.personality import PersonalityMatrix, PersonalityTensor, PersonalityConstraints
        matrix = PersonalityMatrix()
        tensor = PersonalityTensor(dimensions=8, states=4, time_steps=10)
        print(f"    PersonalityMatrix: {matrix}")
        print(f"    PersonalityTensor: {tensor}")
        print(f"    Constraints validate: {PersonalityConstraints.validate_value('Obedience', 0.5)}")
        print("    [OK] Personality modules work")
    except Exception as e:
        print(f"    [FAIL] {e}")
        return False
    
    print("\n[2] Testing Knowledge Modules...")
    try:
        from ikaros.core.knowledge import KnowledgeGraph, EmotionVector, KnowledgeEmotionFusion, NodeType, EdgeType
        graph = KnowledgeGraph("test")
        node_id = graph.create_node(NodeType.CONCEPT, "test concept")
        print(f"    KnowledgeGraph: {graph}")
        
        emotion = EmotionVector()
        print(f"    EmotionVector: {emotion}")
        
        fusion = KnowledgeEmotionFusion(graph)
        print(f"    KnowledgeEmotionFusion: {fusion}")
        print("    [OK] Knowledge modules work")
    except Exception as e:
        print(f"    [FAIL] {e}")
        return False
    
    print("\n[3] Testing Memory Modules...")
    try:
        from ikaros.core.memory import ShortTermMemory, LongTermMemory, EmotionalMemory, MemoryImportance
        stm = ShortTermMemory(capacity=5)
        stm.add("test memory", "general")
        print(f"    ShortTermMemory: {stm}")
        
        ltm = LongTermMemory("test")
        ltm.store("important memory", "experience", MemoryImportance.HIGH)
        print(f"    LongTermMemory: {ltm}")
        
        em = EmotionalMemory("test")
        em.store_with_emotions("happy memory", {"joy": 0.8, "trust": 0.6})
        print(f"    EmotionalMemory: {em}")
        print("    [OK] Memory modules work")
    except Exception as e:
        print(f"    [FAIL] {e}")
        return False
    
    print("\n[4] Testing Main Package Imports...")
    try:
        from ikaros import (
            PersonalityMatrix, PersonalityTensor, PersonalityConstraints,
            KnowledgeGraph, EmotionVector, KnowledgeEmotionFusion,
            ShortTermMemory, LongTermMemory, EmotionalMemory
        )
        print("    [OK] All main imports work")
    except Exception as e:
        print(f"    [FAIL] {e}")
        return False
    
    print("\n[5] Testing Integration...")
    try:
        matrix = PersonalityMatrix()
        emotion = EmotionVector()
        graph = KnowledgeGraph("integration_test")
        fusion = KnowledgeEmotionFusion(graph)
        
        graph.create_node(NodeType.CONCEPT, "Master", importance=0.9)
        graph.create_node(NodeType.GOAL, "Protect Master", importance=0.8)
        
        result = fusion.fuse(emotion)
        print(f"    Fusion result: {len(result.node_scores)} nodes scored")
        print("    [OK] Integration works")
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
