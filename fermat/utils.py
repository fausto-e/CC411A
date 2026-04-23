def print_title(title: str, width: int = 74):
    print("\n" + "=" * width)
    print(f"{title:^{width}}")
    print("=" * width)

def print_separator(width: int = 74, char: str = "-"):
    print(char * width)

# Imprimir resultados de forma legible y resumida
def print_result(n: int, res: dict):
    status = res["status"]
    iters  = res["iters"]
    ms     = res["time_ms"]

    if status == "found":
        p, q = res["p"], res["q"]
        print(f"  {n:>20,}  =  {p:,} x {q:,}")
        print(f"  {'':>20}     iters={iters:,}  tiempo={ms:.4f} ms")
    elif status == "prime":
        print(f"  {n:>20,}  ->  posible primo  (iters={iters:,}, {ms:.4f} ms)")
    elif status == "limit":
        print(f"  {n:>20,}  ->  límite alcanzado ({iters:,} iters, {ms:.4f} ms)")
    elif status == "even":
        p, q = res["p"], res["q"]
        print(f"  {n:>20,}  =  {p} x {q:,}  (par, trivial)")
    else:
        print(f"  {n:>20,}  ->  inválido")


def speed_label(ms: float, iters: int) -> str:
    if iters <= 1:   return "trivial"
    if ms < 5:       return "rápido "
    if ms < 100:     return "medio  "
    return                   "lento  "


def print_summary(results: list[tuple[int, dict]]):
    print_title(" RESUMEN DEL BENCHMARK", width=80)
    print(f"  {'n':>18}  {'p':>12}  {'q':>12}  {'iters':>8}  {'ms':>8}  vel")
    print_separator(char="-", width=80)
    for n, r in results:
        p_str = f"{r['p']:,}" if r['p'] else "—"
        q_str = f"{r['q']:,}" if r['q'] else "—"
        label = speed_label(r["time_ms"], r["iters"])
        print(f"  {n:>18,}  {p_str:>12}  {q_str:>12}  {r['iters']:>8,}  {r['time_ms']:>8.3f}  {label}")
    print_separator(char="-", width=80)

    total_ms = sum(r["time_ms"] for _, r in results)
    found    = sum(1 for _, r in results if r["status"] == "found")
    primes   = sum(1 for _, r in results if r["status"] == "prime")
    print(f"\n  Total: {len(results)} números  |  {found} factorizados  |  {primes} primos")
    print(f"  Tiempo total: {total_ms:.3f} ms  |  Promedio: {total_ms/len(results):.3f} ms")
