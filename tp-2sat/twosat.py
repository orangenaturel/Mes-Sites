"""TP noté : 2-SAT — version corrigée du notebook.

Une formule est une chaîne de la forme "(x1 or !x2) and (!x3 or x4)".
Un littéral négatif s'écrit "!x".
"""
import sys
import networkx as nx


def negation(lit):
    """Renvoie le littéral opposé : x -> !x, !x -> x."""
    return lit[1:] if lit.startswith("!") else "!" + lit


def string_to_formula(string):
    """
    >>> string_to_formula("(x1 or !x2) and (!x3 or x4)")
    [('x1', '!x2'), ('!x3', 'x4')]
    """
    clauses = []
    for clause in string.split(" and "):
        clause = clause.strip("() ")
        left, right = clause.split(" or ")
        clauses.append((left.strip(), right.strip()))
    return clauses


def variables_of(formula):
    """Liste triée des variables apparaissant dans la formule."""
    return sorted({lit.lstrip("!") for c in string_to_formula(formula) for lit in c})


def valeur_litteral(lit, variable_values):
    v = variable_values[lit.lstrip("!")]
    return not v if lit.startswith("!") else v


def evaluation_function(formula, variable_values: dict):
    """
    >>> evaluation_function("(x1 or !x2) and (!x3 or x4)",
    ...     {'x1': True, 'x2': False, 'x3': True, 'x4': False})
    False
    """
    for left, right in string_to_formula(formula):
        if not (valeur_litteral(left, variable_values) or valeur_litteral(right, variable_values)):
            return False
    return True


def formula_to_graph(formula, variable_list: list):
    """Graphe d'implication : la clause (a or b) donne !a -> b et !b -> a.

    >>> sorted(formula_to_graph("(x1 or !x2) and (!x3 or x4)", ['x1','x2','x3','x4']).edges())
    [('!x1', '!x2'), ('!x4', '!x3'), ('x2', 'x1'), ('x3', 'x4')]
    """
    G = nx.DiGraph()
    for var in variable_list:
        G.add_node(var)
        G.add_node("!" + var)
    for left, right in string_to_formula(formula):
        G.add_edge(negation(left), right)
        G.add_edge(negation(right), left)
    return G


def tarjan(G):
    """Composantes fortement connexes, dans l'ordre topologique inverse
    (la première composante renvoyée est un puits)."""
    num, P, dansP = [0], [], {v: False for v in G}
    num_map, num_accessible, partition = {}, {}, []

    def parcours(v):
        num_map[v] = num_accessible[v] = num[0]
        num[0] += 1
        P.append(v)
        dansP[v] = True
        for w in G.successors(v):
            if w not in num_map:
                parcours(w)
                num_accessible[v] = min(num_accessible[v], num_accessible[w])
            elif dansP[w]:
                num_accessible[v] = min(num_accessible[v], num_map[w])
        if num_accessible[v] == num_map[v]:
            C = []
            while True:
                w = P.pop()
                dansP[w] = False
                C.append(w)
                if w == v:
                    break
            partition.append(C)

    old = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old, 4 * G.number_of_nodes() + 100))
    try:
        for v in G:
            if v not in num_map:
                parcours(v)
    finally:
        sys.setrecursionlimit(old)
    return partition


def verifier_2sat(G, complement=None):
    """Renvoie (True, affectation) si satisfiable, (False, None) sinon.

    Tarjan sort les CFC puits en premier : pour chaque paire (C, C̄),
    la première rencontrée reçoit Vrai, ce qui ne crée jamais Vrai -> Faux.
    """
    if complement is None:
        complement = {v: negation(v) for v in G}
    partition = tarjan(G)
    comp_id = {v: i for i, comp in enumerate(partition) for v in comp}
    comp_val = {}
    for idx, comp in enumerate(partition):
        if idx in comp_val:
            continue
        dual_idx = comp_id[complement[comp[0]]]
        if idx == dual_idx:
            return False, None
        comp_val[idx] = True
        comp_val[dual_idx] = False
    return True, {v: comp_val[comp_id[v]] for v in G if not v.startswith("!")}


def valid_formula(formula, variable_list: list = None):
    """Satisfiabilité d'une formule 2-SAT (algorithme d'Aspvall–Plass–Tarjan)."""
    if variable_list is None:
        variable_list = variables_of(formula)
    return verifier_2sat(formula_to_graph(formula, variable_list))


if __name__ == "__main__":
    formula = "(x1 or x2) and (x2 or !x3) and (!x2 or !x4) and (x2 or x4) and (x4 or x1)"
    ok, assignment = valid_formula(formula, ['x1', 'x2', 'x3', 'x4'])
    print("Formule :", formula)
    print("Satisfiable ?", ok)
    if ok:
        print("Affectation :", assignment)
        print("Vérification :", evaluation_function(formula, assignment))
