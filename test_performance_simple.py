#!/usr/bin/env python3
"""
AI Enhancement Performance Optimization Simple Tests

简化版本的性能优化测试，专注于核心功能验证。
"""

import asyncio
import time
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_performance_optimizer_import():
    """测试性能优化器模块导入"""
    print("测试性能优化器模块导入...")
    
    try:
        from agent.ai_enhancement.performance_optimizer import (
            PerformanceOptimizer,
            AdvancedCache,
            ConcurrencyController,
            PerformanceMonitor,
            get_performance_optimizer,
            reset_performance_optimizer
        )
        print("✓ 性能优化器模块导入成功")
        return True
    except ImportError as e:
        print(f"✗ 性能优化器模块导入失败: {e}")
        return False

async def test_basic_cache():
    """测试基本缓存功能"""
    print("\n测试基本缓存功能...")
    
    try:
        from agent.ai_enhancement.performance_optimizer import AdvancedCache
        
        cache = AdvancedCache(max_size=3, default_ttl=60)
        
        # 测试基本设置和获取
        await cache.set("key1", "value1")
        result = await cache.get("key1")
        assert result == "value1", f"Expected 'value1', got {result}"
        
        # 测试不存在的键
        missing = await cache.get("nonexistent")
        assert missing is None, f"Expected None for missing key, got {missing}"
        
        # 测试统计信息
        stats = cache.get_stats()
        assert 'size' in stats, "Stats should contain size"
        assert stats['size'] == 1, f"Expected size 1, got {stats['size']}"
        
        print("✓ 基本缓存功能测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 基本缓存功能测试失败: {e}")
        return False

async def test_basic_monitor():
    """测试基本性能监控"""
    print("\n测试基本性能监控...")
    
    try:
        from agent.ai_enhancement.performance_optimizer import PerformanceMonitor
        
        monitor = PerformanceMonitor()
        
        # 测试基本记录
        await monitor.record_request_start("test_req")
        await monitor.record_request_end("test_req", 0.1, success=True, cache_hit=False)
        
        # 获取指标
        metrics = monitor.get_metrics()
        assert metrics['total_requests'] == 1, f"Expected 1 request, got {metrics['total_requests']}"
        # 注意：这里应该检查cache_hit_rate而不是cache_misses
        assert 'cache_hit_rate' in metrics, "Metrics should contain cache_hit_rate"
        
        print("✓ 基本性能监控测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 基本性能监控测试失败: {e}")
        return False

async def test_basic_optimizer():
    """测试基本优化器功能"""
    print("\n测试基本优化器功能...")
    
    try:
        from agent.ai_enhancement.performance_optimizer import PerformanceOptimizer
        
        optimizer = PerformanceOptimizer(cache_max_size=5, max_concurrent=2)
        
        # 测试缓存装饰器基本功能
        call_count = 0
        
        @optimizer.cached_async(ttl=60)
        async def simple_function(x):
            nonlocal call_count
            call_count += 1
            return x * 2
        
        # 第一次调用
        result1 = await simple_function(5)
        assert result1 == 10, f"Expected 10, got {result1}"
        assert call_count == 1, f"Expected 1 call, got {call_count}"
        
        # 第二次调用相同参数（应该使用缓存）
        result2 = await simple_function(5)
        assert result2 == 10, f"Expected 10, got {result2}"
        assert call_count == 1, f"Expected 1 call (cached), got {call_count}"
        
        # 不同参数的调用
        result3 = await simple_function(3)
        assert result3 == 6, f"Expected 6, got {result3}"
        assert call_count == 2, f"Expected 2 calls, got {call_count}"
        
        print("✓ 基本优化器功能测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 基本优化器功能测试失败: {e}")
        return False

async def test_global_optimizer():
    """测试全局优化器实例"""
    print("\n测试全局优化器实例...")
    
    try:
        from agent.ai_enhancement.performance_optimizer import get_performance_optimizer, reset_performance_optimizer
        
        # 获取全局实例
        optimizer1 = get_performance_optimizer()
        optimizer2 = get_performance_optimizer()
        
        # 应该是同一个实例
        assert optimizer1 is optimizer2, "Should return the same global instance"
        
        # 重置后应该是新实例
        reset_performance_optimizer()
        optimizer3 = get_performance_optimizer()
        assert optimizer3 is not optimizer1, "Should return a new instance after reset"
        
        print("✓ 全局优化器实例测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 全局优化器实例测试失败: {e}")
        return False

async def test_integration_basic():
    """测试与AI增强功能的基本集成"""
    print("\n测试与AI增强功能的基本集成...")
    
    try:
        from agent.ai_enhancement.integration import get_integrator
        
        integrator = get_integrator()
        
        # 验证集成器有性能优化器
        assert hasattr(integrator, 'performance_optimizer'), "Integrator should have performance_optimizer"
        
        # 测试统计信息获取
        stats = integrator.statistics
        assert hasattr(stats, 'optimization_count'), "Statistics should have optimization_count"
        
        print("✓ 与AI增强功能的基本集成测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 与AI增强功能的基本集成测试失败: {e}")
        return False

async def test_comprehensive_stats():
    """测试综合统计信息"""
    print("\n测试综合统计信息...")
    
    try:
        from agent.ai_enhancement.performance_optimizer import get_performance_optimizer
        
        optimizer = get_performance_optimizer()
        
        # 获取综合统计
        stats = await optimizer.get_comprehensive_stats()
        
        # 验证统计结构
        required_keys = ['cache', 'concurrency', 'performance', 'recent_performance', 'timestamp']
        for key in required_keys:
            assert key in stats, f"Stats should contain {key}"
        
        print("✓ 综合统计信息测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 综合统计信息测试失败: {e}")
        return False

async def main():
    """运行所有测试"""
    print("开始AI增强性能优化简化测试...")
    print("=" * 50)
    
    tests = [
        test_performance_optimizer_import,
        test_basic_cache,
        test_basic_monitor,
        test_basic_optimizer,
        test_global_optimizer,
        test_integration_basic,
        test_comprehensive_stats
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if asyncio.iscoroutinefunction(test):
                result = await test()
            else:
                result = test()
            
            if result:
                passed += 1
        except Exception as e:
            print(f"✗ 测试 {test.__name__} 发生异常: {e}")
    
    print("\n" + "=" * 50)
    print(f"测试完成: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有性能优化简化测试通过！")
        return 0
    else:
        print("❌ 部分测试失败")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)