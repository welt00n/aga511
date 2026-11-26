import numpy as np


def fit_amdahl(sms, times):
    n = np.array(sms, dtype=float)
    columns = np.column_stack([np.ones_like(n), 1 / n])
    (serial, parallel), *_ = np.linalg.lstsq(columns, np.array(times), rcond=None)
    one_unit = serial + parallel
    return {"s": serial / one_unit, "p": parallel / one_unit, "t1": one_unit, "ceiling": one_unit / serial}


def amdahl_speedup(fit, n):
    return 1 / (fit["s"] + fit["p"] / np.asarray(n, dtype=float))


def fit_gustafson(sms, scaled_speedups):
    n = np.array(sms, dtype=float)
    shortfall = n - np.array(scaled_speedups)
    return {"s_prime": float(np.sum(shortfall * (n - 1)) / np.sum((n - 1) ** 2))}


def parallel_fraction(speedup, units):
    return (1 - 1 / speedup) / (1 - 1 / units)
