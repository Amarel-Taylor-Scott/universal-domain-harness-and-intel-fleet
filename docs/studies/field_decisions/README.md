# Field decisions after a correction

A contractor asks whether an inspection belongs to a job. A service coordinator asks which record applies after the scope has changed. Both decisions can fail if a lookup picks the wrong unit of work.

This study has two independent parts. The first reproduces an aggregate comparison of [Norfolk public records](permit-evidence.md). The second tests a proposed policy on invented records. Neither evaluates a commercial product.

## Run the study

Python 3.10 or newer and the standard library are sufficient. From this directory, run

```sh
python3 -I -B test_replay.py -v
python3 -I -B replay.py
python3 -I -B replay.py --all
python3 -I -B replay.py --seed 56
```

The scripts read local files and write results to standard output. No network access or credentials are needed.

## What to compare

- **Match the correct record.** In a three-month permit cohort, matching inspections on parcel alone created 27,751 candidate pairs. In 23,927 of them, the permit number differed. [Source windows and exact counts](permit-evidence.md) explain the comparison.
- **Score the value and evidence.** A result can name the right disposition but apply a value from the wrong role. A correct value can still cite an obsolete record.
- **Retain equally ranked evidence.** The first result can conceal a simultaneous conflict. A deliberately added ineligible draft makes a two-result cutoff fail in the control test.

## Fictional exercise

[The ten checks](data/layers.json) describe a proposed policy. [The case definitions](data/patterns.json) explicitly specify the correct result for each situation. [The workflows](data/work.json) supply alternative values, item names and roles. All twelve use one structured rule set. Role, scope and company checks protect a simulated record selection. Disabling a check is a test mutation only. Actual access control must happen before unauthorized information is exposed to a caller.

Each workflow has one starting point and 43 parent-to-child edits. A field change, an inserted row or a removed row each counts as one edit. This produces 528 states. The harness tries the original, reversed and rotated row orders for 1,584 evaluations per setting. Some rotations coincide in small inputs. The samples reuse the same 44 patterns and are not independent observations of work in the field.

### How to read a case

For the edited social post, the approved revision is 8. Moving the schedule alone leaves that revision intact. Changing the requested material revision to 9 requires confirmation. After the new approval, the current row again supports the answer. All dates are days in a fictional December. The issue minute uses a common day. An age of 15 minutes passes the stated 15-minute limit. A missing or stale receipt blocks use.

The pattern table uses A, B and C as internal row references. An answer such as `new:B` means use the alternative value with B as its decisive source. `Confirm:AB` means leave the value blank and cite both sides of a conflict. `Hold:` means no eligible source was available. Inserting a different company's record cannot supply evidence for the requested company. The evaluator uses the request and records, never the expected answer.

### Reproduced checks

Default seed 271226, checked 27 December 2026. The outcome must match exactly, including all decisive source IDs.

| Configuration | Label | Label and value | With source IDs |
|---|---:|---:|---:|
| All ten rules | 1,584 | 1,584 | 1,584 |
| Reader-role check omitted | 1,584 | 1,512 | 1,512 |
| Newest record only, then all checks | 1,082 | 1,046 | 938 |
| Newest two, then all checks | 1,584 | 1,584 | 1,584 |

Changing the seed varies row identifiers and order. It does not create new policy semantics. The apparent success of the newest-two method depends on the small fixtures. The separate control test adds a later draft to a tied pair and verifies that truncation loses decisive evidence.

The optional full comparison evaluates 1,024 subsets, or 1,622,016 policy evaluations. Across the 512 paired settings for the item-over-default preference, enabling it improved 160, worsened 160 and left 192 unchanged. For example, a draft local exception can displace a valid fallback when the approval check is absent. Select eligible evidence before applying preference.

The fully enabled policy implements the behavior specified by the exercise. Passing the suite checks consistency with the examples. It does not establish generalization, timing savings, business outcomes or performance of an AI assistant. Add unseen, independently labeled cases before using a score to make a product decision.

## Extend one condition

Add a child to the pattern table and specify the expected disposition, value and citations before running the evaluator. Keep a neighboring control that should not change. Inspect missing records, repeated events and partial reads. Update the expected shape and totals in the tests only after reviewing the affected cases.

The companion study distributes grouped counts, with no property addresses, coordinates, permit numbers, participant identities, customer records or licensed listings.
