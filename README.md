# StockSense AI – Intelligent Inventory Management (Knapsack Optimization)

## Install & run (macOS)
```bash
cd inventory_management
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py        # opens http://localhost:8501
```
In VS Code: open the folder, open the terminal (Ctrl+`) and run the same commands.

## Algorithms
- **Greedy (Fractional)**: rank by profit/weight, fill capacity, split the last item. O(n log n). Optimal for fractional problem.
- **DP (0/1)**: table dp[i][c] = max(skip, take); backtrack to recover items. O(n·W). Optimal for whole items. Weights use 0.1 kg precision.

## Faculty demo script
1. Dashboard: show KPIs and charts. 2. Products: add/edit/delete/search. 3. Set capacity 100 kg, run Greedy (note partial item) then DP (whole items).
4. Comparison page: show profit difference and explanation. 5. Change capacity to 200, re-run. 6. Download CSV/report. 7. Reset & reload sample.
Tip: verify by hand with 3 items (60/10, 100/20, 120/30, capacity 50 → Greedy 240, DP 220).
