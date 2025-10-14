"""
Intelligent Prompt Optimizer

This module provides intelligent prompt optimization capabilities including
intent analysis, context enhancement, and quality assessment.
"""

import re
import json
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
import logging

from .types import (
    UserIntent, 
    IntentAnalysisResult, 
    ContextEnhancementResult, 
    QualityAssessmentResult,
    OptimizationConfig,
    ProjectType,
    UserPreference,
    ProjectFeature
)

logger = logging.getLogger(__name__)


@dataclass
class OptimizationResult:
    """Prompt优化结果"""
    optimized_prompt: str
    original_prompt: str
    intent_analysis: IntentAnalysisResult
    context_enhancement: ContextEnhancementResult
    quality_assessment: QualityAssessmentResult
    optimization_applied: bool = False
    processing_time_ms: int = 0


class IntentAnalyzer:
    """意图分析器"""
    
    def __init__(self):
        # 意图关键词映射
        self.intent_keywords = {
            UserIntent.QUICK_PLANNING: [
                "快速", "简单", "概述", "大纲", "框架", "结构", "quick", "simple", "outline", "framework"
            ],
            UserIntent.DEEP_DESIGN: [
                "详细", "深入", "设计", "架构", "完整", "全面", "detailed", "deep", "design", "architecture", "comprehensive"
            ],
            UserIntent.RESEARCH: [
                "研究", "调研", "分析", "比较", "评估", "research", "analysis", "compare", "evaluate", "investigate"
            ],
            UserIntent.TOOL_RECOMMENDATION: [
                "推荐", "工具", "技术选型", "框架选择", "recommend", "tool", "technology", "framework", "library"
            ],
            UserIntent.GENERAL_INQUIRY: [
                "什么是", "如何", "为什么", "解释", "说明", "what", "how", "why", "explain", "describe"
            ]
        }
        
        # 复杂度指示词
        self.complexity_indicators = {
            "high": ["复杂", "高级", "企业级", "大规模", "complex", "advanced", "enterprise", "large-scale"],
            "medium": ["中等", "标准", "常规", "medium", "standard", "regular", "typical"],
            "low": ["简单", "基础", "入门", "simple", "basic", "beginner", "elementary"]
        }

    def analyze_intent(self, user_input: str) -> IntentAnalysisResult:
        """分析用户意图"""
        try:
            user_input_lower = user_input.lower()
            intent_scores = {}
            
            # 计算每个意图的匹配分数
            for intent, keywords in self.intent_keywords.items():
                score = 0
                matched_keywords = []
                
                for keyword in keywords:
                    if keyword.lower() in user_input_lower:
                        score += 1
                        matched_keywords.append(keyword)
                
                # 根据关键词长度和匹配数量调整分数
                if matched_keywords:
                    avg_keyword_length = sum(len(k) for k in matched_keywords) / len(matched_keywords)
                    score = score * (1 + avg_keyword_length / 10)
                
                intent_scores[intent] = score
            
            # 找到最高分意图
            if not intent_scores or max(intent_scores.values()) == 0:
                primary_intent = UserIntent.GENERAL_INQUIRY
                confidence = 0.5
            else:
                primary_intent = max(intent_scores, key=intent_scores.get)
                max_score = intent_scores[primary_intent]
                total_score = sum(intent_scores.values())
                confidence = max_score / total_score if total_score > 0 else 0.5
            
            # 找到次要意图
            secondary_intents = [
                intent for intent, score in intent_scores.items() 
                if intent != primary_intent and score > 0
            ]
            secondary_intents.sort(key=lambda x: intent_scores[x], reverse=True)
            secondary_intents = secondary_intents[:2]  # 最多保留2个次要意图
            
            # 提取关键词
            extracted_keywords = self._extract_keywords(user_input)
            
            # 分析复杂度指标
            complexity_indicators = self._analyze_complexity(user_input_lower)
            
            return IntentAnalysisResult(
                primary_intent=primary_intent,
                confidence=min(confidence, 1.0),
                secondary_intents=secondary_intents,
                extracted_keywords=extracted_keywords,
                complexity_indicators=complexity_indicators
            )
            
        except Exception as e:
            logger.error(f"Intent analysis failed: {e}")
            return IntentAnalysisResult(
                primary_intent=UserIntent.GENERAL_INQUIRY,
                confidence=0.5
            )

    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        # 简单的关键词提取，可以后续优化为更复杂的NLP方法
        words = re.findall(r'\b\w+\b', text.lower())
        
        # 过滤停用词
        stop_words = {
            "的", "是", "在", "有", "和", "与", "或", "但", "如果", "因为", "所以",
            "the", "is", "in", "and", "or", "but", "if", "because", "so", "a", "an"
        }
        
        keywords = [word for word in words if len(word) > 2 and word not in stop_words]
        
        # 返回前10个最相关的关键词
        return keywords[:10]

    def _analyze_complexity(self, text: str) -> Dict[str, float]:
        """分析复杂度指标"""
        complexity_scores = {"high": 0, "medium": 0, "low": 0}
        
        for level, indicators in self.complexity_indicators.items():
            for indicator in indicators:
                if indicator in text:
                    complexity_scores[level] += 1
        
        # 归一化分数
        total = sum(complexity_scores.values())
        if total > 0:
            complexity_scores = {k: v/total for k, v in complexity_scores.items()}
        
        return complexity_scores


class ContextEnhancer:
    """上下文增强器"""
    
    def __init__(self):
        self.enhancement_templates = {
            UserIntent.QUICK_PLANNING: {
                "prefix": "请为以下项目需求提供一个快速的规划方案：",
                "context_additions": [
                    "请包含主要功能模块",
                    "提供技术栈建议", 
                    "估算开发时间",
                    "列出关键里程碑"
                ]
            },
            UserIntent.DEEP_DESIGN: {
                "prefix": "请为以下项目需求提供详细的设计方案：",
                "context_additions": [
                    "请包含系统架构设计",
                    "详细的技术选型说明",
                    "数据库设计方案",
                    "API接口设计",
                    "安全性考虑",
                    "性能优化策略"
                ]
            },
            UserIntent.RESEARCH: {
                "prefix": "请对以下主题进行深入研究和分析：",
                "context_additions": [
                    "提供多个解决方案的对比",
                    "分析优缺点",
                    "给出推荐理由",
                    "包含最新的行业趋势"
                ]
            },
            UserIntent.TOOL_RECOMMENDATION: {
                "prefix": "请为以下需求推荐合适的工具和技术：",
                "context_additions": [
                    "考虑项目规模和复杂度",
                    "评估学习成本",
                    "考虑社区支持和生态",
                    "提供替代方案"
                ]
            }
        }

    def enhance_context(
        self, 
        original_prompt: str, 
        intent_result: IntentAnalysisResult,
        user_preference: Optional[UserPreference] = None,
        project_feature: Optional[ProjectFeature] = None
    ) -> ContextEnhancementResult:
        """增强上下文"""
        try:
            enhanced_prompt = original_prompt
            added_context = {}
            enhancement_reasons = []
            
            # 基于意图增强
            if intent_result.primary_intent in self.enhancement_templates:
                template = self.enhancement_templates[intent_result.primary_intent]
                
                # 添加前缀
                if not self._has_clear_instruction(original_prompt):
                    enhanced_prompt = f"{template['prefix']}\n\n{enhanced_prompt}"
                    enhancement_reasons.append("添加了明确的指令前缀")
                
                # 添加上下文要求
                context_requirements = self._select_context_requirements(
                    template['context_additions'], 
                    intent_result,
                    user_preference
                )
                
                if context_requirements:
                    enhanced_prompt += f"\n\n请确保包含以下内容：\n"
                    for req in context_requirements:
                        enhanced_prompt += f"- {req}\n"
                    
                    added_context["requirements"] = context_requirements
                    enhancement_reasons.append("添加了具体的内容要求")
            
            # 基于用户偏好增强
            if user_preference:
                preference_enhancements = self._apply_user_preferences(
                    enhanced_prompt, user_preference
                )
                enhanced_prompt = preference_enhancements["prompt"]
                added_context.update(preference_enhancements["context"])
                enhancement_reasons.extend(preference_enhancements["reasons"])
            
            # 基于项目特征增强
            if project_feature:
                project_enhancements = self._apply_project_features(
                    enhanced_prompt, project_feature
                )
                enhanced_prompt = project_enhancements["prompt"]
                added_context.update(project_enhancements["context"])
                enhancement_reasons.extend(project_enhancements["reasons"])
            
            # 计算置信度分数
            confidence_score = self._calculate_enhancement_confidence(
                original_prompt, enhanced_prompt, intent_result
            )
            
            return ContextEnhancementResult(
                enhanced_prompt=enhanced_prompt,
                added_context=added_context,
                confidence_score=confidence_score,
                enhancement_reasons=enhancement_reasons
            )
            
        except Exception as e:
            logger.error(f"Context enhancement failed: {e}")
            return ContextEnhancementResult(
                enhanced_prompt=original_prompt,
                confidence_score=0.0,
                enhancement_reasons=["增强过程中出现错误，使用原始prompt"]
            )

    def _has_clear_instruction(self, prompt: str) -> bool:
        """检查prompt是否已有明确指令"""
        instruction_indicators = ["请", "帮我", "如何", "设计", "规划", "分析", "please", "help", "how", "design"]
        prompt_lower = prompt.lower()
        return any(indicator in prompt_lower for indicator in instruction_indicators)

    def _select_context_requirements(
        self, 
        available_requirements: List[str], 
        intent_result: IntentAnalysisResult,
        user_preference: Optional[UserPreference]
    ) -> List[str]:
        """选择合适的上下文要求"""
        # 基于置信度和复杂度选择要求数量
        if intent_result.confidence > 0.8:
            max_requirements = 4
        elif intent_result.confidence > 0.6:
            max_requirements = 3
        else:
            max_requirements = 2
        
        # 基于用户偏好调整
        if user_preference:
            if user_preference.detail_level == "comprehensive":
                max_requirements = min(len(available_requirements), max_requirements + 2)
            elif user_preference.detail_level == "brief":
                max_requirements = max(1, max_requirements - 1)
        
        return available_requirements[:max_requirements]

    def _apply_user_preferences(self, prompt: str, preference: UserPreference) -> Dict[str, Any]:
        """应用用户偏好"""
        enhanced_prompt = prompt
        added_context = {}
        reasons = []
        
        # 技术深度偏好
        if preference.technical_depth == "advanced":
            enhanced_prompt += "\n\n请提供高级技术细节和最佳实践。"
            reasons.append("根据用户偏好添加了高级技术要求")
        elif preference.technical_depth == "beginner":
            enhanced_prompt += "\n\n请用简单易懂的方式解释，适合初学者理解。"
            reasons.append("根据用户偏好调整为初学者友好的表达")
        
        # 输出格式偏好
        if preference.output_format == "structured":
            enhanced_prompt += "\n\n请以结构化的格式输出，使用标题、列表和分段。"
            reasons.append("根据用户偏好要求结构化输出")
        
        # 偏好的技术栈
        if preference.preferred_frameworks:
            frameworks_str = "、".join(preference.preferred_frameworks[:3])
            enhanced_prompt += f"\n\n如果适用，请优先考虑使用：{frameworks_str}。"
            added_context["preferred_frameworks"] = preference.preferred_frameworks
            reasons.append("添加了用户偏好的技术框架")
        
        return {
            "prompt": enhanced_prompt,
            "context": added_context,
            "reasons": reasons
        }

    def _apply_project_features(self, prompt: str, feature: ProjectFeature) -> Dict[str, Any]:
        """应用项目特征"""
        enhanced_prompt = prompt
        added_context = {}
        reasons = []
        
        # 项目类型特定要求
        if feature.project_type != ProjectType.UNKNOWN:
            type_requirements = {
                ProjectType.WEB_APPLICATION: "考虑前端用户体验、后端API设计和数据库优化",
                ProjectType.MOBILE_APP: "考虑移动端性能、用户界面适配和离线功能",
                ProjectType.API_SERVICE: "重点关注API设计、性能优化和安全性",
                ProjectType.DATA_ANALYSIS: "注重数据处理效率、可视化和统计分析方法",
                ProjectType.AI_ML_PROJECT: "考虑模型选择、数据预处理和部署策略"
            }
            
            if feature.project_type in type_requirements:
                enhanced_prompt += f"\n\n项目类型相关要求：{type_requirements[feature.project_type]}。"
                reasons.append(f"添加了{feature.project_type.value}项目类型的特定要求")
        
        # 复杂度级别
        if feature.complexity_level == "complex":
            enhanced_prompt += "\n\n这是一个复杂项目，请提供企业级解决方案和架构考虑。"
            reasons.append("根据项目复杂度添加了企业级要求")
        elif feature.complexity_level == "simple":
            enhanced_prompt += "\n\n这是一个简单项目，请提供轻量级和快速实现的方案。"
            reasons.append("根据项目复杂度调整为轻量级方案")
        
        # 关键需求
        if feature.key_requirements:
            requirements_str = "、".join(feature.key_requirements[:3])
            enhanced_prompt += f"\n\n特别关注以下关键需求：{requirements_str}。"
            added_context["key_requirements"] = feature.key_requirements
            reasons.append("添加了项目的关键需求")
        
        return {
            "prompt": enhanced_prompt,
            "context": added_context,
            "reasons": reasons
        }

    def _calculate_enhancement_confidence(
        self, 
        original: str, 
        enhanced: str, 
        intent_result: IntentAnalysisResult
    ) -> float:
        """计算增强置信度"""
        # 基础置信度来自意图分析
        base_confidence = intent_result.confidence
        
        # 增强程度影响置信度
        enhancement_ratio = len(enhanced) / len(original) if len(original) > 0 else 1.0
        
        if 1.2 <= enhancement_ratio <= 2.0:  # 适度增强
            enhancement_factor = 1.1
        elif enhancement_ratio > 2.0:  # 过度增强
            enhancement_factor = 0.9
        else:  # 增强不足
            enhancement_factor = 0.95
        
        return min(base_confidence * enhancement_factor, 1.0)


class QualityAssessor:
    """质量评估器"""
    
    def __init__(self):
        self.quality_criteria = {
            "clarity": {
                "indicators": ["明确", "清楚", "具体", "详细", "clear", "specific", "detailed"],
                "negative_indicators": ["模糊", "不清楚", "含糊", "vague", "unclear", "ambiguous"]
            },
            "completeness": {
                "indicators": ["完整", "全面", "包含", "涵盖", "complete", "comprehensive", "include"],
                "negative_indicators": ["缺少", "遗漏", "不完整", "missing", "incomplete", "lack"]
            },
            "specificity": {
                "indicators": ["具体", "特定", "明确", "详细", "specific", "particular", "explicit"],
                "negative_indicators": ["泛泛", "笼统", "一般", "general", "generic", "broad"]
            }
        }

    def assess_quality(self, prompt: str, intent_result: IntentAnalysisResult) -> QualityAssessmentResult:
        """评估prompt质量"""
        try:
            # 计算各项质量分数
            clarity_score = self._assess_clarity(prompt)
            completeness_score = self._assess_completeness(prompt, intent_result)
            specificity_score = self._assess_specificity(prompt)
            
            # 计算总体分数
            overall_score = (clarity_score + completeness_score + specificity_score) / 3
            
            # 生成改进建议
            improvement_suggestions = self._generate_improvement_suggestions(
                clarity_score, completeness_score, specificity_score, prompt
            )
            
            # 判断是否需要优化
            needs_optimization = overall_score < 0.7 or any([
                clarity_score < 0.6,
                completeness_score < 0.6,
                specificity_score < 0.6
            ])
            
            return QualityAssessmentResult(
                overall_score=overall_score,
                clarity_score=clarity_score,
                completeness_score=completeness_score,
                specificity_score=specificity_score,
                improvement_suggestions=improvement_suggestions,
                needs_optimization=needs_optimization
            )
            
        except Exception as e:
            logger.error(f"Quality assessment failed: {e}")
            return QualityAssessmentResult(
                overall_score=0.5,
                clarity_score=0.5,
                completeness_score=0.5,
                specificity_score=0.5,
                improvement_suggestions=["质量评估过程中出现错误"],
                needs_optimization=True
            )

    def _assess_clarity(self, prompt: str) -> float:
        """评估清晰度"""
        prompt_lower = prompt.lower()
        
        positive_score = sum(1 for indicator in self.quality_criteria["clarity"]["indicators"] 
                           if indicator in prompt_lower)
        negative_score = sum(1 for indicator in self.quality_criteria["clarity"]["negative_indicators"] 
                           if indicator in prompt_lower)
        
        # 基于长度和结构的额外评分
        length_score = min(len(prompt) / 100, 1.0)  # 适当长度加分
        structure_score = 1.0 if any(char in prompt for char in ['。', '.', '？', '?']) else 0.5
        
        raw_score = (positive_score - negative_score * 0.5 + length_score + structure_score) / 4
        return max(0.0, min(1.0, raw_score))

    def _assess_completeness(self, prompt: str, intent_result: IntentAnalysisResult) -> float:
        """评估完整性"""
        prompt_lower = prompt.lower()
        
        # 基础完整性评分
        positive_score = sum(1 for indicator in self.quality_criteria["completeness"]["indicators"] 
                           if indicator in prompt_lower)
        negative_score = sum(1 for indicator in self.quality_criteria["completeness"]["negative_indicators"] 
                           if indicator in prompt_lower)
        
        # 基于意图的完整性要求
        intent_requirements = {
            UserIntent.QUICK_PLANNING: ["功能", "技术", "时间", "function", "technology", "time"],
            UserIntent.DEEP_DESIGN: ["架构", "设计", "数据库", "API", "architecture", "design", "database"],
            UserIntent.RESEARCH: ["分析", "比较", "评估", "analysis", "compare", "evaluate"],
            UserIntent.TOOL_RECOMMENDATION: ["需求", "场景", "要求", "requirement", "scenario", "need"]
        }
        
        intent_score = 0
        if intent_result.primary_intent in intent_requirements:
            requirements = intent_requirements[intent_result.primary_intent]
            intent_score = sum(1 for req in requirements if req in prompt_lower) / len(requirements)
        
        raw_score = (positive_score - negative_score * 0.5 + intent_score * 2) / 3
        return max(0.0, min(1.0, raw_score))

    def _assess_specificity(self, prompt: str) -> float:
        """评估具体性"""
        prompt_lower = prompt.lower()
        
        positive_score = sum(1 for indicator in self.quality_criteria["specificity"]["indicators"] 
                           if indicator in prompt_lower)
        negative_score = sum(1 for indicator in self.quality_criteria["specificity"]["negative_indicators"] 
                           if indicator in prompt_lower)
        
        # 检查具体的技术词汇、数字、名称等
        specific_patterns = [
            r'\d+',  # 数字
            r'[A-Z][a-z]+[A-Z][a-z]+',  # 驼峰命名（可能是技术名词）
            r'\b[A-Z]{2,}\b',  # 大写缩写
        ]
        
        pattern_score = sum(1 for pattern in specific_patterns 
                          if re.search(pattern, prompt)) / len(specific_patterns)
        
        raw_score = (positive_score - negative_score * 0.5 + pattern_score) / 2
        return max(0.0, min(1.0, raw_score))

    def _generate_improvement_suggestions(
        self, 
        clarity: float, 
        completeness: float, 
        specificity: float, 
        prompt: str
    ) -> List[str]:
        """生成改进建议"""
        suggestions = []
        
        if clarity < 0.7:
            suggestions.append("建议使用更清晰明确的表达，避免模糊词汇")
        
        if completeness < 0.7:
            suggestions.append("建议补充更多上下文信息和具体要求")
        
        if specificity < 0.7:
            suggestions.append("建议添加更具体的技术细节和量化指标")
        
        if len(prompt) < 50:
            suggestions.append("prompt过于简短，建议提供更多详细信息")
        
        if len(prompt) > 500:
            suggestions.append("prompt过长，建议精简并突出重点")
        
        return suggestions


class PromptOptimizer:
    """智能Prompt优化器主类"""
    
    def __init__(self, config: Optional[OptimizationConfig] = None):
        self.config = config or OptimizationConfig()
        self.intent_analyzer = IntentAnalyzer()
        self.context_enhancer = ContextEnhancer()
        self.quality_assessor = QualityAssessor()

    def optimize(
        self, 
        original_prompt: str,
        user_preference: Optional[UserPreference] = None,
        project_feature: Optional[ProjectFeature] = None
    ) -> OptimizationResult:
        """优化prompt"""
        import time
        start_time = time.time()
        
        try:
            # 1. 意图分析
            intent_result = None
            if self.config.enable_intent_analysis:
                intent_result = self.intent_analyzer.analyze_intent(original_prompt)
                logger.info(f"Intent analysis: {intent_result.primary_intent.value} (confidence: {intent_result.confidence:.2f})")
            
            # 2. 上下文增强
            context_result = None
            enhanced_prompt = original_prompt
            if self.config.enable_context_enhancement and intent_result:
                context_result = self.context_enhancer.enhance_context(
                    original_prompt, intent_result, user_preference, project_feature
                )
                enhanced_prompt = context_result.enhanced_prompt
                logger.info(f"Context enhancement applied: {len(context_result.enhancement_reasons)} improvements")
            
            # 3. 质量评估
            quality_result = None
            if self.config.enable_quality_assessment and intent_result:
                quality_result = self.quality_assessor.assess_quality(enhanced_prompt, intent_result)
                logger.info(f"Quality assessment: {quality_result.overall_score:.2f}")
            
            # 4. 决定是否应用优化
            optimization_applied = self._should_apply_optimization(
                intent_result, context_result, quality_result
            )
            
            final_prompt = enhanced_prompt if optimization_applied else original_prompt
            
            processing_time = int((time.time() - start_time) * 1000)
            
            return OptimizationResult(
                optimized_prompt=final_prompt,
                original_prompt=original_prompt,
                intent_analysis=intent_result or IntentAnalysisResult(
                    primary_intent=UserIntent.GENERAL_INQUIRY, confidence=0.5
                ),
                context_enhancement=context_result or ContextEnhancementResult(
                    enhanced_prompt=original_prompt
                ),
                quality_assessment=quality_result or QualityAssessmentResult(
                    overall_score=0.5, clarity_score=0.5, 
                    completeness_score=0.5, specificity_score=0.5
                ),
                optimization_applied=optimization_applied,
                processing_time_ms=processing_time
            )
            
        except Exception as e:
            logger.error(f"Prompt optimization failed: {e}")
            return OptimizationResult(
                optimized_prompt=original_prompt,
                original_prompt=original_prompt,
                intent_analysis=IntentAnalysisResult(
                    primary_intent=UserIntent.GENERAL_INQUIRY, confidence=0.0
                ),
                context_enhancement=ContextEnhancementResult(
                    enhanced_prompt=original_prompt
                ),
                quality_assessment=QualityAssessmentResult(
                    overall_score=0.0, clarity_score=0.0,
                    completeness_score=0.0, specificity_score=0.0
                ),
                optimization_applied=False,
                processing_time_ms=0
            )

    def _should_apply_optimization(
        self,
        intent_result: Optional[IntentAnalysisResult],
        context_result: Optional[ContextEnhancementResult], 
        quality_result: Optional[QualityAssessmentResult]
    ) -> bool:
        """判断是否应该应用优化"""
        # 如果意图分析置信度太低，不应用优化
        if intent_result and intent_result.confidence < self.config.min_confidence_threshold:
            return False
        
        # 如果上下文增强置信度太低，不应用优化
        if context_result and context_result.confidence_score < self.config.min_confidence_threshold:
            return False
        
        # 如果质量评估显示需要优化，应用优化
        if quality_result and quality_result.needs_optimization:
            return True
        
        # 如果有明显的增强效果，应用优化
        if context_result and len(context_result.enhancement_reasons) > 0:
            return True
        
        return False