from generador import *
from tests import *

generator = ChaCha20RNG()

N = 10_000_000
print("  ChaCha20 CSPRNG")
bits = generator.get_bits(N)
print(f"Primeros 64 bits:   {''.join(bits[:64].astype(str))}")
print(f"Proporción de unos: {bits.mean():.4f} (esperado ≈ 0.5000)")

# Test 12 — m óptimo según NIST: floor(log2(n)) - 5, pero máximo 10 para n<10M
m = max(2, min(10, int(math.log2(N)) - 5))
r12 = approximate_entropy_test(bits, m=m)
print_report(r12)

# Test 14
r14 = random_excursions_test(bits)
print_report(r14)

# Test 15
r15 = random_excursions_variant_test(bits)
print_report(r15)

# Resumen final
print(f"\n{'='*55}")
print("  RESUMEN FINAL")
print(f"{'='*55}")
for r in [r12, r14, r15]:
    name = r["test"].split("—")[1].strip()
    status = "[OK] PASSED" if r["passed"] else "[X] FAILED"
    print(f"  {name:<40} {status}")
print()