"""
测试 PRDA 循环分离逻辑
验证修复后的 _organize_into_cycles() 方法正确分离循环
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from prda_extractor import PRDAExtractor, PRDASegment, PRDAType, Priority


def test_single_cycle():
    """测试单个完整的 PRDA 循环"""
    print("=" * 80)
    print("Test 1: Single Complete PRDA Cycle")
    print("=" * 80)
    
    segments = [
        PRDASegment(PRDAType.PERCEPTION, Priority.SECOND, 1, "Read file", metadata={'tool_name': 'read'}),
        PRDASegment(PRDAType.REASONING, Priority.THIRD, 2, "Analyzing...", thinking="Let me analyze this"),
        PRDASegment(PRDAType.DECISION, Priority.MOST_IMPORTANT, 2, "I will modify the file"),
        PRDASegment(PRDAType.ACTION, Priority.NOT_IMPORTANT, 3, "Write file", metadata={'tool_name': 'write'}),
    ]
    
    extractor = PRDAExtractor()
    cycles = extractor._organize_into_cycles(segments)
    
    assert len(cycles) == 1, f"Expected 1 cycle, got {len(cycles)}"
    assert len(cycles[0].perception) == 1
    assert len(cycles[0].reasoning) == 1
    assert len(cycles[0].decision) == 1
    assert len(cycles[0].action) == 1
    
    print("✅ PASSED: Single cycle correctly identified")
    print(f"   Cycle 1: P:{len(cycles[0].perception)} R:{len(cycles[0].reasoning)} D:{len(cycles[0].decision)} A:{len(cycles[0].action)}")
    print()


def test_multiple_cycles_with_reasoning():
    """测试多个循环，每个都有新的 reasoning"""
    print("=" * 80)
    print("Test 2: Multiple Cycles with New Reasoning")
    print("=" * 80)
    
    segments = [
        # Cycle 1
        PRDASegment(PRDAType.REASONING, Priority.THIRD, 1, "First thought", thinking="First thinking"),
        PRDASegment(PRDAType.DECISION, Priority.MOST_IMPORTANT, 1, "First decision"),
        PRDASegment(PRDAType.ACTION, Priority.NOT_IMPORTANT, 2, "First action", metadata={'tool_name': 'write'}),
        
        # Cycle 2 - New reasoning should start new cycle
        PRDASegment(PRDAType.REASONING, Priority.THIRD, 3, "Second thought", thinking="Second thinking"),
        PRDASegment(PRDAType.DECISION, Priority.MOST_IMPORTANT, 3, "Second decision"),
        PRDASegment(PRDAType.ACTION, Priority.NOT_IMPORTANT, 4, "Second action", metadata={'tool_name': 'write'}),
        
        # Cycle 3 - Another new reasoning
        PRDASegment(PRDAType.REASONING, Priority.THIRD, 5, "Third thought", thinking="Third thinking"),
        PRDASegment(PRDAType.DECISION, Priority.MOST_IMPORTANT, 5, "Third decision"),
    ]
    
    extractor = PRDAExtractor()
    cycles = extractor._organize_into_cycles(segments)
    
    assert len(cycles) == 3, f"Expected 3 cycles, got {len(cycles)}"
    
    # Verify each cycle has exactly 1 reasoning
    for i, cycle in enumerate(cycles, 1):
        assert len(cycle.reasoning) == 1, f"Cycle {i} should have 1 reasoning, got {len(cycle.reasoning)}"
    
    print("✅ PASSED: Multiple cycles correctly separated")
    for i, cycle in enumerate(cycles, 1):
        print(f"   Cycle {i}: P:{len(cycle.perception)} R:{len(cycle.reasoning)} D:{len(cycle.decision)} A:{len(cycle.action)}")
    print()


def test_cycles_without_action():
    """测试没有 action 的循环（只有 reasoning）"""
    print("=" * 80)
    print("Test 3: Cycles Without Action")
    print("=" * 80)
    
    segments = [
        # Cycle 1 - No action
        PRDASegment(PRDAType.REASONING, Priority.THIRD, 1, "First thought", thinking="First thinking"),
        PRDASegment(PRDAType.DECISION, Priority.MOST_IMPORTANT, 1, "First decision"),
        
        # Cycle 2 - New reasoning, no action
        PRDASegment(PRDAType.REASONING, Priority.THIRD, 2, "Second thought", thinking="Second thinking"),
        PRDASegment(PRDAType.DECISION, Priority.MOST_IMPORTANT, 2, "Second decision"),
        
        # Cycle 3 - Has action
        PRDASegment(PRDAType.REASONING, Priority.THIRD, 3, "Third thought", thinking="Third thinking"),
        PRDASegment(PRDAType.DECISION, Priority.MOST_IMPORTANT, 3, "Third decision"),
        PRDASegment(PRDAType.ACTION, Priority.NOT_IMPORTANT, 4, "Action", metadata={'tool_name': 'write'}),
    ]
    
    extractor = PRDAExtractor()
    cycles = extractor._organize_into_cycles(segments)
    
    assert len(cycles) == 3, f"Expected 3 cycles, got {len(cycles)}"
    assert len(cycles[0].action) == 0, "Cycle 1 should have no action"
    assert len(cycles[1].action) == 0, "Cycle 2 should have no action"
    assert len(cycles[2].action) == 1, "Cycle 3 should have 1 action"
    
    print("✅ PASSED: Cycles without action correctly handled")
    for i, cycle in enumerate(cycles, 1):
        print(f"   Cycle {i}: P:{len(cycle.perception)} R:{len(cycle.reasoning)} D:{len(cycle.decision)} A:{len(cycle.action)}")
    print()


def test_perception_distribution():
    """测试 perception 在多个循环中的分布"""
    print("=" * 80)
    print("Test 4: Perception Distribution Across Cycles")
    print("=" * 80)
    
    segments = [
        # Cycle 1 with perceptions
        PRDASegment(PRDAType.PERCEPTION, Priority.SECOND, 1, "Read 1", metadata={'tool_name': 'read'}),
        PRDASegment(PRDAType.PERCEPTION, Priority.SECOND, 2, "Read 2", metadata={'tool_name': 'read'}),
        PRDASegment(PRDAType.REASONING, Priority.THIRD, 3, "First thought", thinking="First thinking"),
        PRDASegment(PRDAType.ACTION, Priority.NOT_IMPORTANT, 4, "Action 1", metadata={'tool_name': 'write'}),
        
        # Cycle 2 with more perceptions
        PRDASegment(PRDAType.PERCEPTION, Priority.SECOND, 5, "Read 3", metadata={'tool_name': 'read'}),
        PRDASegment(PRDAType.REASONING, Priority.THIRD, 6, "Second thought", thinking="Second thinking"),
        PRDASegment(PRDAType.ACTION, Priority.NOT_IMPORTANT, 7, "Action 2", metadata={'tool_name': 'write'}),
    ]
    
    extractor = PRDAExtractor()
    cycles = extractor._organize_into_cycles(segments)
    
    assert len(cycles) == 2, f"Expected 2 cycles, got {len(cycles)}"
    assert len(cycles[0].perception) == 2, f"Cycle 1 should have 2 perceptions, got {len(cycles[0].perception)}"
    assert len(cycles[1].perception) == 1, f"Cycle 2 should have 1 perception, got {len(cycles[1].perception)}"
    
    print("✅ PASSED: Perceptions correctly distributed")
    for i, cycle in enumerate(cycles, 1):
        print(f"   Cycle {i}: P:{len(cycle.perception)} R:{len(cycle.reasoning)} D:{len(cycle.decision)} A:{len(cycle.action)}")
    print()


def test_error_handling():
    """测试错误处理"""
    print("=" * 80)
    print("Test 5: Error Handling")
    print("=" * 80)
    
    segments = [
        # Cycle 1 with error
        PRDASegment(PRDAType.REASONING, Priority.THIRD, 1, "First thought", thinking="First thinking"),
        PRDASegment(PRDAType.TOOL_USE_ERROR, Priority.MOST_IMPORTANT, 2, "Tool failed", metadata={'status': 'failed'}),
        
        # Cycle 2 after error
        PRDASegment(PRDAType.REASONING, Priority.THIRD, 3, "Second thought", thinking="Second thinking"),
        PRDASegment(PRDAType.ACTION, Priority.NOT_IMPORTANT, 4, "Action", metadata={'tool_name': 'write'}),
    ]
    
    extractor = PRDAExtractor()
    cycles = extractor._organize_into_cycles(segments)
    
    assert len(cycles) == 2, f"Expected 2 cycles, got {len(cycles)}"
    assert len(cycles[0].errors) == 1, "Cycle 1 should have 1 error"
    assert len(cycles[1].errors) == 0, "Cycle 2 should have no errors"
    
    print("✅ PASSED: Errors correctly handled")
    for i, cycle in enumerate(cycles, 1):
        print(f"   Cycle {i}: P:{len(cycle.perception)} R:{len(cycle.reasoning)} D:{len(cycle.decision)} A:{len(cycle.action)} E:{len(cycle.errors)}")
    print()


def run_all_tests():
    """运行所有测试"""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "PRDA Cycle Separation Tests" + " " * 31 + "║")
    print("╚" + "=" * 78 + "╝")
    print()
    
    try:
        test_single_cycle()
        test_multiple_cycles_with_reasoning()
        test_cycles_without_action()
        test_perception_distribution()
        test_error_handling()
        
        print("=" * 80)
        print("🎉 ALL TESTS PASSED!")
        print("=" * 80)
        print()
        print("✅ PRDA cycle separation logic is working correctly")
        print("✅ Bug fix verified: Cycles are no longer incorrectly merged")
        print()
        
    except AssertionError as e:
        print("=" * 80)
        print("❌ TEST FAILED!")
        print("=" * 80)
        print(f"Error: {e}")
        print()
        sys.exit(1)


if __name__ == '__main__':
    run_all_tests()

