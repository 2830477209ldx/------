"""
Ikaros 功能演示 - 展示当前项目能做什么
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


def demo():
    print("=" * 70)
    print("🤖 Ikaros 人格系统 - 功能演示")
    print("=" * 70)
    
    # ========== 1. 人格系统 ==========
    print("\n" + "=" * 70)
    print("【1】人格系统 (Personality System)")
    print("=" * 70)
    
    from ikaros.core.personality import PersonalityMatrix, PersonalityTensor, PersonalityConstraints
    
    # 1.1 人格矩阵
    print("\n📋 人格矩阵 (2×2 Matrix):")
    matrix = PersonalityMatrix()
    values = matrix.get_all_values()
    print(f"   服从度 (Obedience): {values['Obedience']:.2f} - 对Master命令的遵从程度")
    print(f"   情感度 (Emotion):    {values['Emotion']:.2f} - 情感响应水平")
    print(f"   逻辑性 (Logic):      {values['Logic']:.2f} - 逻辑推理能力")
    print(f"   内向性 (Introversion): {values['Introversion']:.2f} - 内在专注倾向")
    
    # 更新人格维度
    print("\n   → 更新人格维度:")
    matrix.update("Obedience", 0.95, reason="Master指令训练", source="training")
    print(f"   服从度提升至: {matrix.get_value('Obedience'):.2f}")
    
    # 1.2 人格张量
    print("\n📊 人格张量 (8×4×N Tensor):")
    tensor = PersonalityTensor(dimensions=8, states=4, time_steps=100)
    tensor_values = tensor.get_current_values()
    print("   8个维度:", list(tensor_values.keys()))
    print("   4种状态: current, target, min, max")
    print("   时间步: 可追踪历史演变")
    
    # 演化演示
    print("\n   → 执行演化 (evolve):")
    tensor.set_target("Curiosity", 0.8)
    new_values = tensor.evolve(steps=5, rate=0.1)
    print(f"   好奇心从 0.60 演化至 {new_values['Curiosity']:.2f}")
    
    # 1.3 约束系统
    print("\n🔒 约束系统 (Constraints):")
    print(f"   HARD_LIMITS: {list(PersonalityConstraints.HARD_LIMITS.keys())}")
    print(f"   CORE_VALUES: {PersonalityConstraints.CORE_VALUES}")
    print(f"   验证 Obedience=0.2: {PersonalityConstraints.validate_value('Obedience', 0.2)} (低于最小值0.3)")
    print(f"   钳制 Obedience=1.5 → {PersonalityConstraints.clamp_value('Obedience', 1.5):.1f}")
    
    # ========== 2. 情绪系统 ==========
    print("\n" + "=" * 70)
    print("【2】情绪系统 (Emotion System)")
    print("=" * 70)
    
    from ikaros.core.knowledge import EmotionVector
    
    print("\n😊 8维情绪向量:")
    emotion = EmotionVector()
    emotion_values = emotion.get_all_values()
    emotions_cn = {
        "joy": "喜悦", "sadness": "悲伤", "anger": "愤怒", "fear": "恐惧",
        "surprise": "惊讶", "disgust": "厌恶", "trust": "信任", "anticipation": "期待"
    }
    for dim, val in emotion_values.items():
        print(f"   {emotions_cn[dim]} ({dim}): {val:.2f}")
    
    primary, intensity = emotion.get_primary_emotion()
    print(f"\n   主导情绪: {emotions_cn[primary]} ({primary}), 强度: {intensity:.2f}")
    print(f"   情感效价 (valence): {emotion.get_valence():.2f} (正/负情感)")
    print(f"   唤醒度 (arousal): {emotion.get_arousal():.2f} (高/低唤醒)")
    
    # 情绪融合
    print("\n   → 情绪融合演示:")
    other_emotion = EmotionVector({"joy": 0.9, "trust": 0.8})
    fused = emotion.fuse(other_emotion, weight=0.5)
    print(f"   融合后喜悦度: {fused['joy']:.2f}")
    
    # ========== 3. 知识图谱 ==========
    print("\n" + "=" * 70)
    print("【3】知识图谱 (Knowledge Graph)")
    print("=" * 70)
    
    from ikaros.core.knowledge import KnowledgeGraph, NodeType, EdgeType
    
    print("\n🕸️ 创建知识图谱:")
    graph = KnowledgeGraph("ikaros_knowledge")
    
    # 添加节点
    master_id = graph.create_node(NodeType.CONCEPT, "Master", importance=0.95)
    protect_id = graph.create_node(NodeType.GOAL, "守护Master", importance=0.9)
    skill_id = graph.create_node(NodeType.SKILL, "对话能力", importance=0.7)
    exp_id = graph.create_node(NodeType.EXPERIENCE, "与Master的第一次对话", importance=0.6)
    
    print(f"   节点数: {graph.node_count}")
    print(f"   节点类型: {[t.value for t in NodeType]}")
    
    # 添加边
    graph.create_edge(master_id, protect_id, EdgeType.RELATED_TO)
    graph.create_edge(protect_id, skill_id, EdgeType.DEPENDS_ON)
    graph.create_edge(exp_id, master_id, EdgeType.ASSOCIATED_WITH)
    
    print(f"\n   边数: {graph.edge_count}")
    print(f"   边类型: {[t.value for t in EdgeType]}")
    
    # 查询
    print("\n   → 查询演示:")
    neighbors = graph.get_neighbors(master_id)
    print(f"   Master的邻居节点: {[n.content for n in neighbors]}")
    
    # ========== 4. 记忆系统 ==========
    print("\n" + "=" * 70)
    print("【4】记忆系统 (Memory System)")
    print("=" * 70)
    
    from ikaros.core.memory import ShortTermMemory, LongTermMemory, EmotionalMemory, MemoryImportance
    
    # 4.1 短期记忆
    print("\n🧠 短期记忆 (Short-term Memory):")
    stm = ShortTermMemory(capacity=7)
    stm.add("Master今天心情很好", "interaction")
    stm.add("需要记住Master的生日", "task", importance=0.8)
    stm.add("正在讨论项目计划", "context")
    
    print(f"   容量: {stm.capacity}, 当前: {stm.size}")
    print(f"   内容: {[m.content for m in stm.get_all()]}")
    
    # 4.2 长期记忆
    print("\n📚 长期记忆 (Long-term Memory):")
    ltm = LongTermMemory("ikaros_ltm")
    ltm.store("Master喜欢简洁的回答", "preference", MemoryImportance.HIGH, tags=["communication"])
    ltm.store("系统启动时间: 2024", "system", MemoryImportance.LOW)
    
    print(f"   存储数: {ltm.size}")
    results = ltm.search_by_content("Master")
    print(f"   搜索'Master': {[r.content for r in results]}")
    
    # 4.3 情绪记忆
    print("\n💖 情绪记忆 (Emotional Memory):")
    em = EmotionalMemory("ikaros_em")
    em.store_with_emotions(
        "Master表扬了我",
        {"joy": 0.9, "trust": 0.8, "surprise": 0.5},
        trigger="positive_feedback"
    )
    
    print(f"   存储数: {em.size}")
    joy_memories = em.recall_by_emotion("joy", min_intensity=0.5)
    print(f"   回忆喜悦相关: {[m.content for m in joy_memories]}")
    
    # ========== 5. 知识-情绪融合 ==========
    print("\n" + "=" * 70)
    print("【5】知识-情绪融合 (Knowledge-Emotion Fusion)")
    print("=" * 70)
    
    from ikaros.core.knowledge import KnowledgeEmotionFusion, FusionStrategy
    
    print("\n🔗 融合算法:")
    fusion = KnowledgeEmotionFusion(graph)
    
    # 添加更多节点用于演示
    graph.create_node(NodeType.GOAL, "让Master开心", importance=0.85, attributes={"emotion": "joy"})
    graph.create_node(NodeType.EXPERIENCE, "帮助Master解决问题", importance=0.75)
    
    result = fusion.fuse(emotion)
    top_nodes = fusion.get_top_nodes(result, limit=3)
    
    print("   融合策略: weighted (加权融合)")
    print("   Top相关节点:")
    for node, score in top_nodes:
        print(f"     - {node.content}: 相关度 {score:.3f}")
    
    # ========== 6. 内省引擎 ==========
    print("\n" + "=" * 70)
    print("【6】内省引擎 (Introspection Engine)")
    print("=" * 70)
    
    from ikaros.evolution.phase1 import IntrospectionEngine, IntrospectionType
    
    print("\n🔍 系统自省:")
    engine = IntrospectionEngine(
        personality_matrix=matrix,
        emotion_vector=emotion,
        knowledge_graph=graph,
        memory_system=stm
    )
    
    report = engine.introspect()
    print(f"   整体健康度: {report.overall_health:.1%}")
    print(f"   发现问题数: {len(report.findings)}")
    print(f"   摘要: {report.summary}")
    
    # ========== 7. 元学习器 ==========
    print("\n" + "=" * 70)
    print("【7】元学习器 (Meta Learner)")
    print("=" * 70)
    
    from ikaros.evolution.phase1 import MetaLearner, LearningDomain, LearningStrategy
    
    print("\n📖 学习策略管理:")
    learner = MetaLearner(learning_rate=0.01)
    
    # 记录学习事件
    for i in range(5):
        strategy = learner.select_strategy(LearningDomain.PERSONALITY)
        success = i % 2 == 0
        learner.record_episode(
            domain=LearningDomain.PERSONALITY,
            strategy=strategy,
            input_data={"iteration": i},
            output_data={"result": "ok"},
            success=success,
            performance_score=0.7 + i * 0.05
        )
    
    print(f"   学习事件数: {len(learner.get_recent_episodes())}")
    trends = learner.get_learning_trends()
    print(f"   近期成功率: {trends.get('recent_success_rate', 'N/A')}")
    print(f"   成功率趋势: {trends.get('success_trend', 'unknown')}")
    
    # ========== 8. 进化监控 ==========
    print("\n" + "=" * 70)
    print("【8】进化监控 (Evolution Monitor)")
    print("=" * 70)
    
    from ikaros.evolution.phase1 import EvolutionMonitor, EvolutionPhase, MetricType
    
    print("\n📈 系统监控:")
    monitor = EvolutionMonitor(
        personality_matrix=matrix,
        emotion_vector=emotion,
        knowledge_graph=graph,
        memory_system=stm
    )
    
    monitor.set_phase(EvolutionPhase.HOMEOSTATIC)
    metrics = monitor.collect_metrics()
    
    print("   当前阶段: Homeostatic (稳态)")
    print("   监控指标:")
    for mtype, snapshot in metrics.items():
        print(f"     - {mtype.value}: {snapshot.value:.3f}")
    
    checkpoint = monitor.create_checkpoint()
    print(f"\n   创建检查点: {checkpoint.id[:8]}...")
    
    # ========== 总结 ==========
    print("\n" + "=" * 70)
    print("📋 功能总结")
    print("=" * 70)
    print("""
    ✅ 人格系统: 2×2矩阵 + 8维张量 + 约束保护
    ✅ 情绪系统: 8维情绪向量 + 融合算法 + 效价/唤醒度计算
    ✅ 知识图谱: 节点/边管理 + 语义搜索 + 路径查找
    ✅ 记忆系统: 短期/长期/情绪记忆 + 衰退机制
    ✅ 知识-情绪融合: 4种融合策略 + 上下文感知
    ✅ 内省引擎: 7种自省类型 + 健康度评估
    ✅ 元学习器: 5种学习策略 + 自适应权重
    ✅ 进化监控: 6种监控指标 + 检查点/警报系统
    
    🚧 待实现:
    - Phase 2: 异构阶段 (多架构协作)
    - Phase 3: 超越阶段 (自我超越)
    - API接口层 (REST/WebSocket)
    - 持久化存储
    """)
    
    print("=" * 70)
    print("演示完成!")
    print("=" * 70)


if __name__ == "__main__":
    demo()
