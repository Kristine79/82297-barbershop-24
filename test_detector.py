"""
Test script for Car Damage Detector
Run this to verify the detector is working correctly
"""

import numpy as np
from PIL import Image
import cv2
from car_damage_detector import CarDamageDetector
import utils

def create_test_image():
    """Create a simple test image"""
    # Create a 640x480 RGB image
    img = np.ones((480, 640, 3), dtype=np.uint8) * 200
    
    # Add some colored rectangles to simulate a car
    cv2.rectangle(img, (100, 100), (540, 380), (100, 100, 150), -1)  # Car body
    cv2.rectangle(img, (150, 150), (250, 250), (50, 50, 100), -1)    # Window
    cv2.rectangle(img, (390, 150), (490, 250), (50, 50, 100), -1)    # Window
    
    return img

def test_detector():
    """Test the damage detector"""
    print("=" * 60)
    print("Car Damage Detector Test")
    print("=" * 60)
    
    # Initialize detector
    print("\n1. Initializing detector...")
    detector = CarDamageDetector(confidence_threshold=0.5)
    print("   ✓ Detector initialized")
    
    # Create test image
    print("\n2. Creating test image...")
    test_img = create_test_image()
    print(f"   ✓ Test image created: {test_img.shape}")
    
    # Test detection
    print("\n3. Running damage detection...")
    results = detector.detect_damage(test_img)
    print(f"   ✓ Detection complete")
    print(f"   - Total damages detected: {results['total_damages']}")
    print(f"   - Total estimated cost: ${results['total_estimated_cost']:,}")
    print(f"   - Highest severity: {results['highest_severity']}")
    
    # Display individual detections
    if results['damages']:
        print("\n4. Damage Details:")
        for idx, damage in enumerate(results['damages'], 1):
            print(f"\n   Damage #{idx}:")
            print(f"   - Type: {damage['type']}")
            print(f"   - Severity: {damage['severity']}")
            print(f"   - Confidence: {damage['confidence']:.2%}")
            print(f"   - Location: {damage['location']}")
            print(f"   - Area: {damage['area_percentage']:.2f}%")
            print(f"   - Cost: ${damage['estimated_cost']:,}")
    
    # Test annotation
    print("\n5. Testing image annotation...")
    annotated = detector.annotate_image(test_img, results['damages'])
    print(f"   ✓ Image annotated: {annotated.shape}")
    
    # Test utilities
    print("\n6. Testing utility functions...")
    
    # Calculate stats
    stats = utils.calculate_damage_stats(results['damages'])
    print(f"   ✓ Stats calculated")
    print(f"   - Risk level: {stats['risk_level']}")
    print(f"   - Average confidence: {stats['average_confidence']:.2%}")
    
    # Create report
    image_info = utils.get_image_metadata(test_img)
    report = utils.create_damage_report(results['damages'], image_info)
    print(f"   ✓ Report generated")
    print(f"   - Report version: {report['report_metadata']['version']}")
    
    # Test image enhancement
    enhanced = utils.enhance_image(test_img)
    print(f"   ✓ Image enhanced: {enhanced.shape}")
    
    print("\n" + "=" * 60)
    print("All tests passed! ✓")
    print("=" * 60)
    
    return results

def test_decision_agent():
    """Test the decision agent"""
    from agentic.decision_agent import DecisionAgent
    from agentic.trace import build_decision_trace
    from agentic.explainer import build_customer_explanation, build_damage_story
    from agentic.strategies import build_repair_strategies
    
    print("\n" + "=" * 60)
    print("Decision Agent Test")
    print("=" * 60)
    
    # Initialize agent
    print("\n1. Initializing decision agent...")
    agent = DecisionAgent(policies_dir="policies")
    print("   ✓ Agent initialized")
    
    # Create test detections
    test_detections = [
        {
            "type": "Scratch",
            "severity": "Light",
            "confidence": 0.85,
            "bbox": [100, 100, 200, 150],
            "area_percentage": 2.5,
            "estimated_cost": 250,
            "location": "upper left"
        },
        {
            "type": "Dent",
            "severity": "Moderate",
            "confidence": 0.78,
            "bbox": [300, 200, 400, 280],
            "area_percentage": 4.2,
            "estimated_cost": 600,
            "location": "middle center"
        }
    ]
    
    # Make decision
    print("\n2. Making decision...")
    decision = agent.decide(test_detections)
    print(f"   ✓ Decision made: {decision['action']}")
    print(f"   - Reason: {decision['reason']}")
    print(f"   - Confidence: {decision['confidence']:.2%}")
    
    # Build decision trace
    print("\n3. Building decision trace...")
    trace = build_decision_trace(decision, test_detections)
    print(f"   ✓ Trace built with {len(trace['steps'])} steps")
    
    # Build customer explanation
    print("\n4. Building customer explanation...")
    explanation = build_customer_explanation(decision, test_detections)
    print(f"   ✓ Explanation generated")
    print(f"   - Summary: {explanation['summary'][:80]}...")
    
    # Build damage story
    print("\n5. Building damage story...")
    story = build_damage_story(test_detections)
    print(f"   ✓ Story generated")
    print(f"   - Overview: {story['overview'][:80]}...")
    
    # Build repair strategies
    print("\n6. Building repair strategies...")
    strategies = build_repair_strategies(test_detections)
    print(f"   ✓ {len(strategies)} strategies generated")
    for strategy in strategies:
        print(f"   - {strategy['name']} (Risk: {strategy['risk_level']})")
    
    print("\n" + "=" * 60)
    print("Decision agent tests passed! ✓")
    print("=" * 60)

if __name__ == "__main__":
    try:
        # Test detector
        results = test_detector()
        
        # Test decision agent
        test_decision_agent()
        
        print("\n🎉 All tests completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
