# Two-agent train smoke test (2026-11-28)

The Investigator and independent Verifier share one 15-call tool budget. The
Verifier receives the question, draft JSON, and saved SQL evidence, not gold or
injection labels. Each case runs in a fresh process; at most one Investigator
revision follows review. Gold and report scoring run only after the solver exits.

| Train case | Type | Final status | Gold fields | Report check | Tool calls | Run |
| --- | --- | --- | ---: | --- | ---: | --- |
| C01 | Return spike | completed | 9/9 | pass | 4 | `runs/batch/multi_smoke_20261128_01/C01` |
| C06 | Traffic spike | completed | 9/9 | pass | 3 | `runs/batch/multi_smoke_20261128_01/C06` |
| C23 | Basket-size decline | completed | 9/9 | pass | 4 | `runs/C23/multi_agent_20261128_06` |
| C46 | No anomaly | completed | 9/9 | pass | 3 | `runs/C46/multi_agent_20261128_02` |

C23 was 6/9 in the archived single-agent train extension. In the first
two-agent development attempt, the Verifier requested a revenue decomposition
and the Investigator changed its cause to lower units per order, but a verifier
response-format conflict stopped that run. The conflict was fixed and the final
C23 run above passed. Do not treat these repeated train runs as a controlled
single-versus-two-agent accuracy estimate.

C46 initially failed a prose consistency check after the one allowed revision.
Shorter, targeted revision feedback fixed the issue in the final run above.
Earlier failed development runs remain in `runs/C23` and `runs/C46`.

An additional user-run C23 attempt (`runs/C23/fed266a1`) failed because the
Investigator chose `aov` rather than the observed `units_per_order` component.
Another attempt (`multi_agent_20261128_05`) chose the right component but failed
a prose check, while the Verifier listed unavailable queries. The review now
checks the selected decomposition component directly, filters unavailable or
already-completed query requests, and gives a focused prose correction. The
next C23 run (`multi_agent_20261128_06`) passed. These development retries show
remaining model variability; they are not independent evaluation samples.

These four selected train cases show that the workflow runs and can pass the
existing checks across several anomaly types. They do not establish reliability,
uncertainty quality, or generalization. The held-out test split was not opened or
run during this work. Freeze the implementation before one paired test run.
