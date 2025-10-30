# member3/vector_solver.py
import numpy as np

APPROACH_NAMES = ["North", "East", "South", "West"]
DIRECTION_NAMES = ["straight", "right_turn"]

def gaussian_elimination(A, b, verbose=False):
    A = A.astype(float).copy()
    b = b.astype(float).copy()
    n = A.shape[0]
    aug = np.hstack([A, b.reshape(-1, 1)])
    steps = []
    
    # Forward elimination
    for k in range(n):
        pivot_row = np.argmax(np.abs(aug[k:, k])) + k
        if abs(aug[pivot_row, k]) < 1e-12:
            steps.append(f"Column {k}: pivot nearly zero -> system may be singular")
            continue
            
        if pivot_row != k:
            aug[[k, pivot_row]] = aug[[pivot_row, k]]
            steps.append(f"Swap row {k} with row {pivot_row}")
            
        pivot = aug[k, k]
        aug[k, :] = aug[k, :] / pivot
        steps.append(f"Normalize row {k} by pivot {pivot:.6g}")
        
        for i in range(k + 1, n):
            factor = aug[i, k]
            if abs(factor) < 1e-15:
                continue
            aug[i, :] = aug[i, :] - factor * aug[k, :]
            steps.append(f"Eliminate row {i} using factor {factor:.6g}")
    
    # Back substitution
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        row = aug[i, :n]
        rhs = aug[i, n]
        
        if np.all(np.isclose(row, 0)):
            if abs(rhs) > 1e-9:
                raise np.linalg.LinAlgError("Inconsistent system")
            else:
                x[i] = 0.0
                steps.append(f"Row {i} all zeros -> free variable set to 0")
                continue
                
        x[i] = rhs - np.dot(row[:i], x[:i]) - np.dot(row[i + 1:], x[i + 1:])
        
        if abs(row[i] - 1.0) > 1e-8:
            x[i] = x[i] / (row[i] if abs(row[i]) > 1e-12 else 1.0)
        steps.append(f"Back-substitution: x[{i}] = {x[i]:.6g}")
    
    if verbose:
        for s in steps:
            print(s)
            
    return x, steps

def build_b_from_arrivals(arrival_rates, turning_ratios=None):
    if turning_ratios is None:
        turning_ratios = [(0.7, 0.3) for _ in range(4)]
        
    b = np.zeros(8)
    for i, arr in enumerate(arrival_rates):
        p_straight, p_right = turning_ratios[i]
        b[2 * i] = arr * p_straight
        b[2 * i + 1] = arr * p_right
    return b

def build_transition_matrix(turning_ratios=None, exit_fraction=0.2):
    if turning_ratios is None:
        turning_ratios = [(0.6, 0.2) for _ in range(4)]
        
    P = np.zeros((8, 8))
    for i in range(4):
        src_straight = 2 * i
        src_right = 2 * i + 1
        p_straight, p_right = turning_ratios[i]
        
        total_wanted = p_straight + p_right
        available = 1.0 - exit_fraction
        
        if total_wanted > available and total_wanted > 0:
            scale = available / total_wanted
            p_straight *= scale
            p_right *= scale
            
        dest_straight = 2 * ((i + 2) % 4)
        dest_right = 2 * ((i + 1) % 4) + 1
        
        P[dest_straight, src_straight] = p_straight
        P[dest_right, src_right] = p_right
        
    return P

def form_system_from_intersection(intersection_data):
    arrival_rates = intersection_data.get("arrival_rates", [20, 15, 18, 12])
    turning_ratios = intersection_data.get("turning_ratios", None)
    exit_fraction = intersection_data.get("exit_fraction", 0.2)
    
    b = build_b_from_arrivals(arrival_rates, turning_ratios)
    P = build_transition_matrix(turning_ratios, exit_fraction)
    A = np.eye(8) - P
    return A, b, P

def solve_with_numpy(A, b):
    try:
        cond = np.linalg.cond(A)
        if cond > 1e12:
            x, *_ = np.linalg.lstsq(A, b, rcond=None)
            method = f"numpy.linalg.lstsq (ill-conditioned, cond={cond:.3e})"
        else:
            x = np.linalg.solve(A, b)
            method = f"numpy.linalg.solve (cond={cond:.3e})"
    except np.linalg.LinAlgError:
        x, *_ = np.linalg.lstsq(A, b, rcond=None)
        method = "numpy.linalg.lstsq fallback"
    return x, method

def eigenvalue_analysis(P):
    eigvals = np.linalg.eigvals(P)
    spectral_radius = max(abs(eigvals))
    stable = spectral_radius < 1.0 - 1e-9
    return {
        "eigenvalues": eigvals,
        "spectral_radius": spectral_radius,
        "stable": stable,
        "interpretation": "Stable" if stable else "Potentially unstable"
    }

def validate_solution(A, x, b):
    residual = A.dot(x) - b
    res_norm = np.linalg.norm(residual)
    b_norm = np.linalg.norm(b)
    rel_error = res_norm / (b_norm + 1e-12)
    return {"residual_norm": float(res_norm), "relative_error": float(rel_error)}

def solve_traffic_system(intersection_data, verbose=False):
    A, b, P = form_system_from_intersection(intersection_data)
    
    x_numpy, numpy_method = solve_with_numpy(A, b)
    
    gauss_steps = []
    try:
        x_gauss, gauss_steps = gaussian_elimination(A, b, verbose=False)
    except Exception as e:
        x_gauss = x_numpy
        gauss_steps = [f"Gaussian elimination failed: {e}"]
    
    x = x_numpy
    eigen_report = eigenvalue_analysis(P)
    validation = validate_solution(A, x, b)
    
    if verbose:
        print("--- System (I - P) = A ---")
        print(A)
        print("--- b (exogenous arrivals) ---")
        print(b)
        print("--- Solution x (flows on 8 links) ---")
        for i in range(4):
            print(f"Approach {i} ({APPROACH_NAMES[i]}): straight = {x[2*i]:.3f}, right_turn = {x[2*i+1]:.3f}")
        print("--- Eigen report ---")
        print(eigen_report)
        print("--- Validation ---")
        print(validation)
    
    return {
        "x": x,
        "A": A,
        "b": b,
        "P": P,
        "numpy_method": numpy_method,
        "gauss_steps": gauss_steps,
        "eigen_report": eigen_report,
        "validation": validation,
    }

if __name__ == "__main__":
    try:
        from shared_data import SAMPLE_INTERSECTION as SAMPLE
    except:
        SAMPLE = {
            "points": [(-1-1j), (1-1j), (1+1j), (-1+1j)],
            "arrival_rates": [20, 15, 18, 12],
            "constraints": {"min_green": 20, "max_green": 60, "cycle_time": 120},
        }
    
    SAMPLE["turning_ratios"] = [(0.6, 0.25), (0.65, 0.25), (0.7, 0.2), (0.6, 0.3)]
    SAMPLE["exit_fraction"] = 0.2
    
    results = solve_traffic_system(SAMPLE, verbose=True)