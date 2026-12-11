# ASM research status — 2026-12-12 (Taipei)

## Research question

Can state-dependent selective perception improve agent reliability or resource use beyond a strong conventional baseline? ASM explores biological specificity as an engineering analogy, not a claim of biological equivalence or novelty. One event may match multiple receptors without rewriting its source record.

## Reproduce the public development preview

The public implementation at commit [f8dd985](https://github.com/edgarstool/agent-sensory-modality/tree/f8dd985ec3f35f90213b698f3c8c3573b0008ee7) was freshly cloned and checked on 2026-12-12 (Taipei).

```sh
git clone https://github.com/edgarstool/agent-sensory-modality.git
cd agent-sensory-modality
git checkout f8dd985ec3f35f90213b698f3c8c3573b0008ee7
python -m unittest discover -s tests -v
python -m sensory
```

Observed: 15/15 unit tests passed; CLI fixture ran successfully. It activated two distinct receptors for a single build event, rejected an environment mismatch, and emitted explicit observation references. The receipt marks authorization NOT_EVALUATED. No model or paid API is needed for these checks.

These tests are implementation checks, not an agent-reliability benchmark.

## Earlier research observations (author-reported; not yet publicly reproducible)

The following are aggregate findings from dated internal development experiments. Their raw data, complete implementations, and evaluation receipts are not included in this public preview. The findings should not be treated as independently verified by a reader of this repository.

| Experiment | Observed result | Interpretation |
|---|---|---|
| Contract conformance (29 synthetic cases) | Specialized and shared methods both 29/29 | Conformance parity, not superiority |
| Native predicate pushdown (24 receptor/time combinations × 10,000 fixture events) | No missing, extra, or duplicate event references across 240,000 comparisons | Same-author fixture differential check, not a general guarantee |
| Historical replay (1,667 real agent-event metadata rows) | Tested projections matched native SQL | Limited retrospective parity; no live integration or independent oracle |
| Heterogeneous evidence composition (5 historical runs) | Native comparator and shared approach agreed: one conflict, three missing-support cases, one artifact corroboration | Classification agreement; neither exit status nor digest establishes deliverable correctness |
| Review triage (7 historical runs) | Same decision/reason lists for both approaches | No demonstrated decision benefit on these cases |

## Negative results matter

An earlier model-level evaluation produced zero exact task successes in both compared arms on 40 scenarios. A late-receptor replay prototype was substantially slower than indexed SQL in one unequal-work run. A subsequent native predicate pushdown experiment achieved matching references; its median was about 1.10× the direct SQL median on the same-output fixture (21 alternating runs, including query planning metadata on the compiled side).

For the later seven-run review-triage experiment, the direct method was the preferred default on trusted captured inputs. The shared implementation added normalized observation references as an optional feature. A timing comparison was not feature-equivalent, so it does not establish a general performance advantage for either architecture. No production adoption is claimed.

The research decision is to retain simple native methods when they are sufficient. A shared perception layer should be investigated further only when an actual consumer needs reusable, interoperable evidence references or late integration of heterogeneous sources, and then compared against an equally capable native baseline.

## What remains unproven

- Model-level task success, token savings, safety, or generalization improvements.
- A production security or authorization boundary.
- Independent human replication of the research findings above.
- Reduced integration or maintenance effort across real systems.

The proposed funded study is prospective, not completed. It would compare ordinary retrieval, a strong conventional baseline, and ASM under equivalent information and authorization conditions. Its final size depends on calibration and resources.

## Data and provenance

The original research began in September 2026 in Edgar's conversations with AI. AI assisted with implementation, testing, and editorial organization. The internal research evidence is not a complete conversation export. Private event payloads, conversation logs, credentials, and third-party personal information are not published. Future public evaluation cases should be synthetic or de-identified with documented provenance.

## Support

[Manifund research proposal](https://manifund.org/projects/agent-sensory-modality-selective-perception-for-reliable-ai-agents) — funding requested, not awarded. No funding or independent review is implied by this link.
