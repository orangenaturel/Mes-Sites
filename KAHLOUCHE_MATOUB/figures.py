import matplotlib.pyplot as plt
import networkx as nx
from twosat import formula_to_graph

f = "(x1 or x2) and (x2 or !x3) and (!x2 or !x4) and (x2 or x4) and (x4 or x1)"
G = formula_to_graph(f, ["x1", "x2", "x3", "x4"])
pos = {}
for i in range(1, 5):
    pos["x" + str(i)] = (i, 1)
    pos["!x" + str(i)] = (i, 0)
plt.figure(figsize=(6, 3))
nx.draw_networkx(G, pos, node_color="lightblue", node_size=800, connectionstyle="arc3,rad=0.1")
plt.axis("off")
plt.savefig("figures/graphe.pdf")

# graphe de la formule non satisfiable de l'exercice 2
g = "(x1 or x2) and (x1 or !x2) and (!x1 or x2) and (!x1 or !x2)"
G2 = formula_to_graph(g, ["x1", "x2"])
pos2 = {"x1": (0, 1), "x2": (1, 1), "!x1": (1, 0), "!x2": (0, 0)}
plt.figure(figsize=(3.5, 3))
nx.draw_networkx(G2, pos2, node_color="lightblue", node_size=800, connectionstyle="arc3,rad=0.15")
plt.axis("off")
plt.savefig("figures/graphe_unsat.pdf")
