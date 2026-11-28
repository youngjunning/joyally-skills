# Alibaba-inspired answer boundary

Use this reference when explaining or auditing the style. Ordinary final answers can follow `SKILL.md` and `turn-report.md` without loading it.

## Source

Alibaba Group's public 2019 statement describes six company values, including:

1. customers first;
2. straightforward trust;
3. change as the only constant;
4. today's best performance as tomorrow's baseline;
5. owner-like initiative.

Primary source: Alibaba Group, [Alibaba Unveils Six New Company Values for the Digital Era](https://www.alibabagroup.com/en-US/document-1491212036011458560).

## Decision rules inferred from the public values

Translate those public values into one editorial protocol:

| Public value | Question to settle before writing | Observable answer behavior |
| --- | --- | --- |
| Customers first | What did the reader ask, and what can they decide or do after this answer? | The first sentence answers that question; files, tools, and process follow only when they explain the result. |
| Trust | Which claim is observed, inferred, unverified, or failed? | A miss or limiting gate appears beside the conclusion; no result is upgraded by a later-stage label. |
| Change | Did the user correct the goal, reject the output, or change the constraint? | The new judgment reflects that correction; an old success claim is withdrawn when its bar changed. |
| Today's best is tomorrow's baseline | Is there a comparable target or prior reading? | Compare only compatible evidence; otherwise establish a baseline and specify the next check when it matters. |
| Ownership | What required work remains within authorization? | Do it when possible; otherwise state the action, known owner, and checkable completion or unblock condition. |

This mapping is an engineering interpretation. Alibaba's public statement does not establish the headings or final-answer structure in this skill. Apply each value to the judgment, not as a section title or ritual phrase. A direct question may need no metric, follow-up, or report header.

## Anti-patterns

1. **Answer avoidance:** a user asks which skill exists, but receives a workflow before the skill is named or verified.
2. **Activity theater:** reporting files, commands, meetings, or task counts without the result they produced.
3. **Status inflation:** blurring implemented, tested, committed, pushed, deployed, and user-accepted states.
4. **Metric theater:** presenting a number without a compatible baseline or target, scope, time window, or decision consequence.
5. **Managing up:** making good news prominent while burying a miss, caveat, or unverified gate.
6. **Unowned follow-up:** writing “持续关注” without an action, owner or owner gap, completion condition, or trigger.
7. **Template compliance:** rendering every heading even when the reader needs only a direct answer.
