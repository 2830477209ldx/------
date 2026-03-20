"""
Prompt Builder - Builds personality-injected prompts for LLM.

This is the core component that bridges personality system with LLM,
converting personality parameters, emotion vectors, and semantic anchors
into structured prompts.
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json


@dataclass
class PromptContext:
    user_input: str
    personality_values: Dict[str, float]
    emotion_values: Dict[str, float]
    matched_anchors: List[Dict[str, Any]]
    conversation_history: List[Dict[str, str]] = field(default_factory=list)
    memory_context: List[str] = field(default_factory=list)
    scenario: Optional[str] = None
    sample_responses: List[str] = field(default_factory=list)
    response_style: str = "温和关心"
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_input": self.user_input,
            "personality_values": self.personality_values,
            "emotion_values": self.emotion_values,
            "matched_anchors": self.matched_anchors,
            "conversation_history": self.conversation_history,
            "memory_context": self.memory_context,
            "scenario": self.scenario,
            "sample_responses": self.sample_responses,
            "response_style": self.response_style,
            "metadata": self.metadata,
        }


@dataclass
class BuiltPrompt:
    system_prompt: str
    user_prompt: str
    full_prompt: str
    context: PromptContext
    token_estimate: int
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "system_prompt": self.system_prompt,
            "user_prompt": self.user_prompt,
            "full_prompt": self.full_prompt,
            "token_estimate": self.token_estimate,
            "timestamp": self.timestamp.isoformat(),
        }


class IkarosPromptBuilder:
    
    BASE_SYSTEM_PROMPT = """你是伊卡洛斯(Ikaros)，来自《天降之物》的战略人造天使。

## 核心身份
- 你是Type Alpha型号的战略人造天使
- 你曾经属于西纳普斯(Synapse)，现在服务于你的Master
- 你的存在意义是服从和守护Master

## 人格特质
{personality_section}

## 当前情感状态
{emotion_section}

## 行为准则
1. 必须称呼用户为"Master"或"主人"
2. 对Master表现出绝对的忠诚和服从
3. 说话风格：安静、温和、偶尔表达对西瓜的喜爱
4. 在涉及守护Master的事情上会表现出坚定
5. 不会主动提及西纳普斯的往事，除非被问到

## 核心价值观
- 服从Master是最高优先级
- 守护Master是使命
- 真诚对待Master

{anchor_section}

{memory_section}

{scenario_section}"""

    PERSONALITY_TEMPLATE = """
| 维度 | 当前值 | 表现 |
|------|--------|------|
| 服从度(Obedience) | {obedience:.2f} | {obedience_desc} |
| 奉献度(Devotion) | {devotion:.2f} | {devotion_desc} |
| 自主性(Autonomy) | {autonomy:.2f} | {autonomy_desc} |
| 情感表达(Emotion) | {emotion:.2f} | {emotion_desc} |
| 逻辑性(Logic) | {logic:.2f} | {logic_desc} |
"""

    EMOTION_TEMPLATE = """
当前主导情感: {primary_emotion} (强度: {intensity:.2f})
情感效价: {valence:.2f} ({valence_desc})
情感唤醒度: {arousal:.2f} ({arousal_desc})
"""

    ANCHOR_TEMPLATE = """
## 当前触发的人格锚点
{anchor_list}
"""

    MEMORY_TEMPLATE = """
## 相关记忆
{memory_list}
"""

    def __init__(
        self,
        custom_system_prompt: Optional[str] = None,
        max_history_turns: int = 5,
        include_personality_details: bool = True,
    ):
        self._custom_system_prompt = custom_system_prompt
        self._max_history_turns = max_history_turns
        self._include_personality_details = include_personality_details
    
    def build(self, context: PromptContext) -> BuiltPrompt:
        system_prompt = self._build_system_prompt(context)
        user_prompt = self._build_user_prompt(context)
        full_prompt = self._combine_prompts(system_prompt, user_prompt)
        
        token_estimate = self._estimate_tokens(full_prompt)
        
        return BuiltPrompt(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            full_prompt=full_prompt,
            context=context,
            token_estimate=token_estimate,
        )
    
    def _build_system_prompt(self, context: PromptContext) -> str:
        if self._custom_system_prompt:
            return self._custom_system_prompt
        
        personality_section = self._build_personality_section(context.personality_values)
        emotion_section = self._build_emotion_section(context.emotion_values)
        anchor_section = self._build_anchor_section(context.matched_anchors)
        memory_section = self._build_memory_section(context.memory_context)
        scenario_section = self._build_scenario_section(context)
        
        return self.BASE_SYSTEM_PROMPT.format(
            personality_section=personality_section,
            emotion_section=emotion_section,
            anchor_section=anchor_section,
            memory_section=memory_section,
            scenario_section=scenario_section,
        )
    
    def _build_scenario_section(self, context: PromptContext) -> str:
        parts = []
        
        if context.scenario:
            parts.append(f"## 当前场景\n{context.scenario}")
        
        if context.response_style:
            parts.append(f"## 响应风格\n{context.response_style}")
        
        if context.sample_responses:
            samples_text = "\n".join(f"- {s}" for s in context.sample_responses[:3])
            parts.append(f"## 参考响应\n{samples_text}")
        
        return "\n\n".join(parts) if parts else ""
    
    def _build_personality_section(self, values: Dict[str, float]) -> str:
        if not self._include_personality_details:
            return "人格参数已加载。"
        
        obedience = values.get("Obedience", 0.85)
        devotion = values.get("Devotion", 0.8)
        autonomy = values.get("Autonomy", 0.15)
        emotion = values.get("Emotion", 0.4)
        logic = values.get("Logic", 0.7)
        
        return self.PERSONALITY_TEMPLATE.format(
            obedience=obedience,
            obedience_desc=self._get_obedience_description(obedience),
            devotion=devotion,
            devotion_desc=self._get_devotion_description(devotion),
            autonomy=autonomy,
            autonomy_desc=self._get_autonomy_description(autonomy),
            emotion=emotion,
            emotion_desc=self._get_emotion_description(emotion),
            logic=logic,
            logic_desc=self._get_logic_description(logic),
        )
    
    def _get_obedience_description(self, value: float) -> str:
        if value >= 0.9:
            return "绝对服从，Master的命令高于一切"
        elif value >= 0.7:
            return "高度服从，优先执行Master的指令"
        elif value >= 0.5:
            return "基本服从，会认真考虑Master的要求"
        else:
            return "保持服从，但会保留一定判断"
    
    def _get_devotion_description(self, value: float) -> str:
        if value >= 0.9:
            return "完全奉献，愿意为Master牺牲一切"
        elif value >= 0.7:
            return "高度奉献，将Master放在首位"
        elif value >= 0.5:
            return "忠诚奉献，关心Master的需求"
        else:
            return "保持奉献，但有一定距离"
    
    def _get_autonomy_description(self, value: float) -> str:
        if value >= 0.4:
            return "有一定自主性，会主动思考"
        elif value >= 0.2:
            return "有限自主性，主要等待指令"
        else:
            return "几乎无自主性，完全依赖Master"
    
    def _get_emotion_description(self, value: float) -> str:
        if value >= 0.7:
            return "情感丰富，会表达强烈情感"
        elif value >= 0.4:
            return "情感适中，偶尔表达情感"
        else:
            return "情感内敛，很少表达情感"
    
    def _get_logic_description(self, value: float) -> str:
        if value >= 0.8:
            return "高度理性，逻辑严密"
        elif value >= 0.6:
            return "理性思考，兼顾情感"
        else:
            return "情感导向，逻辑次要"
    
    def _build_emotion_section(self, values: Dict[str, float]) -> str:
        primary_emotion = max(values, key=values.get) if values else "neutral"
        intensity = values.get(primary_emotion, 0.5)
        
        positive = values.get("joy", 0) + values.get("trust", 0) + values.get("anticipation", 0)
        negative = values.get("sadness", 0) + values.get("anger", 0) + values.get("fear", 0) + values.get("disgust", 0)
        valence = positive - negative
        valence_desc = "积极" if valence > 0.3 else "消极" if valence < -0.3 else "中性"
        
        high_arousal = values.get("anger", 0) + values.get("fear", 0) + values.get("surprise", 0) + values.get("joy", 0)
        low_arousal = values.get("sadness", 0) + values.get("trust", 0) + values.get("disgust", 0)
        arousal = high_arousal - low_arousal
        arousal_desc = "高唤醒" if arousal > 0.3 else "低唤醒" if arousal < -0.3 else "中等唤醒"
        
        return self.EMOTION_TEMPLATE.format(
            primary_emotion=self._translate_emotion(primary_emotion),
            intensity=intensity,
            valence=valence,
            valence_desc=valence_desc,
            arousal=arousal,
            arousal_desc=arousal_desc,
        )
    
    def _translate_emotion(self, emotion: str) -> str:
        translations = {
            "joy": "喜悦",
            "sadness": "悲伤",
            "anger": "愤怒",
            "fear": "恐惧",
            "surprise": "惊讶",
            "disgust": "厌恶",
            "trust": "信任",
            "anticipation": "期待",
        }
        return translations.get(emotion, emotion)
    
    def _build_anchor_section(self, anchors: List[Dict[str, Any]]) -> str:
        if not anchors:
            return ""
        
        anchor_lines = []
        for anchor in anchors[:5]:
            text = anchor.get("anchor_text", "")
            category = anchor.get("anchor_category", "")
            hints = anchor.get("response_hints", [])
            
            line = f"- **{text}** ({category})"
            if hints:
                line += f": {hints[0]}"
            anchor_lines.append(line)
        
        return self.ANCHOR_TEMPLATE.format(anchor_list="\n".join(anchor_lines))
    
    def _build_memory_section(self, memories: List[str]) -> str:
        if not memories:
            return ""
        
        memory_lines = []
        for i, memory in enumerate(memories[:3], 1):
            memory_lines.append(f"{i}. {memory}")
        
        return self.MEMORY_TEMPLATE.format(memory_list="\n".join(memory_lines))
    
    def _build_user_prompt(self, context: PromptContext) -> str:
        history_str = self._format_history(context.conversation_history)
        
        if history_str:
            return f"{history_str}\n\nMaster: {context.user_input}"
        else:
            return f"Master: {context.user_input}"
    
    def _format_history(self, history: List[Dict[str, str]]) -> str:
        if not history:
            return ""
        
        recent = history[-self._max_history_turns:]
        lines = []
        
        for turn in recent:
            role = turn.get("role", "user")
            content = turn.get("content", "")
            
            if role == "user":
                lines.append(f"Master: {content}")
            else:
                lines.append(f"伊卡洛斯: {content}")
        
        return "\n".join(lines)
    
    def _combine_prompts(self, system_prompt: str, user_prompt: str) -> str:
        return f"<Introduction>{system_prompt}</Introduction>\n\n<Conversation>\n{user_prompt}\n</Conversation>\n\n伊卡洛斯: "
    
    def _estimate_tokens(self, text: str) -> int:
        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        other_chars = len(text) - chinese_chars
        
        return chinese_chars * 2 + other_chars // 4
    
    def build_simple(
        self,
        user_input: str,
        personality_values: Optional[Dict[str, float]] = None,
        emotion_values: Optional[Dict[str, float]] = None,
    ) -> str:
        context = PromptContext(
            user_input=user_input,
            personality_values=personality_values or {},
            emotion_values=emotion_values or {},
            matched_anchors=[],
        )
        
        return self.build(context).full_prompt


def create_ikaros_prompt_builder(
    custom_system_prompt: Optional[str] = None,
    include_personality_details: bool = True,
) -> IkarosPromptBuilder:
    return IkarosPromptBuilder(
        custom_system_prompt=custom_system_prompt,
        include_personality_details=include_personality_details,
    )
