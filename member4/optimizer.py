# member4/optimizer.py
import numpy as np

def optimize_signals(flow_vector_8d, constraints):
    north_total = flow_vector_8d[0] + flow_vector_8d[1]
    east_total = flow_vector_8d[2] + flow_vector_8d[3]
    south_total = flow_vector_8d[4] + flow_vector_8d[5]
    west_total = flow_vector_8d[6] + flow_vector_8d[7]
    
    simplified_flows = [north_total, east_total, south_total, west_total]
    
    total_cycle_time = constraints['cycle_time']
    min_green = constraints['min_green']
    max_green = constraints['max_green']
    
    total_flow = sum(simplified_flows)
    
    if total_flow == 0:
        return [min_green, min_green, min_green, min_green]
    
    green_times = []
    for flow in simplified_flows:
        time = (flow / total_flow) * total_cycle_time
        time = max(min_green, min(time, max_green))
        green_times.append(round(time))
    
    return green_times

def find_orthogonal_phases():
    phases = [
        [1, 0, 1, 0],
        [0, 1, 0, 1]
    ]
    return phases

def calculate_congestion_metric(current_queues, optimal_flows):
    dot_product = 0
    for i in range(len(current_queues)):
        dot_product += current_queues[i] * optimal_flows[i]
    
    max_possible_congestion = 10000
    congestion_score = min(dot_product / max_possible_congestion, 1.0)
    return congestion_score

if __name__ == "__main__":
    print("=== Testing All Three Functions ===\n")
    
    test_flows_8d = [25, 5, 20, 5, 8, 2, 12, 3]
    constraints = {'min_green': 20, 'max_green': 60, 'cycle_time': 120}
    current_queues = [10, 15, 5, 8]
    
    green_times = optimize_signals(test_flows_8d, constraints)
    print(f"1. optimize_signals() Result:")
    print(f"   Input 8D: {test_flows_8d}")
    print(f"   Green times: {green_times}")
    print(f"   Total cycle: {sum(green_times)} seconds\n")
    
    phases = find_orthogonal_phases()
    print(f"2. find_orthogonal_phases() Result:")
    print(f"   Traffic phases: {phases}")
    print(f"   Phase 1: North & South = {phases[0]}")
    print(f"   Phase 2: East & West = {phases[1]}\n")
    
    optimal_flows_4d = [
        test_flows_8d[0] + test_flows_8d[1],
        test_flows_8d[2] + test_flows_8d[3],
        test_flows_8d[4] + test_flows_8d[5],
        test_flows_8d[6] + test_flows_8d[7]
    ]
    
    congestion = calculate_congestion_metric(current_queues, optimal_flows_4d)
    print(f"3. calculate_congestion_metric() Result:")
    print(f"   Current queues: {current_queues}")
    print(f"   Optimal flows: {optimal_flows_4d}")
    print(f"   Congestion score: {congestion:.3f}")