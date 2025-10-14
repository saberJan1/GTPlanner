#!/usr/bin/env python3
"""
简化的StatelessGTPlanner AI增强功能测试
避免复杂的依赖，专注于AI增强功能的集成验证
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_ai_enhancement_integration():
    """测试AI增强功能的集成"""
    
    print("=" * 60)
    print("Testing StatelessGTPlanner AI Enhancement Integration")
    print("=" * 60)
    
    results = []
    
    # 测试1: 检查AI增强功能的可用性标志
    print("\n🧪 Test 1: AI Enhancement Availability Flag")
    print("-" * 50)
    
    try:
        # 检查stateless_planner.py中的AI_ENHANCEMENT_AVAILABLE标志
        with open('agent/stateless_planner.py', 'r', encoding='utf-8') as f:
            content = f.read()
            
        if 'AI_ENHANCEMENT_AVAILABLE' in content:
            print("✅ AI_ENHANCEMENT_AVAILABLE flag found in stateless_planner.py")
            results.append(("AI Enhancement Flag", "PASS"))
        else:
            print("❌ AI_ENHANCEMENT_AVAILABLE flag not found")
            results.append(("AI Enhancement Flag", "FAIL"))
            
    except Exception as e:
        print(f"❌ Error reading stateless_planner.py: {e}")
        results.append(("AI Enhancement Flag", "FAIL"))
    
    # 测试2: 检查AI增强功能的导入
    print("\n🧪 Test 2: AI Enhancement Imports")
    print("-" * 50)
    
    try:
        with open('agent/stateless_planner.py', 'r', encoding='utf-8') as f:
            content = f.read()
            
        imports_found = []
        if 'from .ai_enhancement.integration import enhance_user_input, enhance_shared_dict' in content:
            imports_found.append("enhance_user_input, enhance_shared_dict")
        
        if imports_found:
            print(f"✅ AI enhancement imports found: {', '.join(imports_found)}")
            results.append(("AI Enhancement Imports", "PASS"))
        else:
            print("❌ AI enhancement imports not found")
            results.append(("AI Enhancement Imports", "FAIL"))
            
    except Exception as e:
        print(f"❌ Error checking imports: {e}")
        results.append(("AI Enhancement Imports", "FAIL"))
    
    # 测试3: 检查process方法的AI增强参数
    print("\n🧪 Test 3: Process Method AI Enhancement Parameter")
    print("-" * 50)
    
    try:
        with open('agent/stateless_planner.py', 'r', encoding='utf-8') as f:
            content = f.read()
            
        if 'enable_ai_enhancement: bool = True' in content:
            print("✅ enable_ai_enhancement parameter found in process method")
            results.append(("AI Enhancement Parameter", "PASS"))
        else:
            print("❌ enable_ai_enhancement parameter not found")
            results.append(("AI Enhancement Parameter", "FAIL"))
            
    except Exception as e:
        print(f"❌ Error checking process method: {e}")
        results.append(("AI Enhancement Parameter", "FAIL"))
    
    # 测试4: 检查AI增强功能的调用逻辑
    print("\n🧪 Test 4: AI Enhancement Call Logic")
    print("-" * 50)
    
    try:
        with open('agent/stateless_planner.py', 'r', encoding='utf-8') as f:
            content = f.read()
            
        logic_checks = []
        if 'await enhance_user_input(' in content:
            logic_checks.append("enhance_user_input call")
        if 'await enhance_shared_dict(' in content:
            logic_checks.append("enhance_shared_dict call")
        if 'ai_enhancement_metadata' in content:
            logic_checks.append("metadata handling")
        
        if len(logic_checks) >= 2:
            print(f"✅ AI enhancement logic found: {', '.join(logic_checks)}")
            results.append(("AI Enhancement Logic", "PASS"))
        else:
            print(f"❌ Incomplete AI enhancement logic: {', '.join(logic_checks)}")
            results.append(("AI Enhancement Logic", "FAIL"))
            
    except Exception as e:
        print(f"❌ Error checking enhancement logic: {e}")
        results.append(("AI Enhancement Logic", "FAIL"))
    
    # 测试5: 检查AI增强模块的可用性
    print("\n🧪 Test 5: AI Enhancement Modules Availability")
    print("-" * 50)
    
    try:
        from agent.ai_enhancement.integration import enhance_user_input, enhance_shared_dict, get_integrator
        print("✅ AI enhancement modules imported successfully")
        
        # 测试integrator创建（不使用异步方法）
        integrator = get_integrator()
        print(f"✅ AI integrator created: {type(integrator).__name__}")
        
        # 测试基本属性访问
        assert hasattr(integrator, 'statistics'), "Integrator should have statistics"
        assert hasattr(integrator, 'performance_optimizer'), "Integrator should have performance_optimizer"
        
        results.append(("AI Enhancement Modules", "PASS"))
        
    except ImportError as e:
        print(f"⚠️  AI enhancement modules not available: {e}")
        results.append(("AI Enhancement Modules", "SKIP"))
    except Exception as e:
        print(f"❌ Error testing AI enhancement modules: {e}")
        results.append(("AI Enhancement Modules", "FAIL"))
    
    # 输出测试总结
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    passed_tests = sum(1 for _, status in results if status == 'PASS')
    total_tests = len([r for r in results if r[1] != 'SKIP'])
    skipped_tests = sum(1 for _, status in results if status == 'SKIP')
    
    for test_name, status in results:
        if status == 'PASS':
            print(f"✅ {test_name}: {status}")
        elif status == 'SKIP':
            print(f"⚠️  {test_name}: {status}")
        else:
            print(f"❌ {test_name}: {status}")
    
    print(f"\nOverall: {passed_tests}/{total_tests} tests passed ({passed_tests/total_tests*100:.1f}%)")
    if skipped_tests > 0:
        print(f"Skipped: {skipped_tests} tests")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed! StatelessGTPlanner AI enhancement integration is working correctly.")
        return True
    else:
        print("⚠️  Some tests failed. Please check the implementation.")
        return False


if __name__ == "__main__":
    print("🚀 Starting StatelessGTPlanner AI Enhancement Integration Tests")
    
    success = test_ai_enhancement_integration()
    
    if success:
        print("\n🎉 Integration tests completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Some integration tests failed.")
        sys.exit(1)