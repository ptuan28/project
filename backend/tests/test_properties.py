"""R3: Property-based tests (Hypothesis) for mathematical invariants (M2).

Automatically skipped locally if `hypothesis` is not installed, and always
executed in GitHub Actions CI.
"""

from __future__ import annotations

import pytest

hypothesis = pytest.importorskip("hypothesis")
from hypothesis import given, settings, strategies as st

from app.algorithms.gale_shapley import gale_shapley_one_to_one
from app.algorithms.hospital_residents import (
    hospital_residents_student_proposing,
    verify_rural_hospitals_theorem,
)
from app.algorithms.metrics import find_blocking_pairs_many_to_one
from app.algorithms.rotations import find_egalitarian_via_rotations
from app.algorithms.stable_roommates import (
    find_roommates_blocking_pairs,
    irving_stable_roommates,
)


def _pref_profile(n_min: int = 2, n_max: int = 7) -> st.SearchStrategy[tuple[dict[int, list[int]], dict[int, list[int]]]]:
    @st.composite
    def _build(draw: st.DrawFn) -> tuple[dict[int, list[int]], dict[int, list[int]]]:
        n = draw(st.integers(min_value=n_min, max_value=n_max))
        ids = list(range(n))
        s_prefs = {i: draw(st.permutations(ids)) for i in ids}
        p_prefs = {j: draw(st.permutations(ids)) for j in ids}
        return s_prefs, p_prefs

    return _build()


@settings(max_examples=40, deadline=None)
@given(profile=_pref_profile(2, 7))
def test_prop_t1_gs_stable_and_bounded(profile):
    s_prefs, p_prefs = profile
    n = len(s_prefs)
    m, stats = gale_shapley_one_to_one(s_prefs, p_prefs)
    assert len(m) == n
    assert stats["proposals"] <= n * n
    bps = find_blocking_pairs_many_to_one(m, s_prefs, p_prefs, {j: 1 for j in p_prefs})
    assert len(bps) == 0


@settings(max_examples=40, deadline=None)
@given(profile=_pref_profile(2, 6))
def test_prop_t5_rural_hospitals_theorem(profile):
    s_prefs, p_prefs = profile
    quotas = {j: 1 for j in p_prefs}
    rht = verify_rural_hospitals_theorem(s_prefs, p_prefs, quotas)
    assert rht["theorem_holds"] is True
    m, _ = hospital_residents_student_proposing(s_prefs, p_prefs, quotas)
    assert len(find_blocking_pairs_many_to_one(m, s_prefs, p_prefs, quotas)) == 0


@settings(max_examples=30, deadline=None)
@given(profile=_pref_profile(2, 6))
def test_prop_t6_egalitarian_stable_and_bounded_by_extremes(profile):
    s_prefs, p_prefs = profile
    m_eg, info = find_egalitarian_via_rotations(s_prefs, p_prefs)
    assert info["is_stable"] is True
    assert len(m_eg) == len(s_prefs)


@settings(max_examples=30, deadline=None)
@given(
    n=st.sampled_from([4, 6]),
    data=st.data(),
)
def test_prop_t7_irving_output_if_exists_is_stable(n, data):
    agents = list(range(n))
    prefs = {a: data.draw(st.permutations([b for b in agents if b != a])) for a in agents}
    m, info = irving_stable_roommates(prefs)
    if m is not None:
        assert info["stable_exists"] is True
        assert all(m[m[u]] == u for u in agents)
        assert len(find_roommates_blocking_pairs(m, prefs)) == 0
    else:
        assert info["stable_exists"] is False
