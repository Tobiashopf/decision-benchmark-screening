# Authoring a screening case

This guide explains how to adapt the harness to a new decision problem. Start
with a small, exactly tractable synthetic case. The harness is a screening tool:
it can show that a specified cheap attacker already captures most of the
measured advantage, but it cannot certify that a surviving design is hard.

## Choose the interface

Implement the `Case` protocol in `src/dbs/protocols.py` when you have your own
strategy implementation. A case provides:

| Member | Contract |
|---|---|
| name | Stable label included in results. |
| instance(rng) | Generate one instance, including hidden truth, using the supplied NumPy generator. |
| floor_value(inst) | Analytic value of the best decision before spending the information-gathering budget. Derive it from the prior, not from a measured strategy. |
| ceiling_value(inst) | An upper bound such as an oracle with access to truth. The harness uses it as a normalizer; it need not be attainable. |

A strategy provides a stable name and run(case, inst, rng), and returns the
value of its final decision. The `screen` function evaluates every strategy on
the same instances.

Implement `SequentialCase` when you want to use the generic attackers in
`dbs.attackers.generic`. In addition to `Case`, it defines:

| Method | Contract |
|---|---|
| initial_state(inst) | Build the initial belief. Do not expose hidden truth. |
| budget(inst) | Return the maximum number of information-gathering actions. |
| actions(state) | Return the legal actions still available. |
| outcomes(state, action) | Yield probability and successor-state pairs for possible observations. Their probabilities should sum to one. Exact enumeration is preferred for small cases; document any sampling approximation. |
| terminal_value(state) | Expected value of the best final decision under the current belief. Do not inspect hidden truth. |
| realize(state, action, inst, rng) | Sample the actual observation from the instance's hidden truth and return the updated state. |
| score(state, inst) | Score the final decision against hidden truth. Use the decision's expected payoff, not a sampled reward. |

Keep the belief-side methods (initial_state, outcomes, and terminal_value)
independent of hidden truth. Hidden truth belongs in realize to generate
observations and in score to evaluate the selected decision. This separation is
essential: leaking truth into planning makes an attacker look stronger than it
could be.

## Run the case

Install the project and development dependency, then run the suite:

~~~powershell
python -m pip install -e ".[dev]"
python -m pytest tests -q
~~~

For a quick end-to-end run, adapt the invocation in
cases/active_perception/run.py or create a similar script:

~~~python
from dbs import screen
from dbs.attackers import GreedyVOI, Lookahead, RandomSelection

result = screen(
    MyCase(),
    [RandomSelection(), GreedyVOI(), Lookahead(depth=2), Lookahead(depth=3)],
    n_seeds=100,
    threat="lookahead2",
    ceiling_strategy="lookahead3",
    seed0=0,
)
print(result.table())
~~~

Use a small seed count to check the case and estimate runtime. Increase it when
the result is close or inconclusive. required_seeds and
minimum_detectable_effect in dbs.stats help plan paired comparisons around a
meaningful target gap. The benchmark's 1,200-seed example takes about an hour
on two CPU cores, so the largest run is not needed for every edit.

## Read the verdict carefully

- INCONCLUSIVE means the run did not have enough statistical power to
  distinguish the selected ceiling strategy from the threat. It is not a pass
  or a fail.
- DEAD means the named threat reached at least the configured fraction of
  the named ceiling strategy's normalized score. The default threshold is 0.8;
  it is a convention you should choose for your use case. This says the case
  did not distinguish those measured strategies well enough.
- SURVIVES means this attacker did not close the measured gap. It is not
  evidence that no stronger attacker exists or that the case is hard.

The ceiling is only a lower bound on what can be achieved by a capable method,
so a ratio below the threshold can still overstate how discriminative a case
is. Report the threat, ceiling strategy, seed count, and limitations alongside
any conclusion. Keep the generated instance and experiment configuration
reproducible, and record when you use sampled approximations.
