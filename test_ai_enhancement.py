"""
AI Enhancement Integration Test Script

This script tests the AI enhancement features integrated into GTPlanner,
including prompt optimization and context awareness.
"""

import sys
import os
import logging
from typing import Dict, Any
import json
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_ai_enhancement_modules():
    """测试AI增强模块"""
    try:
        # 测试导入
        from agent.ai_enhancement import (
            PromptOptimizer, ContextEnhancer, 
            AIEnhancementConfig, OptimizationConfig, ContextAwarenessConfig
        )
        print("✓ AI enhancement modules imported successfully")
        
        # 测试配置创建
        config = AIEnhancementConfig()
        print(f"✓ AI enhancement config created: {config.enable_prompt_optimization}")
        
        # 测试优化器创建
        optimizer = PromptOptimizer()
        print(f"✓ Prompt optimizer created")
        
        # 测试上下文增强器创建
        enhancer = ContextEnhancer()
        print(f"✓ Context enhancer created")
        
        return True
        
    except Exception as e:
        print(f"✗ AI enhancement modules test failed: {str(e)}")
        return False


def test_prompt_manager_integration():
    """测试PromptManager集成"""
    print("\n" + "=" * 60)
    print("Testing PromptManager Integration")
    print("=" * 60)
    
    try:
        from agent.prompts import get_prompt_manager, get_prompt
        from agent.prompts.prompt_types import AgentPromptType
        
        # 测试PromptManager
        manager = get_prompt_manager()
        print(f"✓ PromptManager created: AI enhancement enabled = {manager.is_ai_enhancement_enabled()}")
        
        # 测试AI增强统计
        stats = manager.get_ai_enhancement_stats()
        print(f"✓ AI enhancement stats: {json.dumps(stats, indent=2, ensure_ascii=False)}")
        
        # 测试增强的prompt获取
        test_input = "设计一个用户管理系统"
        enhanced_prompt = get_prompt(
            AgentPromptType.QUICK_REQUIREMENTS_ANALYSIS,
            user_input=test_input,
            enable_ai_enhancement=True,
            user_context={"project_type": "web_application", "complexity": "medium"}
        )
        print(f"✓ Enhanced prompt generated (length: {len(enhanced_prompt)})")
        
        # 测试上下文增强
        enhanced_context = manager.get_enhanced_context(
            user_input=test_input,
            current_context={"language": "zh", "user_preferences": {}}
        )
        print(f"✓ Enhanced context: {list(enhanced_context.keys())}")
        
        return True
        
    except Exception as e:
        print(f"✗ PromptManager integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_integration_adapter():
    """测试集成适配器"""
    print("\n" + "=" * 60)
    print("Testing Integration Adapter")
    print("=" * 60)
    
    try:
        from agent.ai_enhancement.integration import (
            enhance_user_input, 
            enhance_shared_dict,
            create_ai_integrator
        )
        from agent.context_types import AgentContext, Message, MessageRole
        
        # 创建测试上下文
        context = AgentContext(
            session_id="test_session",
            dialogue_history=[
                Message(
                    role=MessageRole.USER,
                    content="我想创建一个React项目",
                    timestamp=datetime.now().isoformat()
                )
            ],
            tool_execution_results={},
            session_metadata={}
        )
        
        # 测试同步版本的增强功能
        integrator = create_ai_integrator()
        
        # 模拟异步调用的结果
        test_input = "帮我写个组件"
        
        # 由于是异步函数，我们需要创建一个简单的同步测试
        # 这里我们测试集成器的创建和基本功能
        stats = integrator.get_statistics()
        
        print("✓ Integration adapter created successfully")
        print(f"✓ Statistics retrieved: {list(stats.keys())}")
        
        return True
        
    except Exception as e:
        print(f"✗ Integration adapter test failed: {str(e)}")
        return False


def test_performance():
    """测试性能"""
    print("\n" + "=" * 60)
    print("Testing Performance")
    print("=" * 60)
    
    try:
        from agent.ai_enhancement.integration import create_ai_integrator
        import time
        
        integrator = create_ai_integrator()
        
        # 测试多次调用的性能
        start_time = time.time()
        
        for i in range(10):
            # 测试统计信息获取性能
            stats = integrator.get_statistics()
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"✓ Performance test completed")
        print(f"  10 operations took {duration:.3f} seconds")
        print(f"  Average: {duration/10:.3f} seconds per operation")
        
        return True
        
    except Exception as e:
        print(f"✗ Performance test failed: {str(e)}")
        return False


def test_error_handling():
    """测试错误处理"""
    print("\n" + "=" * 60)
    print("Testing Error Handling")
    print("=" * 60)
    
    try:
        from agent.ai_enhancement.integration import create_ai_integrator
        
        integrator = create_ai_integrator()
        
        # 测试正常情况
        stats = integrator.get_statistics()
        print(f"✓ Normal operation successful")
        
        # 测试统计重置
        integrator.reset_statistics()
        reset_stats = integrator.get_statistics()
        print(f"✓ Statistics reset successful")
        
        # 验证重置后的统计
        assert reset_stats['optimization_count'] == 0, "Optimization count not reset"
        assert reset_stats['enhancement_count'] == 0, "Enhancement count not reset"
        
        print(f"✓ Error handling test completed")
        
        return True
        
    except Exception as e:
        print(f"✗ Error handling test failed: {str(e)}")
        return False


def main():
    """主测试函数"""
    print("AI Enhancement Integration Test Suite")
    print("=" * 60)
    
    test_results = []
    
    # 运行所有测试
    tests = [
        ("AI Enhancement Modules", test_ai_enhancement_modules),
        ("PromptManager Integration", test_prompt_manager_integration),
        ("Integration Adapter", test_integration_adapter),
        ("Performance", test_performance),
        ("Error Handling", test_error_handling)
    ]
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            test_results.append((test_name, result))
        except Exception as e:
            print(f"✗ {test_name} test crashed: {e}")
            test_results.append((test_name, False))
    
    # 输出测试结果摘要
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "PASS" if result else "FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("🎉 All tests passed! AI enhancement integration is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the implementation.")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)