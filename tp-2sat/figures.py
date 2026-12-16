"""Génère les figures du rapport."""
import random, time
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
from twosat import formula_to_graph, valid_formula, tarjan
from test_twosat import formule_aleatoire

f = "(x1 or x2) and (x2 or !x3) and (!x2 or !x4) and (x2 or x4) and (x4 or x1)"
G = formula_to_graph(f, ["x1", "x2", "x3", "x4"])
pos = {f"x{i}": (i, 1) for i in range(1, 5)} | {f"!x{i}": (i, 0) for i in range(1, 5)}
plt.figure(figsize=(6, 3))
nx.draw_networkx(G, pos, node_color="#dde6f5", node_size=900, edgecolors="#334",
                 arrowsize=14, connectionstyle="arc3,rad=0.12", font_size=10)
plt.axis("off"); plt.tight_layout(); plt.savefig("figures/graphe.pdf")

rng = random.Random(0)
ns, ts = [], []
for n in [500, 1000, 2000, 5000, 10000, 20000, 40000]:
    fo = formule_aleatoire(n, 2 * n, rng)
    t = time.perf_counter(); valid_formula(fo); ts.append(time.perf_counter() - t); ns.append(n)
    print(n, round(ts[-1], 4))
plt.figure(figsize=(5, 3))
plt.plot(ns, ts, "o-", color="#2b5797")
plt.xlabel("nombre de variables $n$ ($m = 2n$ clauses)"); plt.ylabel("temps (s)")
plt.grid(alpha=.3); plt.tight_layout(); plt.savefig("figures/temps.pdf")
print("SCC exemple:", tarjan(G))
