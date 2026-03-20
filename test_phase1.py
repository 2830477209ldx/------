"""
Test Phase 1 Evolution Modules.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


def main():
    print("=" * 60)
    print("Ikaros Phase 1 Evolution Modules Test")
    print("=" * 60)
    
    print("\n[1] Testing IntrospectionEngine...")
    try:
        from ikaros.evolution.phase1 import IntrospectionEngine, IntrospectionType
        engine = IntrospectionEngine()
        report = engine.introspect([IntrospectionType.STATE_ANALYSIS])
        print(f"    Report: {report.summary}")
        print(f"    Health: {report.overall_health:.1%}")
        print("    [OK] IntrospectionEngine works")
    except Exception as e:
        print(f"    [FAIL] {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n[2] Testing MetaLearner...")
    try:
        from ikaros.evolution.phase1 import MetaLearner, LearningDomain, LearningStrategy
        learner = MetaLearner(learning_rate=0.01)
        
        strategy = learner.select_strategy(LearningDomain.PERSONALITY)
        print(f"    Selected strategy: {strategy.value}")
        
        episode = learner.record_episode(
            domain=LearningDomain.PERSONALITY,
            strategy=strategy,
            input_data={"test": "data"},
            output_data={"result": "success"},
            success=True,
            performance_score=0.8
        )
        print(f"    Episode recorded: {episode.id[:8]}...")
        print("    [OK] MetaLearner works")
    except Exception as e:
        print(f"    [FAIL] {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n[3] Testing KnowledgeAccumulator...")
    try:
        from ikaros.evolution.phase1 import KnowledgeAccumulator, KnowledgeSource
        accumulator = KnowledgeAccumulator()
        
        entry_id = accumulator.submit(
            content="Test knowledge",
            source=KnowledgeSource.INSTRUCTION,
            confidence=0.7,
            tags=["test"]
        )
        print(f"    Entry submitted: {entry_id[:8]}...")
        
        accumulator.validate(entry_id, True, 0.1)
        stats = accumulator.get_statistics()
        print(f"    Stats: total={stats.total_entries}, accepted={stats.accepted_entries}")
        print("    [OK] KnowledgeAccumulator works")
    except Exception as e:
        print(f"    [FAIL] {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n[4] Testing EvolutionMonitor...")
    try:
        from ikaros.evolution.phase1 import EvolutionMonitor, MetricType, EvolutionPhase
        monitor = EvolutionMonitor()
        
        monitor.set_phase(EvolutionPhase.HOMEOSTATIC)
        
        snapshots = monitor.collect_metrics()
        print(f"    Metrics collected: {len(snapshots)}")
        
        checkpoint = monitor.create_checkpoint()
        print(f"    Checkpoint created: {checkpoint.id[:8]}...")
        
        summary = monitor.get_evolution_summary()
        print(f"    Phase: {summary['current_phase']}")
        print("    [OK] EvolutionMonitor works")
    except Exception as e:
        print(f"    [FAIL] {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n[5] Testing Integration...")
    try:
        from ikaros.core.personality import PersonalityMatrix
        from ikaros.core.knowledge import KnowledgeGraph, EmotionVector
        from ikaros.core.memory import ShortTermMemory
        from ikaros.evolution.phase1 import IntrospectionEngine, EvolutionMonitor
        
        matrix = PersonalityMatrix()
        emotion = EmotionVector()
        graph = KnowledgeGraph("integration")
        memory = ShortTermMemory()
        
        engine = IntrospectionEngine(
            personality_matrix=matrix,
            emotion_vector=emotion,
            knowledge_graph=graph,
            memory_system=memory
        )
        
        monitor = EvolutionMonitor(
            personality_matrix=matrix,
            emotion_vector=emotion,
            knowledge_graph=graph,
            memory_system=memory
        )
        
        report = engine.introspect()
        print(f"    Introspection: {report.overall_health:.1%} health")
        
        metrics = monitor.collect_metrics()
        print(f"    Monitor: {len(metrics)} metrics collected")
        print("    [OK] Integration works")
    except Exception as e:
        print(f"    [FAIL] {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "=" * 60)
    print("All Phase 1 tests passed!")
    print("=" * 60)
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
