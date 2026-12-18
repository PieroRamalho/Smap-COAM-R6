"""Numerical routines for the ARMA–EDM experiments.

Use experiments.drivers.prepare for I/O and fitting on the archived samples.
"""
from .design import candidates, censored, crps, link, mask, quantile_crps, simplex
from .engine import Filter, Fit, kernel, kish
from .study import choose

__all__ = ["Filter", "Fit", "candidates", "censored", "choose", "crps",
           "kernel", "kish", "link", "mask", "quantile_crps", "simplex"]
