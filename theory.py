from math import pi, sqrt, asin, sin, ceil

def idealSuccessProbability(N, k):
    """Theoretical success probability after k Grover iterations."""
    theta = asin(1 / sqrt(N))
    return sin((2 * k + 1) * theta) ** 2

def approximateOptimalIterations(N):
    """Asymptotic approximation of the optimal iteration count."""
    return (pi / 4) * sqrt(N)

def continuousOptimalIterations(N):
    """Location of the first theoretical success probability maximum."""
    theta = asin(1 / sqrt(N))
    return pi / (4 * theta) - 0.5

def optimalIterations(N):
    """Optimal integer iteration count around the first maximum."""
    return ceil(continuousOptimalIterations(N) - 0.5)

if __name__ == "__main__":
    for N in [4, 8, 16, 32]:
        k = optimalIterations(N)
        print(f"N = {N}")
        print(f"Approximate optimum: {approximateOptimalIterations(N):.2f}")
        print(f"Continuous optimum: {continuousOptimalIterations(N):.2f}")
        print(f"Integer optimum: {k}")
        print(f"Peak probability: {idealSuccessProbability(N, k):.2%}")