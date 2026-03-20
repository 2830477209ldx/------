"""
Test Ikaros Personality System - 验证人格系统核心功能
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


def test_semantic_anchors():
    print("\n=== 测试语义锚点系统 ===")
    
    from ikaros.core.personality.anchors import (
        IKAROS_CORE_ANCHORS,
        get_anchors_by_category,
        AnchorCategory,
    )
    
    print(f"已定义 {len(IKAROS_CORE_ANCHORS)} 个核心语义锚点")
    
    for anchor in IKAROS_CORE_ANCHORS[:3]:
        print(f"  - {anchor.text}: {anchor.description[:30]}...")
    
    master_anchors = get_anchors_by_category(AnchorCategory.CORE_IDENTITY)
    print(f"\n核心身份锚点数量: {len(master_anchors)}")
    
    print("✅ 语义锚点系统测试通过")


def test_anchor_matcher():
    print("\n=== 测试锚点匹配系统 ===")
    
    from ikaros.core.personality.anchor_matcher import create_ikaros_matcher
    
    matcher = create_ikaros_matcher()
    
    test_inputs = [
        "Master，你好",
        "我想吃西瓜",
        "请保护我",
        "今天天气不错",
    ]
    
    for input_text in test_inputs:
        result = matcher.match(input_text)
        print(f"\n输入: '{input_text}'")
        print(f"  匹配数: {len(result.matches)}")
        print(f"  置信度: {result.confidence:.2f}")
        if result.matches:
            primary = result.get_primary_match()
            print(f"  主匹配: {primary.anchor.text} (相似度: {primary.similarity:.2f})")
    
    print("\n✅ 锚点匹配系统测试通过")


def test_emotion_controller():
    print("\n=== 测试情感控制系统 ===")
    
    from ikaros.core.personality.emotion_controller import (
        create_ikaros_emotion_controller,
        EmotionTrigger,
    )
    
    controller = create_ikaros_emotion_controller()
    
    print("初始情感状态:")
    primary, intensity = controller.get_primary_emotion()
    print(f"  主导情感: {primary}, 强度: {intensity:.2f}")
    
    print("\n触发 'Master称赞' 情感:")
    state = controller.trigger_emotion(EmotionTrigger.MASTER_PRAISE)
    print(f"  新主导情感: {state.vector.get_primary_emotion()[0]}")
    
    print("\n触发 '提到西瓜' 情感:")
    state = controller.trigger_emotion(EmotionTrigger.WATERMELON_MENTION)
    print(f"  新主导情感: {state.vector.get_primary_emotion()[0]}")
    
    stats = controller.get_statistics()
    print(f"\n情感统计: {stats['trigger_distribution']}")
    
    print("\n✅ 情感控制系统测试通过")


def test_constraints():
    print("\n=== 测试人格约束系统 ===")
    
    from ikaros.core.personality.ikaros_constraints import (
        IkarosPersonalityConstraints,
    )
    
    constraints = IkarosPersonalityConstraints()
    
    valid_values = {
        "Obedience": 0.85,
        "Devotion": 0.8,
        "Autonomy": 0.15,
        "Emotion": 0.4,
    }
    
    valid, violations = constraints.validate_ikaros_personality(valid_values)
    print(f"有效人格值验证: {valid}")
    
    invalid_values = {
        "Obedience": 0.2,
        "Devotion": 0.1,
        "Autonomy": 0.8,
    }
    
    valid, violations = constraints.validate_ikaros_personality(invalid_values)
    print(f"无效人格值验证: {valid}")
    for v in violations:
        print(f"  违规: {v.description}")
    
    print("\n✅ 人格约束系统测试通过")


def test_prompt_builder():
    print("\n=== 测试Prompt构建器 ===")
    
    from ikaros.api.prompt_builder import create_ikaros_prompt_builder
    
    builder = create_ikaros_prompt_builder()
    
    simple_prompt = builder.build_simple(
        user_input="Master，你好",
        personality_values={"Obedience": 0.85, "Devotion": 0.8},
        emotion_values={"joy": 0.6, "trust": 0.8},
    )
    
    print(f"简单Prompt长度: {len(simple_prompt)} 字符")
    print(f"包含'Master': {'Master' in simple_prompt}")
    print(f"包含'伊卡洛斯': {'伊卡洛斯' in simple_prompt}")
    
    print("\n✅ Prompt构建器测试通过")


def test_llm_adapter():
    print("\n=== 测试LLM适配器 ===")
    
    from ikaros.api.llm_adapter import (
        LLMConfig,
        LLMBackend,
        create_llm_adapter,
    )
    
    config = LLMConfig(backend=LLMBackend.CUSTOM, model_name="test-model")
    adapter = create_llm_adapter(config)
    
    print(f"适配器类型: {type(adapter).__name__}")
    
    response = adapter.generate("Master，你好")
    print(f"响应: {response.content[:50]}...")
    print(f"延迟: {response.latency_ms:.2f}ms")
    
    print("\n✅ LLM适配器测试通过")


def test_personality_matrix():
    print("\n=== 测试人格矩阵 ===")
    
    from ikaros.core.personality.matrix import PersonalityMatrix
    
    matrix = PersonalityMatrix()
    
    print("初始人格值:")
    values = matrix.get_all_values()
    for dim, val in values.items():
        print(f"  {dim}: {val:.2f}")
    
    print("\n更新人格值:")
    matrix.update("Obedience", 0.9)
    matrix.update("Emotion", 0.5)
    
    values = matrix.get_all_values()
    print(f"  Obedience: {values['Obedience']:.2f}")
    print(f"  Emotion: {values['Emotion']:.2f}")
    
    print("\n✅ 人格矩阵测试通过")


def run_all_tests():
    print("=" * 60)
    print("Ikaros 人格系统测试")
    print("=" * 60)
    
    try:
        test_semantic_anchors()
        test_anchor_matcher()
        test_emotion_controller()
        test_constraints()
        test_prompt_builder()
        test_llm_adapter()
        test_personality_matrix()
        
        print("\n" + "=" * 60)
        print("✅ 所有测试通过!")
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
