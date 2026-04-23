import math
import time
from utils import *

# Algoritmo de factorización de Fermat con métricas
def fermat_factor(n: int, max_iter: int = 5_000_000) -> dict:
    if n < 2:
        return {"p": None, "q": None, "iters": 0, "time_ms": 0.0, "status": "invalid"}

    t_start = time.perf_counter()

    # Caso trivial: número par
    if n % 2 == 0:
        elapsed = (time.perf_counter() - t_start) * 1000
        return {"p": 2, "q": n // 2, "iters": 1, "time_ms": elapsed, "status": "found"}

    a = math.isqrt(n)
    if a * a < n:
        a += 1

    iters = 0
    while iters < max_iter:
        b_sq = a * a - n
        b = math.isqrt(b_sq)          # raíz entera de b_sq

        if b * b == b_sq:              # verificación entera exacta
            p = a - b
            q = a + b
            elapsed = (time.perf_counter() - t_start) * 1000
            if p == 1 or p == n:
                return {"p": None, "q": None, "iters": iters, "time_ms": elapsed, "status": "prime"}
            return {"p": p, "q": q, "iters": iters, "time_ms": elapsed, "status": "found"}

        a += 1
        iters += 1

    elapsed = (time.perf_counter() - t_start) * 1000
    return {"p": None, "q": None, "iters": iters, "time_ms": elapsed, "status": "limit"}


# Números de prueba para el benchmark
BENCHMARK_SUITE = [
    15,
    77,
    221,
    1_001,
    9_991,
    100_003,
    999_983,
    1_234_567,
    10_000_019,
    59_592_799_591,
    1_000_000_007,
    2_147_483_647,        # primo de Mersenne (2^31 - 1)
    999_999_999_989,
    100_000_000_003,
]


def run_benchmark(suite: list[int] = BENCHMARK_SUITE, max_iter: int = 100_000_000):
    print_title(" BENCHMARK — Algoritmo de Factorización de Fermat", width=80)

    results = []
    for n in suite:
        print(f"\n  n = {n:,}")
        res = fermat_factor(n, max_iter=max_iter)
        print_result(n, res)
        results.append((n, res))

    print_summary(results)
    return results



if __name__ == "__main__":
    run_benchmark()