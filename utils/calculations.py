"""Helper calculations for the dashboard and tables."""


def enrich(df, result=None):
    """Add Profit/kg and a Status column (based on the active optimization result)."""
    out = df.copy()
    out["Profit/kg"] = (out["Profit"] / out["Weight"]).round(2)
    frac = {s["ID"]: s["Fraction"] for s in (result["selected"] if result else [])}

    def status(pid):
        f = frac.get(pid, 0)
        return "Selected" if f >= 0.999 else (f"Partial {f:.0%}" if f > 0 else "Not selected")
    out["Status"] = out["ID"].map(status)
    return out


def next_id(df):
    nums = [int(i[1:]) for i in df["ID"] if str(i)[1:].isdigit()]
    return f"P{(max(nums) + 1 if nums else 1):03d}"


def validate(name, weight, profit, df, ignore_id=None):
    """Return an error string, or None if the input is valid."""
    if not name.strip():
        return "Product name cannot be empty."
    if weight <= 0:
        return "Weight must be greater than 0 kg."
    if profit < 0:
        return "Profit cannot be negative."
    dup = df[(df["Name"].str.lower() == name.strip().lower()) & (df["ID"] != ignore_id)]
    return "A product with this name already exists." if len(dup) else None
