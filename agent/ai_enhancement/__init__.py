"""AI Enhancement module for GTPlanner
Provides intelligent prompt optimization and context-aware enhancements
"""

from .types import (
    UserIntent,
    ProjectType,
    UserPreference,
    ProjectFeature,
    OptimizationConfig,
    ContextAwarenessConfig,
    IntentAnalysisResult,
    ContextEnhancementResult,
    QualityAssessmentResult,
    OptimizationResult,
    EnhancedContext
)

from .prompt_optimizer import (
    PromptOptimizer,
    IntentAnalyzer,
    ContextEnhancer as PromptContextEnhancer,
    QualityAssessor
)

from .context_enhancer import (
    ContextEnhancer,
    UserPreferenceLearner,
    ProjectFeatureExtractor,
    IntelligentRecommendationEngine
)

from .config import (
    AIEnhancementConfig,
    ConfigManager,
    get_config_manager,
    get_config,
    update_config,
    save_config,
    reset_config,
    validate_config
)

from .cache import (
    AIEnhancementCache,
    get_cache,
    configure_cache,
    clear_cache,
    get_cache_stats,
    cleanup_cache
)

from .utils import (
    PerformanceMonitor,
    get_performance_monitor,
    performance_monitor,
    timing_decorator,
    TextProcessor,
    DataValidator,
    HashGenerator,
    RetryHandler,
    safe_json_loads,
    safe_get_nested,
    format_duration,
    get_memory_usage
)

__version__ = "1.0.0"
__author__ = "GTPlanner Team"

__all__ = [
    # Types
    "UserIntent",
    "ProjectType", 
    "UserPreference",
    "ProjectFeature",
    "OptimizationConfig",
    "ContextAwarenessConfig",
    "IntentAnalysisResult",
    "ContextEnhancementResult", 
    "QualityAssessmentResult",
    "OptimizationResult",
    "EnhancedContext",
    
    # Prompt Optimizer
    "PromptOptimizer",
    "IntentAnalyzer",
    "PromptContextEnhancer",
    "QualityAssessor",
    
    # Context Enhancer
    "ContextEnhancer",
    "UserPreferenceLearner",
    "ProjectFeatureExtractor",
    "IntelligentRecommendationEngine",
    
    # Configuration
    "AIEnhancementConfig",
    "ConfigManager",
    "get_config_manager",
    "get_config",
    "update_config",
    "save_config",
    "reset_config",
    "validate_config",
    
    # Cache
    "AIEnhancementCache",
    "get_cache",
    "configure_cache",
    "clear_cache",
    "get_cache_stats",
    "cleanup_cache",
    
    # Utils
    "PerformanceMonitor",
    "get_performance_monitor",
    "performance_monitor",
    "timing_decorator",
    "TextProcessor",
    "DataValidator",
    "HashGenerator",
    "RetryHandler",
    "safe_json_loads",
    "safe_get_nested",
    "format_duration",
    "get_memory_usage"
]