import json
from pathlib import Path

p = Path(__file__).parent / "results.json"
data = json.loads(p.read_text())

print("=== Slice: sd=502.0, p=1.521 across A ===")
for r in data:
    if abs(r['sigma_d'] - 502.0) < 1e-3 and abs(r['p'] - 1.521) < 1e-4:
        print(f"A={r['A']:6.2f} | max_ur={r['max_ur']:5.2f} | score={r['score']:8.6f} | Q_id={r['q_ideal']:7.1f} | Q_rob={r['q_robust']:7.1f} | Q_ret={r['q_ret']:6.4f} | drift={r['drift']:6.4f}")

print("\n=== All entries sorted by score (top 25) ===")
sorted_data = sorted(data, key=lambda x: x['score'], reverse=True)
for r in sorted_data[:25]:
    print(f"A={r['A']:6.2f} | p={r['p']:5.3f} | sd={r['sigma_d']:5.1f} | max_ur={r['max_ur']:5.2f} | score={r['score']:8.6f} | Q_id={r['q_ideal']:7.1f} | Q_rob={r['q_robust']:7.1f} | Q_ret={r['q_ret']:6.4f} | drift={r['drift']:6.4f}")

print("\n=== Why did score drop for higher A? ===")
for r in sorted_data[-10:]:
    print(f"A={r['A']:6.2f} | p={r['p']:5.3f} | sd={r['sigma_d']:5.1f} | max_ur={r['max_ur']:5.2f} | score={r['score']:8.6f} | Q_id={r['q_ideal']:7.1f} | Q_rob={r['q_robust']:7.1f} | Q_ret={r['q_ret']:6.4f} | drift={r['drift']:6.4f}")
