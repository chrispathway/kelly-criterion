"""The Kelly criterion: the maths and the simulation.

One bet, repeated. You win with probability ``p`` and are paid net odds ``b``
(stake 1, get your stake back plus ``b``), otherwise you lose the stake.
Betting a fraction ``f`` of your bankroll multiplies it by ``1 + b*f`` on a win
and by ``1 - f`` on a loss.
"""

from dataclasses import dataclass

import numpy as np


def edge(p, b=1.0):
    """Expected profit per 1 staked. Below zero there is no bet worth making."""
    return b * p - (1.0 - p)


def kelly_fraction(p, b=1.0):
    """The fraction of the bankroll that maximises long-run growth."""
    return edge(p, b) / b


def growth_rate(f, p, b=1.0):
    """Expected log growth per round at bet size ``f``. Vectorised over ``f``.

    This is the quantity Kelly maximises: bankrolls compound, so what matters
    over many rounds is the average of the log, not the average of the money.
    """
    f = np.asarray(f, dtype=float)
    win, loss = 1.0 + b * f, 1.0 - f
    with np.errstate(divide="ignore", invalid="ignore"):
        g = p * np.log(win) + (1.0 - p) * np.log(loss)
    return np.where((win > 0) & (loss > 0), g, -np.inf)


def break_even_fraction(p, b=1.0, tol=1e-12):
    """The bet size above Kelly at which growth falls back to zero.

    Bet more than this and the bankroll shrinks over time even though every
    individual bet still has a positive expected value.
    """
    lo = kelly_fraction(p, b)
    if lo <= 0:
        return 0.0
    hi = 1.0 - 1e-12
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if growth_rate(mid, p, b) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def expected_final(f, n_rounds, p, b=1.0):
    """The exact average final bankroll, ``(1 + f * edge) ** n_rounds``.

    Worth knowing that this rises with every extra unit you bet, right up to
    staking everything. It is not a useful target: the average is held up by a
    vanishingly small number of runs that win almost every round, and no amount
    of simulation will find them. What a run actually does is the median.
    """
    return (1.0 + np.asarray(f, dtype=float) * edge(p, b)) ** n_rounds


def flips(n_rounds, p, rng):
    """A run of luck: True where the bet was won."""
    return rng.random(n_rounds) < p


def bankroll_path(wins, f, b=1.0, start=1.0):
    """Bankroll after every round, with ``start`` prepended as round zero."""
    step = np.where(wins, 1.0 + b * f, 1.0 - f)
    return np.concatenate([[start], start * np.cumprod(step)])


def race(fractions, n_rounds, p, b=1.0, seed=0, start=1.0):
    """Several bet sizes over one shared run of luck.

    Everyone sees the same wins and losses in the same order, so any difference
    between the paths is down to sizing rather than to luck.

    Returns ``(wins, paths)`` where ``paths[i]`` belongs to ``fractions[i]``.
    """
    wins = flips(n_rounds, p, np.random.default_rng(seed))
    paths = np.array([bankroll_path(wins, f, b, start) for f in fractions])
    return wins, paths


def final_bankrolls(fractions, n_rounds, n_trials, p, b=1.0, seed=0):
    """Repeat the whole run ``n_trials`` times and keep the final bankroll.

    Returns an array of shape ``(n_trials, len(fractions))``, in multiples of
    the starting bankroll. Each trial reuses its own flips across every bet
    size, so the sizes are compared on identical luck.
    """
    rng = np.random.default_rng(seed)
    wins = rng.random((n_trials, n_rounds)) < p
    out = np.empty((n_trials, len(fractions)))
    for i, f in enumerate(fractions):
        step = np.where(wins, 1.0 + b * f, max(1.0 - f, 1e-300))
        # summing logs rather than multiplying keeps the long runs from
        # overflowing to inf or collapsing to zero on the way
        out[:, i] = np.exp(np.log(step).sum(axis=1))
    return out


def summarise(fractions, finals, ruin_level=0.1):
    """Per bet size: how it typically ends, and how badly it can end.

    ``ruin_level`` is the share of the starting bankroll below which a trial
    counts as wiped out.
    """
    rows = []
    for f, col in zip(fractions, finals.T):
        rows.append({
            "fraction": float(f),
            "median": float(np.median(col)),
            "mean": float(np.mean(col)),
            "worst_tenth": float(np.quantile(col, 0.10)),
            "lost_money": float(np.mean(col < 1.0)),
            "wiped_out": float(np.mean(col < ruin_level)),
        })
    return rows


def summary_table(fractions, finals, labels=None, ruin_level=0.1):
    """``summarise`` as a printable block of text."""
    rows = summarise(fractions, finals, ruin_level)
    labels = labels or [f"{f:.1%}" for f in fractions]
    w = max(len("bet size"), *(len(x) for x in labels))
    head = (f"{'bet size':>{w}}  {'median':>12}  {'worst 10%':>12}  "
            f"{'best 10%':>12}  {'lost money':>11}  {'wiped out':>10}")
    lines = [head, "-" * len(head)]
    for label, r, col in zip(labels, rows, finals.T):
        lines.append(
            f"{label:>{w}}  {r['median']:>11.2f}x  {r['worst_tenth']:>11.2f}x  "
            f"{np.quantile(col, 0.90):>11.2f}x  {r['lost_money']:>10.1%}  "
            f"{r['wiped_out']:>9.1%}")
    return "\n".join(lines)


@dataclass(frozen=True)
class Bet:
    """A repeated bet: win probability ``p`` at net odds ``b``."""

    p: float = 0.60
    b: float = 1.0

    def __post_init__(self):
        if not 0.0 < self.p < 1.0:
            raise ValueError("p must be between 0 and 1")
        if self.b <= 0:
            raise ValueError("b must be positive")

    @property
    def edge(self):
        return edge(self.p, self.b)

    @property
    def kelly(self):
        return kelly_fraction(self.p, self.b)

    @property
    def break_even(self):
        return break_even_fraction(self.p, self.b)

    def growth_rate(self, f):
        return growth_rate(f, self.p, self.b)

    def expected_final(self, f, n_rounds):
        return expected_final(f, n_rounds, self.p, self.b)

    def multiples_of_kelly(self, multiples=(0.25, 0.5, 1.0, 2.0, 3.0),
                           cap=0.95):
        """Bet sizes to compare against Kelly, as multiples of it.

        Capped just under 1: betting the whole bankroll on a bet you can lose
        ends the game the first time you lose it.
        """
        sizes = [min(m * self.kelly, cap) for m in multiples]
        labels = [f"{m:g}x Kelly ({s:.1%})" for m, s in zip(multiples, sizes)]
        return sizes, labels

    def race(self, fractions, n_rounds=200, seed=0, start=1.0):
        return race(fractions, n_rounds, self.p, self.b, seed, start)

    def final_bankrolls(self, fractions, n_rounds=200, n_trials=5000, seed=0):
        return final_bankrolls(fractions, n_rounds, n_trials, self.p, self.b,
                               seed)

    def describe(self):
        if self.edge <= 0:
            verdict = ("no edge: the Kelly fraction is zero or negative, "
                       "which means do not bet")
        else:
            verdict = (f"Kelly says bet {self.kelly:.1%} of your bankroll "
                       f"each round")
        return "\n".join([
            f"win probability   p  = {self.p:.3f}",
            f"net odds          b  = {self.b:g} to 1",
            f"edge                 = {self.edge:+.3f} per 1 staked",
            f"Kelly fraction    f* = {self.kelly:.4f}",
            "",
            verdict,
        ])
