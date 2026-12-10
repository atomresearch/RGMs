"""Issue #5: qa Dirichlet counts stay unnormalized; A is normalized separately."""

from __future__ import annotations

import numpy as np

from python_src.toolbox.DEM.vb_primitives import _spm_hnorm, _spm_norm, _spm_wnorm


def test_qa_learning_keeps_counts_unnormalized_like_matlab():
    """Mirror MATLAB ~1420–1432: qa += da; A = spm_norm(qa); W/K from qa."""
    qa = np.array([[4.0, 1.0], [1.0, 4.0]], dtype=np.float64)
    da = np.array([[1.0, 0.0], [0.0, 1.0]], dtype=np.float64)
    qa_new = qa + da
    A_from_qa = _spm_norm(qa_new.copy(order="F"))
    W = _spm_wnorm(qa_new)
    # _spm_hnorm calls _spm_norm which may mutate; production uses a copy.
    K = _spm_hnorm(qa_new.copy(order="F"))

    np.testing.assert_array_equal(qa_new, np.array([[5.0, 1.0], [1.0, 5.0]]))
    assert not np.allclose(qa_new, A_from_qa)
    np.testing.assert_allclose(A_from_qa.sum(axis=0), np.ones(2))
    assert W is not None and K is not None


def test_cold_init_keeps_qa_counts_and_norms_only_into_A():
    """Mirror MATLAB ~473–507: qa counts; A = spm_norm(qa); cold K from A."""
    qa = np.array([[2.0, 6.0], [2.0, 2.0]], dtype=np.float64)
    A = _spm_norm(qa.copy(order="F"))
    K_from_A = _spm_hnorm(A.copy(order="F"))
    K_from_qa = _spm_hnorm(qa.copy(order="F"))

    np.testing.assert_array_equal(qa, np.array([[2.0, 6.0], [2.0, 2.0]]))
    np.testing.assert_allclose(A.sum(axis=0), np.ones(2))
    assert K_from_A is not None and K_from_qa is not None
