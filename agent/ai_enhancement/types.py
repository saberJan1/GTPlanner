"""
Type definitions for AI Enhancement module
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Literal
from enum import Enum


class UserIntent(Enum):
    """用户意图类型"""
    QUICK_PLANNING = "quick_planning"
    DEEP_DESIGN = "deep_design"
    RESEARCH = "research"
    TOOL_RECOMMENDATION = "tool_recommendation"
    GENERAL_INQUIRY = "general_inquiry"


class ProjectType(Enum):
    """项目类型"""
    WEB_APPLICATION = "web_application"
    MOBILE_APP = "mobile_app"
    API_SERVICE = "api_service"
    DATA_ANALYSIS = "data_analysis"
    AI_ML_PROJECT = "ai_ml_project"
    DESKTOP_APPLICATION = "desktop_application"
    UNKNOWN = "unknown"


@dataclass
class UserPreference:
    """用户偏好数据结构"""
    preferred_languages: List[str] = field(default_factory=list)
    preferred_frameworks: List[str] = field(default_factory=list)
    detail_level: Literal["brief", "detailed", "comprehensive"] = "detailed"
    output_format: Literal["structured", "narrative", "mixed"] = "structured"
    technical_depth: Literal["beginner", "intermediate", "advanced"] = "intermediate"
    interaction_history: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProjectFeature:
    """项目特征数据结构"""
    project_type: ProjectType = ProjectType.UNKNOWN
    technologies: List[str] = field(default_factory=list)
    complexity_level: Literal["simple", "moderate", "complex"] = "moderate"
    target_audience: str = ""
    business_domain: str = ""
    estimated_timeline: str = ""
    key_requirements: List[str] = field(default_factory=list)


@dataclass
class OptimizationConfig:
    """Prompt优化配置"""
    enable_intent_analysis: bool = True
    enable_context_enhancement: bool = True
    enable_quality_assessment: bool = True
    min_confidence_threshold: float = 0.7
    max_optimization_iterations: int = 3
    language_preference: Optional[str] = None


@dataclass
class ContextAwarenessConfig:
    """上下文感知配置"""
    enable_user_learning: bool = True
    enable_project_analysis: bool = True
    enable_intelligent_recommendations: bool = True
    learning_rate: float = 0.1
    max_history_items: int = 100
    recommendation_threshold: float = 0.6


@dataclass
class IntentAnalysisResult:
    """意图分析结果"""
    primary_intent: UserIntent
    confidence: float
    secondary_intents: List[UserIntent] = field(default_factory=list)
    extracted_keywords: List[str] = field(default_factory=list)
    complexity_indicators: Dict[str, float] = field(default_factory=dict)


@dataclass
class ContextEnhancementResult:
    """上下文增强结果"""
    enhanced_prompt: str
    added_context: Dict[str, Any] = field(default_factory=dict)
    confidence_score: float = 0.0
    enhancement_reasons: List[str] = field(default_factory=list)


@dataclass
class QualityAssessmentResult:
    """质量评估结果"""
    overall_score: float
    clarity_score: float
    completeness_score: float
    specificity_score: float
    improvement_suggestions: List[str] = field(default_factory=list)
    needs_optimization: bool = False


@dataclass
class OptimizationResult:
    """优化结果数据结构"""
    success: bool
    optimized_prompt: str
    original_prompt: str = ""
    optimization_reasons: List[str] = field(default_factory=list)
    intent_analysis: Optional[IntentAnalysisResult] = None
    context_enhancement: Optional[ContextEnhancementResult] = None
    quality_assessment: Optional[QualityAssessmentResult] = None
    performance_metrics: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EnhancedContext:
    """增强上下文结果"""
    success: bool
    enhanced_context: Dict[str, Any] = field(default_factory=dict)
    user_preferences: Optional[UserPreference] = None
    project_features: Optional[ProjectFeature] = None
    enhancement_reasons: List[str] = field(default_factory=list)
    confidence_score: float = 0.0


@dataclass
class EnhancementResult:
    """AI增强功能的通用结果类型"""
    success: bool
    result: Any = None
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    processing_time: float = 0.0


class EnhancementError(Exception):
    """AI增强功能异常类"""
    def __init__(self, message: str, error_code: Optional[str] = None):
        super().__init__(message)
        self.error_code = error_code


@dataclass
class EnhancementStatistics:
    """AI增强功能统计信息"""
    optimization_count: int = 0
    enhancement_count: int = 0
    cache_hit_count: int = 0
    total_processing_time: float = 0.0
    average_processing_time: float = 0.0
    error_count: int = 0
    
    def update_processing_time(self, processing_time: float):
        """更新处理时间统计"""
        self.total_processing_time += processing_time
        total_operations = self.optimization_count + self.enhancement_count
        if total_operations > 0:
            self.average_processing_time = self.total_processing_time / total_operations