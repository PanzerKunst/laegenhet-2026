# -*- coding: utf-8 -*-
"""Ordinary least squares, small and dependency-free.

Both valuation models estimate their slope from the comparable sales rather
than having it written down, for the reason the laegenhet AGENTS.md gives in one
line: a number that is transcribed ages without anything breaking. The models
differ in what they regress -- living area and secondary area across
single-family areas on one side, living area across pools on the other -- so
only the solver and the fit statistic are shared. Building the design matrix
is each repository's own business, because that is where the domain is.

Gauss-Jordan with partial pivoting is enough here. The matrices are a handful
of columns over a few hundred rows and are well conditioned once collinear
columns are kept out, which is a modelling decision the callers document.
"""


def ols(X, y):
    """Least-squares solution of X b = y. X is row-wise, y a column."""
    n, k = len(y), len(X[0])
    XtX = [[sum(X[i][a] * X[i][b] for i in range(n)) for b in range(k)] for a in range(k)]
    Xty = [sum(X[i][a] * y[i] for i in range(n)) for a in range(k)]
    M = [row[:] + [Xty[i]] for i, row in enumerate(XtX)]
    for c in range(k):
        p = max(range(c, k), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(k):
            if r == c:
                continue
            f = M[r][c] / M[c][c]
            for j in range(c, k + 1):
                M[r][j] -= f * M[c][j]
    return [M[i][k] / M[i][i] for i in range(k)]


def r2(X, y, beta):
    """Coefficient of determination for a fit already solved by ols()."""
    yhat = [sum(X[i][j] * beta[j] for j in range(len(beta))) for i in range(len(y))]
    ybar = sum(y) / len(y)
    ss_res = sum((y[i] - yhat[i]) ** 2 for i in range(len(y)))
    ss_tot = sum((v - ybar) ** 2 for v in y)
    return 1 - ss_res / ss_tot if ss_tot else 0.0
