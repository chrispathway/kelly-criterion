# Kelly criterion

A notebook for working out how much of your bankroll to bet when you have an
edge, and for checking that the answer is right by simulating it rather than
arguing about it.

The Kelly criterion says to bet a fraction

    f* = (b * p - q) / b

of your bankroll each round, where `p` is your chance of winning, `q` is
`1 - p`, and `b` is the net odds (stake 1, win `b` on top of your stake). For a
coin that comes up heads 60% of the time at even money, that comes to 20%.

![Simulated outcome by bet size](images/outcome.png)

The green line is where a typical run of 200 bets ends up, plotted for every bet
size from nothing up to ruin. It peaks at 20%, which is what the formula said,
and none of that peak comes from the formula. Bet less and you grow more slowly.
Bet more and you also grow more slowly, and past about 39% you go backwards,
even though every single bet is still profitable.

## Running it

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/jupyter notebook kelly_criterion.ipynb

Change the three numbers at the top of the notebook to whatever bet you are
looking at and run it again. The growth curve, the race between five bet sizes,
the simulation and the table of outcomes all follow from them.

## What is in here

- `kelly_criterion.ipynb` - the notebook: the explanation and the charts
- `kelly.py` - the formula and the simulation
- `plots.py` - the charts
- `kelly_viz/` and `output/` - the animations used in the video version

## Worth knowing

The maths is exact, but it takes `p` as given, and on a real bet you are
estimating `p`. Overestimating your edge is punished a lot harder than
underestimating it, which is why plenty of people bet half of what Kelly tells
them to and accept slower growth for smaller swings. The notebook shows what
that trade costs.
