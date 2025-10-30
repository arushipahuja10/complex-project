# member5/performance.py
import numpy as np
from scipy import integrate

def complex_delay_integral(phi_func, points, flow_rates):
    """
    Compute total delay using complex contour integration around intersection
    """
    def integrand(z):
        # Simple delay model: delay ∝ 1/flow_rate
        flow_magnitude = abs(phi_func(z))
        if flow_magnitude < 1e-12:
            return 0
        return 1.0 / flow_magnitude
    
    total_delay = 0
    n_points = len(points)
    
    # Integrate along each edge of the intersection
    for i in range(n_points):
        start = points[i]
        end = points[(i + 1) % n_points]
        
        # Create a straight-line path between points
        def path(t):
            return start + t * (end - start)
        
        def path_derivative(t):
            return end - start
        
        def real_integrand(t):
            z = path(t)
            return integrand(z) * path_derivative(t)
        
        try:
            segment_delay, error = integrate.quad(real_integrand, 0, 1)
            total_delay += abs(segment_delay)
        except:
            # Fallback: trapezoidal rule
            t_vals = np.linspace(0, 1, 10)
            z_vals = [path(t) for t in t_vals]
            integrand_vals = [integrand(z) * path_derivative(t) for z, t in zip(z_vals, t_vals)]
            segment_delay = np.trapz(integrand_vals, t_vals)
            total_delay += abs(segment_delay)
    
    return total_delay

def calculate_performance_metrics(phi_func, solution_flows, green_times, intersection_data):
    """
    Calculate comprehensive performance metrics
    """
    points = intersection_data['points']
    
    # 1. Total delay via complex integration
    total_delay = complex_delay_integral(phi_func, points, solution_flows)
    
    # 2. Flow efficiency (higher is better)
    total_flow = sum(solution_flows)
    max_possible_flow = sum(intersection_data['arrival_rates']) * 2  # Theoretical max
    flow_efficiency = total_flow / max_possible_flow if max_possible_flow > 0 else 0
    
    # 3. Green time utilization
    total_green = sum(green_times)
    cycle_time = intersection_data['constraints']['cycle_time']
    utilization = total_green / cycle_time
    
    # 4. Balance metric (how evenly distributed are the flows)
    flow_balance = 1 - (np.std(solution_flows) / np.mean(solution_flows) if np.mean(solution_flows) > 0 else 1)
    
    return {
        'total_delay': total_delay,
        'flow_efficiency': flow_efficiency,
        'green_utilization': utilization,
        'flow_balance': max(0, flow_balance),
        'total_flow': total_flow
    }

def evaluate_solution(traffic_solution, verbose=False):
    """
    Main evaluation function that combines all performance metrics
    """
    metrics = calculate_performance_metrics(
        traffic_solution['potential_function'],
        traffic_solution['flows'],
        traffic_solution['green_times'],
        traffic_solution['intersection_data']
    )
    
    # Calculate overall performance score (0-100)
    delay_score = max(0, 100 - metrics['total_delay'] * 10)  # Lower delay = higher score
    efficiency_score = metrics['flow_efficiency'] * 100
    balance_score = metrics['flow_balance'] * 100
    
    overall_score = (delay_score + efficiency_score + balance_score) / 3
    
    if verbose:
        print("=== PERFORMANCE EVALUATION ===")
        print(f"Total Delay: {metrics['total_delay']:.3f} units")
        print(f"Flow Efficiency: {metrics['flow_efficiency']:.3f} ({efficiency_score:.1f}%)")
        print(f"Flow Balance: {metrics['flow_balance']:.3f} ({balance_score:.1f}%)")
        print(f"Green Time Utilization: {metrics['green_utilization']:.3f}")
        print(f"Total Flow: {metrics['total_flow']:.1f} vehicles/cycle")
        print(f"OVERALL SCORE: {overall_score:.1f}/100")
        print("=" * 40)
    
    metrics['overall_score'] = overall_score
    return metrics

if __name__ == "__main__":
    # Test with sample data
    from shared_data import SAMPLE_INTERSECTION
    from member1.analytic_flow import create_traffic_potential
    
    # Create sample solution
    phi_func = create_traffic_potential(SAMPLE_INTERSECTION)
    sample_flows = [25, 5, 20, 5, 18, 4, 15, 3]
    sample_greens = [30, 25, 35, 30]
    
    sample_solution = {
        'potential_function': phi_func,
        'flows': sample_flows,
        'green_times': sample_greens,
        'intersection_data': SAMPLE_INTERSECTION
    }
    
    print("Testing Performance Evaluation:")
    results = evaluate_solution(sample_solution, verbose=True)