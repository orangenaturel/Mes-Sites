"""Tests du TP 2-SAT : python3 -m pytest -q"""
import itertools
import random
import time

import pytest

from twosat import (string_to_formula, evaluation_function, formula_to_graph,
                    tarjan, verifier_2sat, valid_formula, variables_of)


def force_brute(formula):
    vs = variables_of(formula)
    return any(evaluation_function(formula, dict(zip(vs, bits)))
               for bits in itertools.product([False, True], repeat=len(vs)))


def formule_aleatoire(n, m, rng):
    lit = lambda: ("!" if rng.random() < .5 else "") + f"x{rng.randint(1, n)}"
    return " and ".join(f"({lit()} or {lit()})" for _ in range(m))


# --- Question 1 : nombre de clauses distinctes ------------------------------
@pytest.mark.parametrize("n", range(1, 8))
def test_q1_nombre_clauses(n):
    lits = [f"x{i}" for i in range(n)] + [f"!x{i}" for i in range(n)]
    clauses = {frozenset(c) for c in itertools.combinations_with_replacement(lits, 2)}
    assert len(clauses) == n * (2 * n + 1)


# --- Question 2 : exemple non satisfiable -----------------------------------
def test_q2_exemple_du_notebook_est_satisfiable():
    """L'exemple rendu dans le notebook est en réalité SATISFIABLE (x1 = x2)."""
    f = "(x1 or !x2) and (!x1 or x2) and (x1 or !x2) and (!x1 or x2)"
    assert force_brute(f)
    assert valid_formula(f)[0]


@pytest.mark.parametrize("f", [
    "(x1 or x1) and (!x1 or !x1)",
    "(x1 or x2) and (x1 or !x2) and (!x1 or x2) and (!x1 or !x2)",
])
def test_q2_contre_exemples_corrects(f):
    assert not force_brute(f)
    assert valid_formula(f) == (False, None)


# --- Fonctions de base ------------------------------------------------------
def test_string_to_formula():
    assert string_to_formula("(x1 or !x2) and (!x3 or x4)") == [("x1", "!x2"), ("!x3", "x4")]
    assert string_to_formula("(x1 or x2)") == [("x1", "x2")]


def test_evaluation_docstring():
    v = {"x1": True, "x2": False, "x3": True, "x4": False}
    assert evaluation_function("(x1 or !x2) and (!x3 or x4)", v) is False
    v["x4"] = True
    assert evaluation_function("(x1 or !x2) and (!x3 or x4)", v) is True


def test_graphe_implication():
    G = formula_to_graph("(x1 or !x2) and (!x3 or x4)", ["x1", "x2", "x3", "x4"])
    assert G.number_of_nodes() == 8
    assert set(G.edges()) == {("!x1", "!x2"), ("x2", "x1"), ("x3", "x4"), ("!x4", "!x3")}


def test_graphe_symetrie():
    """Propriété : a -> b implique !b -> !a."""
    rng = random.Random(0)
    f = formule_aleatoire(6, 15, rng)
    G = formula_to_graph(f, variables_of(f))
    neg = lambda l: l[1:] if l[0] == "!" else "!" + l
    assert all(G.has_edge(neg(b), neg(a)) for a, b in G.edges())


def test_tarjan_coherent_avec_networkx():
    import networkx as nx
    rng = random.Random(1)
    for _ in range(50):
        f = formule_aleatoire(8, 20, rng)
        G = formula_to_graph(f, variables_of(f))
        assert {frozenset(c) for c in tarjan(G)} == \
               {frozenset(c) for c in nx.strongly_connected_components(G)}


# --- Exemple principal du notebook ------------------------------------------
def test_exemple_notebook():
    f = "(x1 or x2) and (x2 or !x3) and (!x2 or !x4) and (x2 or x4) and (x4 or x1)"
    ok, a = valid_formula(f, ["x1", "x2", "x3", "x4"])
    assert ok and evaluation_function(f, a)


def test_variable_absente_de_la_formule():
    ok, a = valid_formula("(x1 or x2)", ["x1", "x2", "x3"])
    assert ok and "x3" in a


# --- Comparaison avec la force brute ----------------------------------------
@pytest.mark.parametrize("seed", range(20))
def test_aleatoire_vs_force_brute(seed):
    rng = random.Random(seed)
    for _ in range(25):
        n = rng.randint(1, 8)
        f = formule_aleatoire(n, rng.randint(1, 4 * n), rng)
        ok, a = valid_formula(f)
        assert ok == force_brute(f), f
        if ok:
            assert evaluation_function(f, a), f


# --- Passage à l'échelle ----------------------------------------------------
def test_grande_chaine_recursion():
    """Chaîne x1 -> x2 -> ... -> xn : profondeur de récursion n."""
    n = 3000
    f = " and ".join(f"(!x{i} or x{i+1})" for i in range(1, n))
    ok, a = valid_formula(f)
    assert ok and evaluation_function(f, a)


def test_temps_lineaire():
    rng = random.Random(42)
    f = formule_aleatoire(5000, 10000, rng)
    t = time.perf_counter()
    valid_formula(f)
    assert time.perf_counter() - t < 5
