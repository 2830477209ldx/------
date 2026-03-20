"""
Test Ikaros Extended Data - 测试扩展数据模块
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


def test_dialogue_samples():
    print("\n=== 测试对话样本库 ===")
    
    from ikaros.data.dialogue_samples import (
        IKAROS_DIALOGUE_SAMPLES,
        get_samples_by_category,
        find_matching_samples,
        DialogueCategory,
    )
    
    print(f"总对话样本数: {len(IKAROS_DIALOGUE_SAMPLES)}")
    
    stats = {}
    for sample in IKAROS_DIALOGUE_SAMPLES:
        cat = sample.category.value
        stats[cat] = stats.get(cat, 0) + 1
    
    print("分类统计:")
    for cat, count in sorted(stats.items()):
        print(f"  {cat}: {count}")
    
    test_inputs = ["Master你好", "我想吃西瓜", "保护我"]
    for inp in test_inputs:
        matches = find_matching_samples(inp)
        print(f"\n输入: '{inp}'")
        print(f"  匹配数: {len(matches)}")
        if matches:
            print(f"  响应示例: {matches[0].ikaros_response[:50]}...")
    
    print("\n✅ 对话样本库测试通过")


def test_knowledge_base():
    print("\n=== 测试知识库 ===")
    
    from ikaros.data.knowledge_base import (
        IKAROS_ENTITIES,
        IKAROS_KNOWLEDGE_TRIPLES,
        IKAROS_EMOTIONAL_REACTIONS,
        get_entity_by_name,
        get_related_entities,
        find_emotional_reaction,
        get_knowledge_summary,
    )
    
    summary = get_knowledge_summary()
    print(f"实体数量: {summary['entities_count']}")
    print(f"三元组数量: {summary['triples_count']}")
    print(f"情感反应数量: {summary['reactions_count']}")
    
    ikaros = get_entity_by_name("伊卡洛斯")
    if ikaros:
        print(f"\n伊卡洛斯实体:")
        print(f"  描述: {ikaros.description[:50]}...")
        print(f"  别名: {ikaros.aliases}")
    
    related = get_related_entities("伊卡洛斯")
    print(f"\n与伊卡洛斯相关的实体: {related}")
    
    reaction = find_emotional_reaction("Master受伤了")
    if reaction:
        print(f"\n情感反应测试:")
        print(f"  触发: {reaction.trigger}")
        print(f"  主导情感: {reaction.primary_emotion}")
        print(f"  行为反应: {reaction.behavioral_response}")
    
    print("\n✅ 知识库测试通过")


def test_emotion_config():
    print("\n=== 测试情感配置 ===")
    
    from ikaros.data.emotion_config import (
        IKAROS_SCENARIO_MAPPINGS,
        IKAROS_EMOTION_EXPRESSIONS,
        IKAROS_EMOTION_TRANSITIONS,
        find_scenario_mapping,
        get_expression_rule,
        ResponseStyle,
    )
    
    print(f"场景映射数量: {len(IKAROS_SCENARIO_MAPPINGS)}")
    print(f"情感表达规则数量: {len(IKAROS_EMOTION_EXPRESSIONS)}")
    print(f"情感转换规则数量: {len(IKAROS_EMOTION_TRANSITIONS)}")
    
    print("\n场景映射列表:")
    for mapping in IKAROS_SCENARIO_MAPPINGS[:5]:
        print(f"  - {mapping.scenario}: {mapping.primary_emotion}")
    
    scenario = find_scenario_mapping("Master受伤了")
    if scenario:
        print(f"\n场景匹配测试:")
        print(f"  场景: {scenario.scenario}")
        print(f"  主导情感: {scenario.primary_emotion}")
        print(f"  响应风格: {scenario.response_style.value}")
        print(f"  示例响应: {scenario.sample_responses[0][:50]}...")
    
    expression = get_expression_rule("devotion", 0.8)
    if expression:
        print(f"\n情感表达规则测试:")
        print(f"  情感: {expression.emotion}")
        print(f"  语音描述: {expression.voice_description}")
        print(f"  行为提示: {expression.behavioral_hints}")
    
    print("\n✅ 情感配置测试通过")


def test_scenario_trigger():
    print("\n=== 测试场景触发器 ===")
    
    from ikaros.data.scenario_trigger import create_scenario_trigger
    
    trigger = create_scenario_trigger()
    
    test_inputs = [
        "Master，早上好",
        "我想吃西瓜", "Master受伤了", "阿斯特里亚怎么样"]
    
    for inp in test_inputs:
        result = trigger.analyze(inp)
        print(f"\n输入: '{inp}'")
        print(f"  主导情感: {result.primary_emotion}")
        print(f"  情感强度: {result.emotion_intensity:.2f}")
        print(f"  响应风格: {result.suggested_response_style}")
        print(f"  置信度: {result.confidence:.2f}")
        if result.sample_responses:
            print(f"  示例响应: {result.sample_responses[0][:50]}...")
    
    stats = trigger.get_statistics()
    print(f"\n触发器统计:")
    print(f"  总触发次数: {stats['total_triggers']}")
    print(f"  平均置信度: {stats['avg_confidence']:.2f}")
    
    print("\n✅ 场景触发器测试通过")


def test_integration():
    print("\n=== 测试整合功能 ===")
    
    from ikaros.data import create_scenario_trigger, find_matching_samples, find_emotional_reaction
    
    trigger = create_scenario_trigger()
    
    complex_inputs = [
        "Master，今天天气真好，我想吃西瓜",
        "伊卡洛斯，敌人来了，请保护我",
        "阿斯特里亚和妮姆芙是你的妹妹吗？",
    ]
    
    for inp in complex_inputs:
        result = trigger.analyze(inp)
        
        dialogues = find_matching_samples(inp)
        reaction = find_emotional_reaction(inp)
        
        print(f"\n输入: '{inp}'")
        print(f"  匹配对话数: {len(dialogues)}")
        print(f"  情感反应: {reaction.trigger if reaction else '无'}")
        print(f"  主导情感: {result.primary_emotion}")
        print(f"  人格修正: {result.personality_modifiers}")
        print(f"  相关实体: {result.context.related_entities}")
    
    print("\n✅ 整合功能测试通过")


def run_all_tests():
    print("=" * 60)
    print("Ikaros 扩展数据模块测试")
    print("=" * 60)
    
    try:
        test_dialogue_samples()
        test_knowledge_base()
        test_emotion_config()
        test_scenario_trigger()
        test_integration()
        
        print("\n" + "=" * 60)
        print("✅ 所有扩展数据测试通过!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
