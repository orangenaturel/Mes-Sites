import itertools
import random

from twosat import string_to_formula, evaluation_function, formula_to_graph, valid_formula


def test_string_to_formula():
    assert string_to_formula("(x1 or !x2) and (!x3 or x4)") == [('x1', '!x2'), ('!x3', 'x4')]


def test_evaluation():
    values = {'x1': True, 'x2': False, 'x3': True, 'x4': False}
    assert evaluation_function("(x1 or !x2) and (!x3 or x4)", values) == False


def test_graphe():
    G = formula_to_graph("(x1 or !x2) and (!x3 or x4)", ['x1', 'x2', 'x3', 'x4'])
    assert set(G.edges()) == {('!x1', '!x2'), ('x2', 'x1'), ('x3', 'x4'), ('!x4', '!x3')}


def test_question1():
    # on compte toutes les clauses possibles pour n = 3
    n = 3
    lits = ['x1', 'x2', 'x3', '!x1', '!x2', '!x3']
    clauses = set()
    for a, b in itertools.combinations_with_replacement(lits, 2):
        clauses.add(frozenset([a, b]))
    assert len(clauses) == n * (2 * n + 1)


def test_satisfiable():
    f = "(x1 or x2) and (x2 or !x3) and (!x2 or !x4) and (x2 or x4) and (x4 or x1)"
    ok, a = valid_formula(f, ['x1', 'x2', 'x3', 'x4'])
    assert ok
    assert evaluation_function(f, a)


def test_pas_satisfiable():
    f = "(x1 or x2) and (x1 or !x2) and (!x1 or x2) and (!x1 or !x2)"
    ok, a = valid_formula(f, ['x1', 'x2'])
    assert not ok


def test_comparaison_force_brute():
    # on compare avec toutes les affectations possibles sur des formules au hasard
    random.seed(0)
    variables = ['x1', 'x2', 'x3', 'x4']
    for _ in range(200):
        clauses = []
        for _ in range(random.randint(1, 8)):
            a = random.choice(['', '!']) + random.choice(variables)
            b = random.choice(['', '!']) + random.choice(variables)
            clauses.append("(" + a + " or " + b + ")")
        f = " and ".join(clauses)

        brute = False
        for bits in itertools.product([True, False], repeat=4):
            if evaluation_function(f, dict(zip(variables, bits))):
                brute = True

        ok, a = valid_formula(f, variables)
        assert ok == brute
        if ok:
            assert evaluation_function(f, a)


def test_exemple_enonce():
    f = "(x1 or !x2) and (x3 or x4) and (!x2 or !x3) and (x4 or !x5) and (x2 or !x5)"
    variables = ['x1', 'x2', 'x3', 'x4', 'x5']
    G = formula_to_graph(f, variables)
    assert G.number_of_nodes() == 10
    ok, a = valid_formula(f, variables)
    assert ok
    assert evaluation_function(f, a)


def test_tautologie():
    # (x1 or !x1) est toujours vraie : le graphe a deux boucles
    G = formula_to_graph("(x1 or !x1)", ['x1'])
    assert G.has_edge('x1', 'x1') and G.has_edge('!x1', '!x1')
    ok, a = valid_formula("(x1 or !x1)", ['x1'])
    assert ok


def test_pas_satisfiable_simple():
    ok, a = valid_formula("(x1 or x1) and (!x1 or !x1)", ['x1'])
    assert not ok


def test_affectation_du_sujet():
    # le sujet donne x1 = vrai, x2 = faux, x3 = vrai, x5 = faux, et x4 quelconque
    f = "(x1 or !x2) and (x3 or x4) and (!x2 or !x3) and (x4 or !x5) and (x2 or !x5)"
    for x4 in [True, False]:
        a = {'x1': True, 'x2': False, 'x3': True, 'x4': x4, 'x5': False}
        assert evaluation_function(f, a)
