# AI增强功能 API 参考

## 模块概览

GTPlanner的AI增强功能提供了一套完整的API，用于智能优化用户输入和系统处理流程。

## 核心API

### agent.ai_enhancement.integration

#### enhance_user_input()

```python
async def enhance_user_input(
    user_input: str,
    context: AgentContext,
    streaming_session: Optional[StreamingSession] = None,
    language: Optional[str] = None
) -> Tuple[str, Dict[str, Any]]
```

**描述**: 增强用户输入，提供智能优化和上下文分析。

**参数**:
- `user_input` (str): 原始用户输入
- `context` (AgentContext): Agent上下文信息
- `streaming_session` (StreamingSession, 可选): 流式会话对象
- `language` (str, 可选): 语言代码 ('zh', 'en', 'ja', 'es', 'fr')

**返回值**:
- `Tuple[str, Dict[str, Any]]`: (增强后的输入, 元数据字典)

**示例**:
```python
enhanced_input, metadata = await enhance_user_input(
    "创建项目",
    context,
    streaming_session,
    "zh"
)
```

#### enhance_shared_dict()

```python
async def enhance_shared_dict(shared_dict: Dict[str, Any]) -> Dict[str, Any]
```

**描述**: 增强PocketFlow共享字典，添加AI分析结果。

**参数**:
- `shared_dict` (Dict[str, Any]): PocketFlow共享字典

**返回值**:
- `Dict[str, Any]`: 增强后的共享字典

**示例**:
```python
enhanced_shared = await enhance_shared_dict(shared_dict)
```

#### get_integrator()

```python
def get_integrator() -> AIEnhancementIntegrator
```

**描述**: 获取全局AI增强集成器实例。

**返回值**:
- `AIEnhancementIntegrator`: 集成器实例

#### create_ai_integrator()

```python
def create_ai_integrator() -> AIEnhancementIntegrator
```

**描述**: 创建新的AI增强集成器实例。

**返回值**:
- `AIEnhancementIntegrator`: 新的集成器实例

#### get_enhancement_statistics()

```python
def get_enhancement_statistics() -> Dict[str, Any]
```

**描述**: 获取AI增强功能的性能统计信息。

**返回值**:
```python
{
    "optimization_count": int,      # 优化次数
    "enhancement_count": int,       # 增强次数
    "cache_hit_count": int,        # 缓存命中次数
    "cache_stats": {
        "hit_rate": float,         # 缓存命中率
        "total_requests": int,     # 总请求数
        "cache_size": int          # 缓存大小
    },
    "config": Dict[str, Any]       # 当前配置
}
```

#### reset_enhancement_statistics()

```python
def reset_enhancement_statistics() -> None
```

**描述**: 重置所有性能统计信息。

### agent.ai_enhancement.prompt_optimizer

#### PromptOptimizer

```python
class PromptOptimizer:
    def __init__(self, config: OptimizationConfig)
    
    async def optimize_prompt(
        self,
        user_input: str,
        context: AgentContext,
        language: Optional[str] = None
    ) -> OptimizationResult
    
    async def analyze_intent(
        self,
        user_input: str,
        context: AgentContext
    ) -> IntentAnalysisResult
    
    async def assess_quality(
        self,
        original_prompt: str,
        optimized_prompt: str,
        context: AgentContext
    ) -> QualityAssessmentResult
```

**方法说明**:

##### optimize_prompt()

**描述**: 优化用户输入的提示词。

**参数**:
- `user_input` (str): 用户输入
- `context` (AgentContext): 上下文信息
- `language` (str, 可选): 语言代码

**返回值**:
- `OptimizationResult`: 优化结果对象

##### analyze_intent()

**描述**: 分析用户意图。

**返回值**:
- `IntentAnalysisResult`: 意图分析结果

##### assess_quality()

**描述**: 评估优化质量。

**返回值**:
- `QualityAssessmentResult`: 质量评估结果

### agent.ai_enhancement.context_enhancer

#### ContextEnhancer

```python
class ContextEnhancer:
    def __init__(self, config: ContextAwarenessConfig)
    
    async def enhance_context(
        self,
        context: AgentContext,
        user_input: str,
        language: Optional[str] = None
    ) -> ContextEnhancementResult
    
    async def extract_user_preferences(
        self,
        context: AgentContext
    ) -> List[UserPreference]
    
    async def identify_project_features(
        self,
        user_input: str,
        context: AgentContext
    ) -> List[ProjectFeature]
```

### agent.ai_enhancement.config

#### AIEnhancementConfig

```python
@dataclass
class AIEnhancementConfig:
    enabled: bool = True
    prompt_optimization_enabled: bool = True
    context_awareness_enabled: bool = True
    cache_config: Dict[str, Any] = field(default_factory=dict)
    performance_config: Dict[str, Any] = field(default_factory=dict)
    logging_config: Dict[str, Any] = field(default_factory=dict)
```

#### ConfigManager

```python
class ConfigManager:
    @staticmethod
    def load_config(config_path: Optional[str] = None) -> AIEnhancementConfig
    
    @staticmethod
    def save_config(config: AIEnhancementConfig, config_path: str) -> None
    
    @staticmethod
    def load_from_env() -> AIEnhancementConfig
    
    @staticmethod
    def get_default_config() -> AIEnhancementConfig
```

## 数据类型

### agent.ai_enhancement.types

#### OptimizationResult

```python
@dataclass
class OptimizationResult:
    success: bool
    optimized_prompt: str
    original_prompt: str
    optimization_reasons: List[str]
    intent_analysis: Optional[IntentAnalysisResult]
    context_enhancement: Optional[ContextEnhancementResult]
    quality_assessment: Optional[QualityAssessmentResult]
    performance_metrics: Dict[str, Any]
```

#### EnhancedContext

```python
@dataclass
class EnhancedContext:
    enhanced_context: Dict[str, Any]
    user_preferences: List[UserPreference]
    project_features: List[ProjectFeature]
    enhancement_reasons: List[str]
    confidence_score: float
```

#### IntentAnalysisResult

```python
@dataclass
class IntentAnalysisResult:
    primary_intent: UserIntent
    secondary_intents: List[UserIntent]
    confidence_score: float
    intent_categories: List[str]
    extracted_entities: Dict[str, Any]
```

#### ContextEnhancementResult

```python
@dataclass
class ContextEnhancementResult:
    enhanced_context: Dict[str, Any]
    user_preferences: List[UserPreference]
    project_features: List[ProjectFeature]
    enhancement_reasons: List[str]
    confidence_score: float
```

#### QualityAssessmentResult

```python
@dataclass
class QualityAssessmentResult:
    overall_score: float
    clarity_score: float
    completeness_score: float
    specificity_score: float
    improvement_suggestions: List[str]
    quality_metrics: Dict[str, Any]
```

#### UserIntent

```python
class UserIntent(Enum):
    CREATE_PROJECT = "create_project"
    MODIFY_CODE = "modify_code"
    DEBUG_ISSUE = "debug_issue"
    EXPLAIN_CONCEPT = "explain_concept"
    OPTIMIZE_PERFORMANCE = "optimize_performance"
    ADD_FEATURE = "add_feature"
    REFACTOR_CODE = "refactor_code"
    SETUP_ENVIRONMENT = "setup_environment"
    GENERATE_DOCUMENTATION = "generate_documentation"
    OTHER = "other"
```

#### ProjectType

```python
class ProjectType(Enum):
    WEB_APPLICATION = "web_application"
    MOBILE_APP = "mobile_app"
    DESKTOP_APPLICATION = "desktop_application"
    API_SERVICE = "api_service"
    DATA_SCIENCE = "data_science"
    MACHINE_LEARNING = "machine_learning"
    GAME_DEVELOPMENT = "game_development"
    AUTOMATION_SCRIPT = "automation_script"
    LIBRARY_PACKAGE = "library_package"
    OTHER = "other"
```

#### UserPreference

```python
@dataclass
class UserPreference:
    category: str
    preference: str
    confidence: float
    source: str
```

#### ProjectFeature

```python
@dataclass
class ProjectFeature:
    feature_type: str
    description: str
    priority: str
    complexity: str
    dependencies: List[str]
```

## 配置选项

### 环境变量

| 变量名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| `AI_ENHANCEMENT_ENABLED` | bool | true | 启用AI增强功能 |
| `AI_PROMPT_OPTIMIZATION_ENABLED` | bool | true | 启用提示词优化 |
| `AI_CONTEXT_AWARENESS_ENABLED` | bool | true | 启用上下文感知 |
| `AI_CACHE_ENABLED` | bool | true | 启用缓存 |
| `AI_CACHE_TTL` | int | 3600 | 缓存生存时间(秒) |
| `AI_CACHE_MAX_SIZE` | int | 1000 | 最大缓存条目数 |
| `AI_MAX_CONCURRENT_REQUESTS` | int | 10 | 最大并发请求数 |
| `AI_REQUEST_TIMEOUT` | float | 30.0 | 请求超时时间(秒) |
| `AI_LOG_LEVEL` | str | INFO | 日志级别 |

### 配置文件格式

```json
{
  "enabled": true,
  "prompt_optimization_enabled": true,
  "context_awareness_enabled": true,
  "cache_config": {
    "enabled": true,
    "ttl": 3600,
    "max_size": 1000
  },
  "performance_config": {
    "max_concurrent_requests": 10,
    "request_timeout": 30.0
  },
  "logging_config": {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  }
}
```

## 错误处理

### 异常类型

#### AIEnhancementError

```python
class AIEnhancementError(Exception):
    """AI增强功能基础异常"""
    pass
```

#### OptimizationError

```python
class OptimizationError(AIEnhancementError):
    """提示词优化异常"""
    pass
```

#### ContextEnhancementError

```python
class ContextEnhancementError(AIEnhancementError):
    """上下文增强异常"""
    pass
```

#### ConfigurationError

```python
class ConfigurationError(AIEnhancementError):
    """配置错误异常"""
    pass
```

### 错误处理示例

```python
from agent.ai_enhancement.integration import enhance_user_input
from agent.ai_enhancement.exceptions import AIEnhancementError

try:
    enhanced_input, metadata = await enhance_user_input(user_input, context)
except AIEnhancementError as e:
    logger.error(f"AI enhancement failed: {e}")
    # 使用原始输入作为降级方案
    enhanced_input = user_input
    metadata = {"error": str(e)}
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    enhanced_input = user_input
    metadata = {"error": "unexpected_error"}
```

## 性能考虑

### 缓存策略

AI增强功能使用多级缓存策略：

1. **内存缓存**: 最近使用的优化结果
2. **持久化缓存**: 长期存储常用优化模式
3. **智能失效**: 基于上下文变化的缓存失效

### 并发控制

- 使用信号量限制并发请求数量
- 实现请求队列和优先级处理
- 提供超时和取消机制

### 监控指标

```python
# 获取性能指标
stats = get_enhancement_statistics()

# 关键指标
cache_hit_rate = stats['cache_stats']['hit_rate']
avg_processing_time = stats['performance_metrics']['avg_processing_time']
error_rate = stats['performance_metrics']['error_rate']
```

## 最佳实践

### 1. 异步处理

```python
# 推荐：使用异步方法
enhanced_input, metadata = await enhance_user_input(user_input, context)

# 避免：阻塞调用
# enhanced_input = sync_enhance_user_input(user_input, context)
```

### 2. 错误处理

```python
# 推荐：提供降级方案
try:
    enhanced_input, metadata = await enhance_user_input(user_input, context)
except Exception as e:
    logger.warning(f"Enhancement failed, using original input: {e}")
    enhanced_input = user_input
    metadata = {"error": str(e)}
```

### 3. 配置管理

```python
# 推荐：使用环境变量或配置文件
config = ConfigManager.load_from_env()

# 避免：硬编码配置
# config = AIEnhancementConfig(enabled=True, ...)
```

### 4. 性能监控

```python
# 定期检查性能统计
stats = get_enhancement_statistics()
if stats['cache_stats']['hit_rate'] < 0.5:
    logger.warning("Low cache hit rate detected")
```

---

**注意**: 本API参考文档基于当前版本，可能会随着功能更新而变化。请定期检查最新版本的文档。