import sys
import networkx as nx

sys.setrecursionlimit(10000)


def string_to_formula(string):
    """
    string_to_formula("(x1 or !x2) and (!x3 or x4)")
    [('x1', '!x2'), ('!x3', 'x4')]
    """
    clauses = []

    for clause in string.split(" and "):
        clause = clause.strip("() ")
        left, right = clause.split(" or ")
        clauses.append((left, right))

    return clauses


def evaluation_function(formula, variable_values: dict):
    """
    variable_values = {'x1': True, 'x2': False, 'x3': True, 'x4': False}
    formula = (x1 or !x2) and (!x3 or x4)
    output is : false
    """
    clauses = string_to_formula(formula)

    for (left, right) in clauses:
        if ("!") in left:
            left_var = not variable_values[left.strip("!")]
        else:
            left_var = variable_values[left.strip("!")]

        if ("!") in right:
            right_var = not variable_values[right.strip("!")]
        else:
            right_var = variable_values[right.strip("!")]

        if not (left_var or right_var):
            return False

    return True


def formula_to_graph(formula, variable_list: list):
    """
    formula = (x1 or !x2) and (!x3 or x4)
    G.edges() = [('!x1', '!x2'), ('x2', 'x1'), ('x3', 'x4'), ('!x4', '!x3')]
    """
    clauses = string_to_formula(formula)
    G = nx.DiGraph()
    for var in variable_list:
        G.add_node(var)
        G.add_node("!" + var)

    for (left, right) in clauses:
        if ("!") in left:
            not_left = left.strip("!")
        else:
            not_left = "!" + left

        if ("!") in right:
            not_right = right.strip("!")
        else:
            not_right = "!" + right

        G.add_edge(not_left, right)
        G.add_edge(not_right, left)

    return G


def parcours(v, P, dansP, num_map, num_accessible, partition, num, G):
    num_map[v] = num[0]
    num_accessible[v] = num[0]
    num[0] += 1

    P.append(v)
    dansP[v] = True

    for w in G.successors(v):
        if w not in num_map:
            parcours(w, P, dansP, num_map, num_accessible, partition, num, G)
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


def tarjan(G):
    num = [0]
    P = []
    dansP = {v: False for v in G}
    num_map = {}
    num_accessible = {}
    partition = []

    for v in G:
        if v not in num_map:
            parcours(v, P, dansP, num_map, num_accessible, partition, num, G)

    return partition


def verifier_2sat(G, complement):
    partition = tarjan(G)

    comp_id = {}
    for idx, comp in enumerate(partition):
        for v in comp:
            comp_id[v] = idx

    comp_val = {}

    for idx in range(len(partition)):
        if idx in comp_val:
            continue

        sample_vertex = partition[idx][0]
        dual_idx = comp_id[complement[sample_vertex]]

        if idx == dual_idx:
            return False, None

        comp_val[idx] = True
        comp_val[dual_idx] = False

    assignment = {v: comp_val[comp_id[v]] for v in G}
    return True, assignment


def valid_formula(formula, variable_list: list):
    """
    Checks if a logical formula is valid given a list of variables. according to the
    Two-Satisfiability Algorithm
    """
    G = formula_to_graph(formula, variable_list)

    complement = {var: "!" + var for var in variable_list}
    complement.update({"!" + var: var for var in variable_list})

    return verifier_2sat(G, complement)


if __name__ == "__main__":
    formula = "(x1 or x2) and (x2 or !x3) and (!x2 or !x4) and (x2 or x4) and (x4 or x1)"
    variable_list = ['x1', 'x2', 'x3', 'x4']

    print("Formula:", formula)
    print("Clauses:", string_to_formula(formula))

    is_valid, assignment = valid_formula(formula, variable_list)
    print("Is the formula valid?", is_valid)

    if is_valid:
        print("Variable assignment:", assignment)
        print("Formula evaluation with assignment:", evaluation_function(formula, assignment))
