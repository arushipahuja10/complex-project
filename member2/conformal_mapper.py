# member2/conformal_mapper.py
import numpy as np
import matplotlib.pyplot as plt

def bilinear_transform(z, a, b, c, d):
    if (a*d - b*c) == 0:
        raise ValueError("Invalid parameters: ad - bc must not be 0")
    return (a*z + b) / (c*z + d)

def exponential_map(z):
    return np.exp(z)

def square_map(z):
    return z ** 2

def transform_intersection(points, method="bilinear", params=(1, 0, 0, 1)):
    z = np.array(points, dtype=complex)
    
    if method == "bilinear":
        a, b, c, d = params
        w = bilinear_transform(z, a, b, c, d)
    elif method == "exponential":
        w = exponential_map(z)
    elif method == "square":
        w = square_map(z)
    else:
        raise ValueError("Unsupported mapping method")
    
    return w

def visualize_mapping(points, mapped_points, title="Conformal Mapping"):
    plt.figure(figsize=(6, 6))
    plt.plot(np.real(points), np.imag(points), 'bo-', label='Original')
    plt.plot(np.real(mapped_points), np.imag(mapped_points), 'ro-', label='Mapped')
    plt.xlabel("Re")
    plt.ylabel("Im")
    plt.legend()
    plt.title(title)
    plt.grid(True)
    plt.axis('equal')
    plt.show()

if __name__ == "__main__":
    from shared_data import SAMPLE_INTERSECTION as data
    
    points = data["points"]
    print("Original Points:", points)
    
    mapped_bilinear = transform_intersection(points, "bilinear", (1, 1, 0.5, 1))
    mapped_exp = transform_intersection(points, "exponential")
    mapped_square = transform_intersection(points, "square")
    
    visualize_mapping(points, mapped_bilinear, "Bilinear Transformation")