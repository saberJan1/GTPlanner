"""
Context-Aware Enhancer

This module provides context awareness capabilities including user preference learning,
project feature extraction, and intelligent recommendations.
"""

import json
import time
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field, asdict
from collections import defaultdict, deque
import logging

from .types import (
    UserPreference,
    ProjectFeature,
    ProjectType,
    ContextAwarenessConfig,
    UserIntent
)

logger = logging.getLogger(__name__)


@dataclass
class InteractionRecord:
    """交互记录"""
    timestamp: float
    user_input: str
    intent: UserIntent
    user_feedback: Optional[str] = None
    satisfaction_score: Optional[float] = None
    technologies_mentioned: List[str] = field(default_factory=list)
    project_context: Optional[Dict[str, Any]] = None


@dataclass
class EnhancedContext:
    """增强的上下文"""
    original_context: Dict[str, Any]
    learned_preferences: UserPreference
    extracted_features: ProjectFeature
    recommendations: List[str] = field(default_factory=list)
    confidence_score: float = 0.0
    enhancement_metadata: Dict[str, Any] = field(default_factory=dict)


class UserPreferenceLearner:
    """用户偏好学习器"""
    
    def __init__(self, config: ContextAwarenessConfig):
        self.config = config
        self.interaction_history: deque = deque(maxlen=config.max_history_items)
        self.preference_weights = defaultdict(float)
        self.technology_preferences = defaultdict(float)
        self.pattern_cache = {}

    def record_interaction(self, record: InteractionRecord):
        """记录用户交互"""
        if not self.config.enable_user_learning:
            return
        
        try:
            self.interaction_history.append(record)
            self._update_preferences(record)
            logger.debug(f"Recorded interaction: {record.intent.value}")
        except Exception as e:
            logger.error(f"Failed to record interaction: {e}")

    def learn_preferences(self) -> UserPreference:
        """学习用户偏好"""
        try:
            if not self.interaction_history:
                return UserPreference()
            
            # 分析语言偏好
            preferred_languages = self._analyze_language_preferences()
            
            # 分析框架偏好
            preferred_frameworks = self._analyze_framework_preferences()
            
            # 分析详细程度偏好
            detail_level = self._analyze_detail_level_preference()
            
            # 分析输出格式偏好
            output_format = self._analyze_output_format_preference()
            
            # 分析技术深度偏好
            technical_depth = self._analyze_technical_depth_preference()
            
            # 构建交互历史摘要
            interaction_summary = self._build_interaction_summary()
            
            return UserPreference(
                preferred_languages=preferred_languages,
                preferred_frameworks=preferred_frameworks,
                detail_level=detail_level,
                output_format=output_format,
                technical_depth=technical_depth,
                interaction_history=interaction_summary
            )
            
        except Exception as e:
            logger.error(f"Failed to learn preferences: {e}")
            return UserPreference()

    def _update_preferences(self, record: InteractionRecord):
        """更新偏好权重"""
        # 基于满意度更新权重
        satisfaction_weight = record.satisfaction_score or 0.5
        learning_rate = self.config.learning_rate
        
        # 更新意图偏好
        intent_key = f"intent_{record.intent.value}"
        self.preference_weights[intent_key] += learning_rate * satisfaction_weight
        
        # 更新技术偏好
        for tech in record.technologies_mentioned:
            tech_key = f"tech_{tech.lower()}"
            self.technology_preferences[tech_key] += learning_rate * satisfaction_weight
        
        # 衰减旧的偏好权重
        decay_factor = 0.99
        for key in self.preference_weights:
            self.preference_weights[key] *= decay_factor
        for key in self.technology_preferences:
            self.technology_preferences[key] *= decay_factor

    def _analyze_language_preferences(self) -> List[str]:
        """分析编程语言偏好"""
        language_mentions = defaultdict(int)
        
        # 常见编程语言关键词
        language_keywords = {
            "python": ["python", "py", "django", "flask", "fastapi"],
            "javascript": ["javascript", "js", "node", "react", "vue", "angular"],
            "java": ["java", "spring", "springboot"],
            "go": ["go", "golang", "gin"],
            "rust": ["rust", "cargo"],
            "cpp": ["c++", "cpp", "cmake"],
            "csharp": ["c#", "csharp", ".net", "dotnet"],
            "php": ["php", "laravel", "symfony"],
            "ruby": ["ruby", "rails"],
            "swift": ["swift", "ios"],
            "kotlin": ["kotlin", "android"]
        }
        
        for record in self.interaction_history:
            input_lower = record.user_input.lower()
            for language, keywords in language_keywords.items():
                for keyword in keywords:
                    if keyword in input_lower:
                        weight = record.satisfaction_score or 0.5
                        language_mentions[language] += weight
        
        # 返回前3个最常提及的语言
        sorted_languages = sorted(language_mentions.items(), key=lambda x: x[1], reverse=True)
        return [lang for lang, _ in sorted_languages[:3]]

    def _analyze_framework_preferences(self) -> List[str]:
        """分析框架偏好"""
        framework_mentions = defaultdict(int)
        
        # 常见框架关键词
        framework_keywords = [
            "react", "vue", "angular", "django", "flask", "fastapi", "spring",
            "express", "koa", "gin", "fiber", "laravel", "rails", "asp.net"
        ]
        
        for record in self.interaction_history:
            input_lower = record.user_input.lower()
            for framework in framework_keywords:
                if framework in input_lower:
                    weight = record.satisfaction_score or 0.5
                    framework_mentions[framework] += weight
        
        # 返回前5个最常提及的框架
        sorted_frameworks = sorted(framework_mentions.items(), key=lambda x: x[1], reverse=True)
        return [fw for fw, _ in sorted_frameworks[:5]]

    def _analyze_detail_level_preference(self) -> str:
        """分析详细程度偏好"""
        detail_indicators = {
            "brief": ["简单", "快速", "概述", "简要", "brief", "quick", "summary"],
            "detailed": ["详细", "具体", "完整", "detailed", "specific", "complete"],
            "comprehensive": ["全面", "深入", "彻底", "comprehensive", "thorough", "in-depth"]
        }
        
        level_scores = defaultdict(float)
        
        for record in self.interaction_history:
            input_lower = record.user_input.lower()
            weight = record.satisfaction_score or 0.5
            
            for level, indicators in detail_indicators.items():
                for indicator in indicators:
                    if indicator in input_lower:
                        level_scores[level] += weight
        
        if not level_scores:
            return "detailed"  # 默认值
        
        return max(level_scores, key=level_scores.get)

    def _analyze_output_format_preference(self) -> str:
        """分析输出格式偏好"""
        format_indicators = {
            "structured": ["结构", "列表", "分点", "structured", "list", "bullet"],
            "narrative": ["叙述", "故事", "流程", "narrative", "story", "flow"],
            "mixed": ["混合", "结合", "多样", "mixed", "combination", "various"]
        }
        
        format_scores = defaultdict(float)
        
        for record in self.interaction_history:
            input_lower = record.user_input.lower()
            weight = record.satisfaction_score or 0.5
            
            for format_type, indicators in format_indicators.items():
                for indicator in indicators:
                    if indicator in input_lower:
                        format_scores[format_type] += weight
        
        if not format_scores:
            return "structured"  # 默认值
        
        return max(format_scores, key=format_scores.get)

    def _analyze_technical_depth_preference(self) -> str:
        """分析技术深度偏好"""
        depth_indicators = {
            "beginner": ["初学", "入门", "基础", "简单", "beginner", "basic", "simple"],
            "intermediate": ["中级", "一般", "标准", "intermediate", "standard", "regular"],
            "advanced": ["高级", "深入", "专业", "复杂", "advanced", "deep", "professional", "complex"]
        }
        
        depth_scores = defaultdict(float)
        
        for record in self.interaction_history:
            input_lower = record.user_input.lower()
            weight = record.satisfaction_score or 0.5
            
            for depth, indicators in depth_indicators.items():
                for indicator in indicators:
                    if indicator in input_lower:
                        depth_scores[depth] += weight
        
        if not depth_scores:
            return "intermediate"  # 默认值
        
        return max(depth_scores, key=depth_scores.get)

    def _build_interaction_summary(self) -> Dict[str, Any]:
        """构建交互历史摘要"""
        if not self.interaction_history:
            return {}
        
        # 统计意图分布
        intent_counts = defaultdict(int)
        for record in self.interaction_history:
            intent_counts[record.intent.value] += 1
        
        # 计算平均满意度
        satisfaction_scores = [r.satisfaction_score for r in self.interaction_history if r.satisfaction_score]
        avg_satisfaction = sum(satisfaction_scores) / len(satisfaction_scores) if satisfaction_scores else 0.5
        
        # 最近的交互时间
        recent_interactions = sorted(self.interaction_history, key=lambda x: x.timestamp, reverse=True)[:5]
        recent_intents = [r.intent.value for r in recent_interactions]
        
        return {
            "total_interactions": len(self.interaction_history),
            "intent_distribution": dict(intent_counts),
            "average_satisfaction": avg_satisfaction,
            "recent_intents": recent_intents,
            "last_interaction_time": recent_interactions[0].timestamp if recent_interactions else 0
        }


class ProjectFeatureExtractor:
    """项目特征提取器"""
    
    def __init__(self, config: ContextAwarenessConfig):
        self.config = config
        
        # 项目类型关键词映射
        self.project_type_keywords = {
            ProjectType.WEB_APPLICATION: [
                "网站", "web", "前端", "后端", "全栈", "网页", "浏览器", "http", "api",
                "frontend", "backend", "fullstack", "website", "browser"
            ],
            ProjectType.MOBILE_APP: [
                "移动", "手机", "app", "android", "ios", "移动端", "手机应用",
                "mobile", "smartphone", "tablet", "react native", "flutter"
            ],
            ProjectType.API_SERVICE: [
                "api", "接口", "服务", "微服务", "restful", "graphql", "rpc",
                "service", "microservice", "endpoint", "rest", "grpc"
            ],
            ProjectType.DATA_ANALYSIS: [
                "数据", "分析", "统计", "机器学习", "数据科学", "可视化",
                "data", "analysis", "statistics", "ml", "data science", "visualization"
            ],
            ProjectType.AI_ML_PROJECT: [
                "人工智能", "机器学习", "深度学习", "神经网络", "ai", "ml", "dl",
                "artificial intelligence", "machine learning", "deep learning", "neural network"
            ],
            ProjectType.DESKTOP_APPLICATION: [
                "桌面", "客户端", "gui", "桌面应用", "本地应用",
                "desktop", "client", "gui", "native", "electron"
            ]
        }
        
        # 技术栈关键词
        self.technology_keywords = [
            # 前端
            "react", "vue", "angular", "svelte", "html", "css", "javascript", "typescript",
            # 后端
            "python", "java", "go", "rust", "php", "ruby", "c#", "node.js",
            # 框架
            "django", "flask", "fastapi", "spring", "gin", "express", "laravel", "rails",
            # 数据库
            "mysql", "postgresql", "mongodb", "redis", "sqlite", "oracle",
            # 云服务
            "aws", "azure", "gcp", "docker", "kubernetes", "terraform"
        ]

    def extract_features(self, user_input: str, context: Optional[Dict[str, Any]] = None) -> ProjectFeature:
        """提取项目特征"""
        try:
            if not self.config.enable_project_analysis:
                return ProjectFeature()
            
            input_lower = user_input.lower()
            
            # 识别项目类型
            project_type = self._identify_project_type(input_lower)
            
            # 提取技术栈
            technologies = self._extract_technologies(input_lower)
            
            # 评估复杂度
            complexity_level = self._assess_complexity(input_lower, technologies)
            
            # 提取目标受众
            target_audience = self._extract_target_audience(input_lower)
            
            # 提取业务领域
            business_domain = self._extract_business_domain(input_lower)
            
            # 估算时间线
            estimated_timeline = self._estimate_timeline(input_lower, complexity_level)
            
            # 提取关键需求
            key_requirements = self._extract_key_requirements(input_lower)
            
            return ProjectFeature(
                project_type=project_type,
                technologies=technologies,
                complexity_level=complexity_level,
                target_audience=target_audience,
                business_domain=business_domain,
                estimated_timeline=estimated_timeline,
                key_requirements=key_requirements
            )
            
        except Exception as e:
            logger.error(f"Failed to extract project features: {e}")
            return ProjectFeature()

    def _identify_project_type(self, input_text: str) -> ProjectType:
        """识别项目类型"""
        type_scores = defaultdict(int)
        
        for project_type, keywords in self.project_type_keywords.items():
            for keyword in keywords:
                if keyword in input_text:
                    type_scores[project_type] += 1
        
        if not type_scores:
            return ProjectType.UNKNOWN
        
        return max(type_scores, key=type_scores.get)

    def _extract_technologies(self, input_text: str) -> List[str]:
        """提取技术栈"""
        found_technologies = []
        
        for tech in self.technology_keywords:
            if tech in input_text:
                found_technologies.append(tech)
        
        return found_technologies[:10]  # 限制数量

    def _assess_complexity(self, input_text: str, technologies: List[str]) -> str:
        """评估项目复杂度"""
        complexity_indicators = {
            "simple": ["简单", "基础", "入门", "快速", "simple", "basic", "quick", "easy"],
            "moderate": ["中等", "标准", "一般", "moderate", "standard", "regular", "typical"],
            "complex": ["复杂", "高级", "企业级", "大规模", "complex", "advanced", "enterprise", "large-scale"]
        }
        
        complexity_scores = defaultdict(int)
        
        # 基于关键词评分
        for level, indicators in complexity_indicators.items():
            for indicator in indicators:
                if indicator in input_text:
                    complexity_scores[level] += 1
        
        # 基于技术栈数量调整
        tech_count = len(technologies)
        if tech_count >= 5:
            complexity_scores["complex"] += 2
        elif tech_count >= 3:
            complexity_scores["moderate"] += 1
        else:
            complexity_scores["simple"] += 1
        
        # 基于特定复杂技术调整
        complex_technologies = ["kubernetes", "microservice", "distributed", "blockchain", "ai", "ml"]
        for tech in technologies:
            if any(complex_tech in tech.lower() for complex_tech in complex_technologies):
                complexity_scores["complex"] += 1
        
        if not complexity_scores:
            return "moderate"
        
        return max(complexity_scores, key=complexity_scores.get)

    def _extract_target_audience(self, input_text: str) -> str:
        """提取目标受众"""
        audience_keywords = {
            "开发者": ["开发者", "程序员", "工程师", "developer", "programmer", "engineer"],
            "企业用户": ["企业", "公司", "商业", "business", "enterprise", "corporate"],
            "普通用户": ["用户", "消费者", "客户", "user", "consumer", "customer", "public"],
            "学生": ["学生", "学习", "教育", "student", "education", "learning"],
            "专业人士": ["专业", "专家", "行业", "professional", "expert", "industry"]
        }
        
        for audience, keywords in audience_keywords.items():
            for keyword in keywords:
                if keyword in input_text:
                    return audience
        
        return "普通用户"  # 默认值

    def _extract_business_domain(self, input_text: str) -> str:
        """提取业务领域"""
        domain_keywords = {
            "电商": ["电商", "购物", "商城", "ecommerce", "shopping", "retail"],
            "金融": ["金融", "银行", "支付", "finance", "banking", "payment"],
            "教育": ["教育", "学习", "培训", "education", "learning", "training"],
            "医疗": ["医疗", "健康", "医院", "healthcare", "medical", "hospital"],
            "社交": ["社交", "聊天", "社区", "social", "chat", "community"],
            "游戏": ["游戏", "娱乐", "game", "gaming", "entertainment"],
            "工具": ["工具", "效率", "办公", "tool", "productivity", "office"],
            "媒体": ["媒体", "内容", "新闻", "media", "content", "news"]
        }
        
        for domain, keywords in domain_keywords.items():
            for keyword in keywords:
                if keyword in input_text:
                    return domain
        
        return "通用"  # 默认值

    def _estimate_timeline(self, input_text: str, complexity: str) -> str:
        """估算开发时间线"""
        # 查找明确的时间表述
        time_patterns = [
            r"(\d+)\s*天", r"(\d+)\s*周", r"(\d+)\s*月", r"(\d+)\s*年",
            r"(\d+)\s*day", r"(\d+)\s*week", r"(\d+)\s*month", r"(\d+)\s*year"
        ]
        
        import re
        for pattern in time_patterns:
            match = re.search(pattern, input_text)
            if match:
                return f"约{match.group(0)}"
        
        # 基于复杂度估算
        complexity_timelines = {
            "simple": "1-2周",
            "moderate": "1-2个月", 
            "complex": "3-6个月"
        }
        
        return complexity_timelines.get(complexity, "待评估")

    def _extract_key_requirements(self, input_text: str) -> List[str]:
        """提取关键需求"""
        requirement_keywords = [
            "性能", "安全", "可扩展", "用户体验", "响应式", "移动端",
            "performance", "security", "scalable", "ux", "responsive", "mobile",
            "实时", "离线", "多语言", "国际化", "可维护",
            "realtime", "offline", "multilingual", "i18n", "maintainable"
        ]
        
        found_requirements = []
        for keyword in requirement_keywords:
            if keyword in input_text:
                found_requirements.append(keyword)
        
        return found_requirements[:8]  # 限制数量


class IntelligentRecommendationEngine:
    """智能推荐引擎"""
    
    def __init__(self, config: ContextAwarenessConfig):
        self.config = config
        
        # 推荐规则库
        self.recommendation_rules = {
            # 基于项目类型的推荐
            ProjectType.WEB_APPLICATION: {
                "frameworks": ["React + Node.js", "Vue + Express", "Django + PostgreSQL"],
                "tools": ["Webpack", "Vite", "Docker", "Nginx"],
                "practices": ["响应式设计", "SEO优化", "性能监控", "安全防护"]
            },
            ProjectType.MOBILE_APP: {
                "frameworks": ["React Native", "Flutter", "Swift/Kotlin"],
                "tools": ["Expo", "Firebase", "App Store Connect"],
                "practices": ["离线功能", "推送通知", "应用性能监控", "用户体验优化"]
            },
            ProjectType.API_SERVICE: {
                "frameworks": ["FastAPI", "Spring Boot", "Express.js", "Gin"],
                "tools": ["Swagger", "Postman", "Docker", "Kubernetes"],
                "practices": ["RESTful设计", "API版本控制", "限流防护", "文档自动化"]
            }
        }

    def generate_recommendations(
        self, 
        user_preference: UserPreference,
        project_feature: ProjectFeature,
        context: Optional[Dict[str, Any]] = None
    ) -> List[str]:
        """生成智能推荐"""
        try:
            if not self.config.enable_intelligent_recommendations:
                return []
            
            recommendations = []
            
            # 基于项目类型推荐
            type_recommendations = self._get_type_based_recommendations(project_feature)
            recommendations.extend(type_recommendations)
            
            # 基于用户偏好推荐
            preference_recommendations = self._get_preference_based_recommendations(user_preference, project_feature)
            recommendations.extend(preference_recommendations)
            
            # 基于复杂度推荐
            complexity_recommendations = self._get_complexity_based_recommendations(project_feature)
            recommendations.extend(complexity_recommendations)
            
            # 去重并排序
            unique_recommendations = list(dict.fromkeys(recommendations))
            
            # 根据置信度过滤
            filtered_recommendations = self._filter_by_confidence(unique_recommendations, user_preference, project_feature)
            
            return filtered_recommendations[:8]  # 限制推荐数量
            
        except Exception as e:
            logger.error(f"Failed to generate recommendations: {e}")
            return []

    def _get_type_based_recommendations(self, project_feature: ProjectFeature) -> List[str]:
        """基于项目类型的推荐"""
        if project_feature.project_type not in self.recommendation_rules:
            return []
        
        rules = self.recommendation_rules[project_feature.project_type]
        recommendations = []
        
        # 框架推荐
        if "frameworks" in rules:
            recommendations.extend([f"推荐框架: {fw}" for fw in rules["frameworks"][:2]])
        
        # 工具推荐
        if "tools" in rules:
            recommendations.extend([f"推荐工具: {tool}" for tool in rules["tools"][:2]])
        
        # 最佳实践推荐
        if "practices" in rules:
            recommendations.extend([f"建议实践: {practice}" for practice in rules["practices"][:2]])
        
        return recommendations

    def _get_preference_based_recommendations(self, user_preference: UserPreference, project_feature: ProjectFeature) -> List[str]:
        """基于用户偏好的推荐"""
        recommendations = []
        
        # 基于偏好语言推荐
        if user_preference.preferred_languages:
            lang = user_preference.preferred_languages[0]
            recommendations.append(f"基于您的偏好，建议使用 {lang} 技术栈")
        
        # 基于偏好框架推荐
        if user_preference.preferred_frameworks:
            fw = user_preference.preferred_frameworks[0]
            recommendations.append(f"推荐您熟悉的框架: {fw}")
        
        # 基于技术深度调整推荐
        if user_preference.technical_depth == "beginner":
            recommendations.append("建议选择学习曲线平缓的技术栈")
        elif user_preference.technical_depth == "advanced":
            recommendations.append("可以考虑使用前沿技术和最佳实践")
        
        # 基于详细程度偏好
        if user_preference.detail_level == "comprehensive":
            recommendations.append("建议制定详细的技术架构文档")
        
        return recommendations

    def _get_complexity_based_recommendations(self, project_feature: ProjectFeature) -> List[str]:
        """基于复杂度的推荐"""
        recommendations = []
        
        if project_feature.complexity_level == "simple":
            recommendations.extend([
                "建议使用成熟稳定的技术栈",
                "优先考虑开发效率和快速上线",
                "可以使用现成的模板和脚手架"
            ])
        elif project_feature.complexity_level == "complex":
            recommendations.extend([
                "建议采用微服务架构",
                "重点关注系统的可扩展性和可维护性",
                "考虑使用容器化部署",
                "建议引入自动化测试和CI/CD"
            ])
        else:  # moderate
            recommendations.extend([
                "建议采用模块化设计",
                "平衡开发效率和系统质量",
                "考虑未来的扩展需求"
            ])
        
        return recommendations

    def _filter_by_confidence(self, recommendations: List[str], user_preference: UserPreference, project_feature: ProjectFeature) -> List[str]:
        """根据置信度过滤推荐"""
        # 简单的置信度计算，可以后续优化
        filtered = []
        
        for rec in recommendations:
            confidence = self._calculate_recommendation_confidence(rec, user_preference, project_feature)
            if confidence >= self.config.recommendation_threshold:
                filtered.append(rec)
        
        return filtered

    def _calculate_recommendation_confidence(self, recommendation: str, user_preference: UserPreference, project_feature: ProjectFeature) -> float:
        """计算推荐置信度"""
        confidence = 0.5  # 基础置信度
        
        # 基于用户偏好调整
        if user_preference.preferred_languages:
            for lang in user_preference.preferred_languages:
                if lang.lower() in recommendation.lower():
                    confidence += 0.2
        
        if user_preference.preferred_frameworks:
            for fw in user_preference.preferred_frameworks:
                if fw.lower() in recommendation.lower():
                    confidence += 0.2
        
        # 基于项目特征调整
        if project_feature.technologies:
            for tech in project_feature.technologies:
                if tech.lower() in recommendation.lower():
                    confidence += 0.1
        
        return min(confidence, 1.0)


class ContextEnhancer:
    """上下文感知增强器主类"""
    
    def __init__(self, config: Optional[ContextAwarenessConfig] = None):
        self.config = config or ContextAwarenessConfig()
        self.preference_learner = UserPreferenceLearner(self.config)
        self.feature_extractor = ProjectFeatureExtractor(self.config)
        self.recommendation_engine = IntelligentRecommendationEngine(self.config)

    def enhance_context(
        self, 
        user_input: str,
        existing_context: Optional[Dict[str, Any]] = None,
        interaction_record: Optional[InteractionRecord] = None
    ) -> EnhancedContext:
        """增强上下文"""
        try:
            # 记录交互（如果提供）
            if interaction_record:
                self.preference_learner.record_interaction(interaction_record)
            
            # 学习用户偏好
            learned_preferences = self.preference_learner.learn_preferences()
            
            # 提取项目特征
            extracted_features = self.feature_extractor.extract_features(user_input, existing_context)
            
            # 生成智能推荐
            recommendations = self.recommendation_engine.generate_recommendations(
                learned_preferences, extracted_features, existing_context
            )
            
            # 计算增强置信度
            confidence_score = self._calculate_enhancement_confidence(
                learned_preferences, extracted_features, recommendations
            )
            
            # 构建增强元数据
            enhancement_metadata = {
                "enhancement_timestamp": time.time(),
                "preference_learning_enabled": self.config.enable_user_learning,
                "project_analysis_enabled": self.config.enable_project_analysis,
                "recommendations_enabled": self.config.enable_intelligent_recommendations,
                "total_interactions": len(self.preference_learner.interaction_history),
                "extracted_technologies": extracted_features.technologies,
                "identified_project_type": extracted_features.project_type.value
            }
            
            return EnhancedContext(
                original_context=existing_context or {},
                learned_preferences=learned_preferences,
                extracted_features=extracted_features,
                recommendations=recommendations,
                confidence_score=confidence_score,
                enhancement_metadata=enhancement_metadata
            )
            
        except Exception as e:
            logger.error(f"Context enhancement failed: {e}")
            return EnhancedContext(
                original_context=existing_context or {},
                learned_preferences=UserPreference(),
                extracted_features=ProjectFeature(),
                recommendations=[],
                confidence_score=0.0,
                enhancement_metadata={"error": str(e)}
            )

    def _calculate_enhancement_confidence(
        self, 
        preferences: UserPreference,
        features: ProjectFeature,
        recommendations: List[str]
    ) -> float:
        """计算增强置信度"""
        confidence_factors = []
        
        # 偏好学习置信度
        if preferences.interaction_history.get("total_interactions", 0) > 0:
            interaction_confidence = min(preferences.interaction_history["total_interactions"] / 10, 1.0)
            confidence_factors.append(interaction_confidence)
        
        # 特征提取置信度
        if features.project_type != ProjectType.UNKNOWN:
            confidence_factors.append(0.8)
        if features.technologies:
            tech_confidence = min(len(features.technologies) / 5, 1.0)
            confidence_factors.append(tech_confidence)
        
        # 推荐生成置信度
        if recommendations:
            rec_confidence = min(len(recommendations) / 5, 1.0)
            confidence_factors.append(rec_confidence)
        
        # 计算平均置信度
        if confidence_factors:
            return sum(confidence_factors) / len(confidence_factors)
        else:
            return 0.5  # 默认置信度

    def get_user_preferences(self) -> UserPreference:
        """获取当前用户偏好"""
        return self.preference_learner.learn_preferences()

    def record_user_feedback(self, interaction_record: InteractionRecord):
        """记录用户反馈"""
        self.preference_learner.record_interaction(interaction_record)

    def reset_learning_data(self):
        """重置学习数据"""
        self.preference_learner.interaction_history.clear()
        self.preference_learner.preference_weights.clear()
        self.preference_learner.technology_preferences.clear()
        logger.info("Learning data has been reset")