"""Greedy Fractional Knapsack: sort by profit/weight ratio, take items, split the last one."""
import time


def fractional_knapsack(products, capacity):
    """products: list of dicts (ID, Name, Weight, Profit). Returns a result dict."""
    start = time.perf_counter()
    ranked = sorted(products, key=lambda p: p["Profit"] / p["Weight"], reverse=True)
    remaining, selected = float(capacity), []
    for p in ranked:
        if remaining <= 1e-9:
            break
        take = min(p["Weight"], remaining)          # whole item, or the fraction that fits
        fraction = take / p["Weight"]
        selected.append({"ID": p["ID"], "Name": p["Name"], "Fraction": fraction,
                         "Weight": take, "Profit": p["Profit"] * fraction})
        remaining -= take
    return _summary("Greedy (Fractional)", selected, capacity, start)


def _summary(name, selected, capacity, start):
    tw = sum(s["Weight"] for s in selected)
    return {"algorithm": name, "selected": selected, "total_weight": tw,
            "total_profit": sum(s["Profit"] for s in selected),
            "remaining": capacity - tw, "capacity": capacity,
            "utilization": (tw / capacity * 100) if capacity else 0,
            "time_ms": (time.perf_counter() - start) * 1000}
