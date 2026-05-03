import math
import numpy as np
from scipy import special
from collections import Counter

#  Test 12 — Approximate Entropy Test
def approximate_entropy_test(bits: np.ndarray, m: int = 10) -> dict:
    """
    Args:
        bits: array de 0s y 1s
        m:    longitud del patrón (recomendado: floor(log2(n)) - 5)

    Returns:
        dict con p_value, chi_sq, phi_m, phi_m1, ApEn, passed
    """
    n = len(bits)
    s = ''.join(bits.astype(str))

    def phi(m_val):
        # Concatenamos la secuencia consigo misma para patrones circulares
        extended = s + s[:m_val]
        counts = Counter(extended[i:i+m_val] for i in range(n))
        total = sum(counts.values())
        return sum(
            (c / total) * math.log(c / total)
            for c in counts.values()
            if c > 0
        )

    phi_m  = phi(m)
    phi_m1 = phi(m + 1)
    ApEn   = phi_m - phi_m1

    chi_sq  = 2 * n * (math.log(2) - ApEn)
    p_value = special.gammaincc(2 ** (m - 1), chi_sq / 2)

    return {
        "test":    "Test 12 — Approximate Entropy",
        "m":       m,
        "phi_m":   round(phi_m,  6),
        "phi_m1":  round(phi_m1, 6),
        "ApEn":    round(ApEn,   6),
        "chi_sq":  round(chi_sq, 4),
        "p_value": round(p_value, 6),
        "passed":  p_value >= 0.01,
    }

#  Test 14 — Random Excursions Test
def random_excursions_test(bits: np.ndarray) -> dict:
    """
    Returns:
        dict con resultados por estado x ∈ {-4,-3,-2,-1,1,2,3,4}
    """
    n = len(bits)

    # Caminata aleatoria: 0->-1, 1->+1
    walk = np.cumsum(np.where(bits == 1, 1, -1))

    # Añadir 0 al inicio y fin para delimitar ciclos
    walk_ext = np.concatenate(([0], walk, [0]))

    # Encontrar posiciones donde la caminata regresa al origen
    zeros = np.where(walk_ext == 0)[0]
    J = len(zeros) - 1  # número de ciclos completos

    if J < 500:
        return {
            "test":    "Test 14 — Random Excursions",
            "error":   f"J={J} ciclos insuficientes (se necesitan ≥500). Usa n≥10_000_000.",
            "passed":  False,
        }

    # Probabilidades teóricas pi(x,k) para k=0..5
    def pi_xk(x, k):
        ax = abs(x)
        if k == 0:
            return 1 - 1 / (2 * ax)
        return (1 / (4 * ax * ax)) * (1 - 1 / (2 * ax)) ** (k - 1)

    states = [-4, -3, -2, -1, 1, 2, 3, 4]
    results = {}

    for x in states:
        # Contar visitas al estado x en cada ciclo
        visits_per_cycle = []
        for i in range(J):
            segment = walk_ext[zeros[i]:zeros[i+1]+1]
            visits_per_cycle.append(np.sum(segment == x))

        visits = np.array(visits_per_cycle)

        # Frecuencias observadas para k=0,1,2,3,4,5+
        freq = np.array([
            np.sum(visits == k) for k in range(5)
        ] + [np.sum(visits >= 5)])

        # Frecuencias esperadas
        expected = np.array([J * pi_xk(x, k) for k in range(5)] + [J * (1 - sum(pi_xk(x, k) for k in range(5)))])

        # Chi-cuadrado
        chi_sq  = np.sum((freq - expected) ** 2 / expected)
        p_value = special.gammaincc(5 / 2, chi_sq / 2)

        results[x] = {
            "chi_sq":  round(float(chi_sq), 4),
            "p_value": round(float(p_value), 6),
            "passed":  p_value >= 0.01,
        }

    all_passed = all(v["passed"] for v in results.values())

    return {
        "test":       "Test 14 — Random Excursions",
        "J_cycles":   J,
        "states":     results,
        "passed":     all_passed,
    }

#  Test 15 — Random Excursions Variant Test
def random_excursions_variant_test(bits: np.ndarray) -> dict:
    """
    Returns:
        dict con resultados por cada estado x
    """
    n = len(bits)

    walk = np.cumsum(np.where(bits == 1, 1, -1))
    walk_ext = np.concatenate(([0], walk, [0]))
    zeros = np.where(walk_ext == 0)[0]
    J = len(zeros) - 1

    if J < 500:
        return {
            "test":   "Test 15 — Random Excursions Variant",
            "error":  f"J={J} ciclos insuficientes (se necesitan ≥500). Usa n≥10_000_000.",
            "passed": False,
        }

    states = list(range(-9, 0)) + list(range(1, 10))
    results = {}

    for x in states:
        # Total de visitas al estado x en toda la secuencia
        xi_x = int(np.sum(walk == x))
        # p-value basado en distribución normal de erfc
        z = abs(xi_x - J) / math.sqrt(2 * J * (4 * abs(x) - 2))
        p_value = math.erfc(z / math.sqrt(2))

        results[x] = {
            "visits":  xi_x,
            "p_value": round(p_value, 6),
            "passed":  p_value >= 0.01,
        }

    all_passed = all(v["passed"] for v in results.values())

    return {
        "test":     "Test 15 — Random Excursions Variant",
        "J_cycles": J,
        "states":   results,
        "passed":   all_passed,
    }

# Reporte
def print_report(result: dict):
    name = result.get("test", "?")
    ok   = "[OK] PASSED" if result.get("passed") else "[X] FAILED"
    print(f"\n{'='*55}")
    print(f"  {name}")
    print(f"  Resultado global: {ok}")
    print(f"{'='*55}")

    if "error" in result:
        print(f"  ⚠ {result['error']}")
        return

    if "p_value" in result:
        # Test 12
        print(f"  m        = {result['m']}")
        print(f"  phi(m)     = {result['phi_m']}")
        print(f"  phi(m+1)   = {result['phi_m1']}")
        print(f"  ApEn     = {result['ApEn']}")
        print(f"  chi^2       = {result['chi_sq']}")
        print(f"  p-value  = {result['p_value']}  (umbral ≥ 0.01)")

    elif "states" in result:
        print(f"  Ciclos J = {result['J_cycles']}")
        print(f"\n  {'Estado':>8}  {'Visitas':>10}  {'p-value':>10}  {'OK':>5}")
        print(f"  {'-'*42}")
        for x, v in sorted(result["states"].items()):
            visits_str = str(v.get("visits", "")) if "visits" in v else ""
            status = "[OK]" if v["passed"] else "[X]"
            print(f"  {x:>8}  {visits_str:>10}  {v['p_value']:>10}  {status:>5}")