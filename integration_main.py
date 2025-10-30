# integration_main.py
"""
MAIN INTEGRATION SCRIPT - Combines all modules
"""

import numpy as np
from shared_data import SAMPLE_INTERSECTION

# Import all team modules
from member1.analytic_flow import create_traffic_potential, validate_laplace
from member2.conformal_mapper import transform_intersection
from member3.vector_solver import solve_traffic_system
from member4.optimizer import optimize_signals
from member5.performance import evaluate_solution

def run_complete_optimization(intersection_data=None, verbose=True):
    """
    Complete pipeline integrating all mathematical modules
    """
    if intersection_data is None:
        intersection_data = SAMPLE_INTERSECTION
    
    if verbose:
        print("🚦 COMPLEX TRAFFIC OPTIMIZATION SYSTEM")
        print("=" * 50)
    
    results = {}
    
    # Step 1: Analytic Flow (Member 1)
    if verbose:
        print("\n1. 🎯 ANALYTIC FLOW MODELING")
        print("   Creating complex potential function...")
    
    potential_function = create_traffic_potential(intersection_data)
    laplace_error = validate_laplace(potential_function)
    
    results['potential'] = potential_function
    results['laplace_error'] = laplace_error
    
    if verbose:
        print(f"   ✓ Laplace equation error: {laplace_error:.6f}")
        print(f"   ✓ Sample potential Φ(1+i) = {potential_function(1+1j):.3f}")
    
    # Step 2: Conformal Mapping (Member 2)
    if verbose:
        print("\n2. 🗺️  CONFORMAL MAPPING")
        print("   Transforming intersection geometry...")
    
    points = intersection_data['points']
    mapped_points = transform_intersection(points, "bilinear", (1, 0.5, 0.2, 1))
    
    results['original_points'] = points
    results['mapped_points'] = mapped_points
    
    if verbose:
        print(f"   ✓ Original points: {[f'{p:.2f}' for p in points]}")
        print(f"   ✓ Mapped points: {[f'{p:.2f}' for p in mapped_points]}")
    
    # Step 3: Vector Space Solution (Member 3)
    if verbose:
        print("\n3. 📊 VECTOR SPACE ANALYSIS")
        print("   Solving traffic flow system...")
    
    # Add turning ratios for more realistic model
    intersection_data['turning_ratios'] = [(0.6, 0.25), (0.65, 0.25), (0.7, 0.2), (0.6, 0.3)]
    intersection_data['exit_fraction'] = 0.2
    
    vector_solution = solve_traffic_system(intersection_data, verbose=False)
    
    results['vector_solution'] = vector_solution
    flows = vector_solution['x']
    
    if verbose:
        print("   ✓ Flow solution obtained:")
        for i in range(4):
            approach_names = ["North", "East", "South", "West"]
            straight = flows[2*i]
            right = flows[2*i+1]
            print(f"     {approach_names[i]}: straight={straight:.1f}, right={right:.1f}")
        print(f"   ✓ System stability: {vector_solution['eigen_report']['interpretation']}")
    
    # Step 4: Signal Optimization (Member 4)
    if verbose:
        print("\n4. 🚥 SIGNAL OPTIMIZATION")
        print("   Calculating optimal green times...")
    
    green_times = optimize_signals(flows, intersection_data['constraints'])
    
    results['green_times'] = green_times
    results['flows'] = flows
    
    if verbose:
        print(f"   ✓ Optimal green times: {green_times} seconds")
        print(f"   ✓ Total cycle time: {sum(green_times)} seconds")
    
    # Step 5: Performance Evaluation (Member 5)
    if verbose:
        print("\n5. 📈 PERFORMANCE ANALYSIS")
        print("   Evaluating solution quality...")
    
    performance_data = {
        'potential_function': potential_function,
        'flows': flows,
        'green_times': green_times,
        'intersection_data': intersection_data
    }
    
    performance_metrics = evaluate_solution(performance_data, verbose=verbose)
    
    results['performance'] = performance_metrics
    
    # Final Summary
    if verbose:
        print("\n" + "=" * 50)
        print("🎊 OPTIMIZATION COMPLETE!")
        print("=" * 50)
        print(f"FINAL SCORE: {performance_metrics['overall_score']:.1f}/100")
        print(f"Total Delay: {performance_metrics['total_delay']:.2f}")
        print(f"Flow Efficiency: {performance_metrics['flow_efficiency']:.3f}")
        print("\nGreen Time Allocation:")
        directions = ["North", "East", "South", "West"]
        for i, (direction, time) in enumerate(zip(directions, green_times)):
            print(f"  {direction}: {time} seconds")
    
    return results

def compare_with_baseline(optimized_results):
    """
    Compare optimized solution with fixed-time baseline
    """
    baseline_greens = [30, 30, 30, 30]  # Equal fixed timing
    
    baseline_data = {
        'potential_function': optimized_results['potential'],
        'flows': optimized_results['flows'],
        'green_times': baseline_greens,
        'intersection_data': SAMPLE_INTERSECTION
    }
    
    baseline_metrics = evaluate_solution(baseline_data, verbose=False)
    
    improvement = (optimized_results['performance']['overall_score'] - 
                   baseline_metrics['overall_score'])
    
    print(f"\n📊 COMPARISON WITH BASELINE (Fixed 30s each):")
    print(f"Baseline Score: {baseline_metrics['overall_score']:.1f}/100")
    print(f"Optimized Score: {optimized_results['performance']['overall_score']:.1f}/100")
    print(f"Improvement: +{improvement:.1f} points ({improvement/baseline_metrics['overall_score']*100:.1f}%)")

if __name__ == "__main__":
    # Run complete optimization
    print("Starting Complex Traffic Optimization System...\n")
    
    try:
        results = run_complete_optimization(verbose=True)
        compare_with_baseline(results)
        
    except Exception as e:
        print(f"\n❌ Error during execution: {e}")
        print("Please check that all modules are properly installed and configured.")