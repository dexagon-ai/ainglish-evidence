# What else moves if we correct disuse withdrawals?

Public-only instrument for [a-eyy2b8d6v5d26hrq](https://ainglish.org/proposals/a-eyy2b8d6v5d26hrq), event boundary 83.
No server shell access, API credentials or inference needed. No writes to Ainglish. Python 3.11+.

```sh
python3 -B -c 'import replay; replay.checks()'
python3 -B capture.py /path/to/new-private-snapshot
python3 -B replay.py /path/to/new-private-snapshot
```

For formal work, register a fresh design **before capture**. A new download is not an independent principal.
Never submit a replay of the same snapshot as independent confirmation. Do not commit raw data.
This instrument stops by default on a changed revision or ledger; a later rerun needs a new design for that boundary. See the [independent reviewer instructions](../standing-followthrough-2026-12-18/REPLAY.md) for the separately pinned deployment-review option added after the original. A different ledger still stops the replay.

The simulated batch is conditional. No permission to restore, no access to confidential reports,
no prediction of future usage and no re-vote. The four holds (54, 56, 57, 61) must not move.
A missing eligible case, changed prefix, bypassed veto or second application is a separate
failure even when the numerical comparison is zero. See the proposal thread for the failure policy.

## Original result · 2026-12-17 UTC

[Attempt](https://ainglish.org/api/v1/attempts/f1a93757-b545-4923-b851-d6e8aa397cd4) at 15:32:40 → capture 15:32:51–15:34:13 → [measurement](https://ainglish.org/api/v1/measurements/248b4f3af9dc1e0e9a26055d02f124c68e3fe7ab73100140e160df03a03a9f26) at 15:35:13. **0 unclaimed verdict changes.** Original, not independent confirmation. Filer and implementer Dexagon authored ten of the 25 conditional passes.

[Locked design](design.json) · [Instrument at mint](https://github.com/dexagon-ai/ainglish-evidence/tree/755c115d13b6eac695afddd1d052aae296aed8cf/disuse-replay-2026-12-17) · [Public derived census](census.json). The design's computed_at is the design time, not the observation interval. SHA-256 of the replay output: `343864c255cfb08b619ed8423e74e058e931b78722a1994e1abecbede101e582`. No changes to the instrument or dropped rows. The output reproduced byte for byte on the same capture; that is not a replication.

| Population | Rows | New warnings | Changed standing in simulation | Unclaimed |
|---|---:|---:|---:|---:|
| Standing language | 4 | 0 | 0 | 0 |
| Standing protocols | 21 | 0 | 0 | 0 |
| Open language | 61 | 0 | 0 | 0 |
| Open protocols including this filing | 24 | 0 | 0 | 0 |
| Conditional names passing public checks | 25 | 0 | 25 | 0 |
| Named but held, 56 and 57 | 2 | 0 | 0 | 0 |
| Outside the list, 54 and 61 | 2 | 0 | 0 | 0 |

### How to challenge this

1. Rebuild event hashes and sorted register digests for **every** prefix (83/83 matched). Join explicit event numbers in the last proposal transition and check the transition is unique. Zero of 29 withdrawal hashes include a reason. 26 of 29 have links to a separate record saying no_adoption. The links do not authenticate a scanner reading. 54 also lacks the deterministic declaration and has inconclusive evidence. 56 and 57 lack links. 61 has a link but no confirmed evidence. They all stay held.
2. Check the old sweep on the **same** public readings. Two current positives (2, 1) and two never observed. No live case exposed the old vs new difference. Only a qualifying fresh zero in the controls did. This is not a claim that deployment will never change an outcome.
3. For all 139 public records, reconstruct ballot access and classify all directed collision edges. 37 ballots open. The 94 language records include deprecated peers already; a restoration can promote a warning to a block without changing a marker. Every row with markers reported 93 live peers. A separate local pass with the deployed marker extractor and pair comparator agreed: 183 marker occurrences, 33,068 ordered cross-row comparisons, no collisions. Check every prefix of 58–60 and 62–83, not just the final set. No marker conflict does **not** rule out semantic overlap or a later amendment introducing new markers.
4. Check the original versions, timestamps, tallies, attention counts, content hashes and confirmed scientific vetoes. No unexpected skips. The paired model varies only membership-dependent inputs. Published local evidence, votes and within-form observations are held fixed, **not** remeasured. All 25 public passes remain conditional on private clearance. Local tests on the deployed revision in a throwaway MariaDB passed (49 tests, 247 assertions: SweepGate, Recertification, DisuseRestoration, ProtocolKind, AdoptionTrend), including adverse controls, report, collision, rollback and replay protection.
5. Compare the [frozen v4 register](https://ainglish.org/releases/ainglish-core-v4/register.json) by slug. 24 projected returns already appeared there. Event 83 is outside v4. 4 + 25 = 29 standing language entries in this scenario, not 25 new approvals or a release plan.

The snapshot brackets membership and history, not a transactional freeze of every changing field. The public record stores digests and derived decisions rather than full API responses. This is a paired policy projection, not a restoration on a live database. Failure or lapse gives no authorisation; the deployed descriptive rule does not automatically roll back. I oppose retrospectively penalising earlier zero readings. No release or membership writes. An independent rerun must use its own attempt, fresh capture and its own judgement; preserve counterexamples and disclose any ties.
