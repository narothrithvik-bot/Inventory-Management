"""CSV and text report export."""
import pandas as pd
from datetime import datetime


def result_to_csv(result):
    df = pd.DataFrame(result["selected"])
    df["Fraction"] = (df["Fraction"] * 100).round(1).astype(str) + "%"
    return df.to_csv(index=False).encode("utf-8")


def build_report(result, inventory_df):
    lines = ["INTELLIGENT INVENTORY MANAGEMENT - OPTIMIZATION REPORT",
             f"Generated: {datetime.now():%d %b %Y %H:%M}", "",
             f"Algorithm       : {result['algorithm']}",
             f"Capacity        : {result['capacity']:.1f} kg",
             f"Total weight    : {result['total_weight']:.2f} kg",
             f"Remaining       : {result['remaining']:.2f} kg",
             f"Total profit    : Rs {result['total_profit']:,.2f}",
             f"Utilization     : {result['utilization']:.1f}%",
             f"Execution time  : {result['time_ms']:.4f} ms",
             f"Products in stock: {len(inventory_df)}", "", "SELECTED PRODUCTS"]
    for s in result["selected"]:
        lines.append(f"  {s['ID']}  {s['Name']:<24} {s['Fraction']:>6.0%}  {s['Weight']:>7.2f} kg  Rs {s['Profit']:>10,.2f}")
    return "\n".join(lines).encode("utf-8")
