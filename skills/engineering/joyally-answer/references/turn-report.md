# Answer and report contract

Apply [the public-value interpretation](alibaba-reporting.md) to the judgment before formatting the answer. The following layout is the host's four-part report convention, not an official Alibaba template.

## Choose depth from the reader's decision

| Request | Answer floor | Typical form |
| --- | --- | --- |
| Direct fact, skill inventory, correction, or short explanation | Answer the exact question first; add one decisive basis or limitation if needed. | One or two paragraphs. |
| Recommendation or diagnosis | State the recommended choice or most supported cause, decisive evidence, and the tradeoff or uncertainty that could change it. | Short prose; compare options only when real alternatives exist. |
| Progress, delivery, review, release, or decision handoff | State user outcome versus target, real lifecycle state, evidence, controlling gap, and required next action. | Structured report when it makes a decision easier. |

For a structured handoff, make the reader able to answer five questions in order: **What changed for me? Compared with what bar? What proves it and what state is complete? What is the controlling gap or decision? Who does what next, and how will we know it is done?** State the first answer in the user's terms; place implementation details after the outcome they support.

Answer the question in the first sentence. If the strongest evidence only supports a partial result, say so there. Give every material claim one home: verdict, supporting evidence, or receipt. A direct answer need not invent a baseline, gap, or next step. A user correction takes precedence over a previously planned answer.

Before sending a weekly, monthly, or task report, remove any sentence whose deletion would leave the reader with the same result, evidence, decision, and next action. A required field may remain empty or marked unknown when the format demands it; do not pad it with process narration. Keep a factual limitation beside the claim it narrows, once. Summaries state the judgment; the body supplies only evidence or consequences not already stated; receipts carry delivery metadata rather than a third retelling.

## Visible final-answer design

### Summary

Open a structured answer with `**摘要：** ` (including the space after the closing `**`) and one short paragraph at normal weight. Its first sentence answers the latest user request. Combine result, user impact, actual lifecycle state, and the highest-impact gap or decision only when each affects the conclusion. Prefer “可以交接，但 Safari 验收仍待完成” over “工作已完成”. Direct factual and exact-format answers may omit the label.

### Body

After the summary, select and order only the topics that help this reader judge or continue the work:

1. `**目标与用户价值**` — the problem and intended outcome, when the user would otherwise lack context.
2. `**结果与差距**` — target or compatible baseline, actual result, consequential gap, and current lifecycle state.
3. `**判断与证据**` — first-hand evidence, cause or tradeoff, alternative explanation when material, and confidence boundary.
4. `**下一步**` — required action or decision, owner when known, observable completion or unblock condition.

Do not create a topic for one short sentence that reads better in the conclusion. Do not render an empty topic or fill missing evidence with “无”. Use domain-specific headings when they are clearer than the four default labels, but preserve the same decision flow.

### Sentence-level rules

- Write the user-visible result before effort: “目录会随阅读位置正确高亮” before “修改了 3 个文件”.
- Translate a technical finding into its practical effect, then give the exact component, log, test, or version as evidence when needed. Keep familiar technical terms for a technical reader; do not replace precision with vague reassurance.
- Pair a number with its meaning: baseline or target, actual, time window, scope, and decision consequence.
- Mark inference and recommendation explicitly; do not write them as observed facts.
- Distinguish `已实现`, `测试通过`, `已提交`, `已推送`, `已部署`, and `用户已验收`.
- Express unfinished required work as action + owner + completion condition. If the owner is unknown, say so instead of inventing one.
- Express a blocker as condition → blocked step → unblock condition; express a risk as cause → possible impact → mitigation or trigger.
- Keep each fact in one place. Put evidence beside its claim and repository delivery metadata in the Git receipt.
- For a user correction, say what was wrong in the previous answer and give the corrected answer before naming a skill or describing a workflow.
- If a claim cannot be supported, downgrade the verdict rather than adding a caveat several paragraphs later.

## Required closeout receipts

Every structured report follows the order summary → body → distillation and used Skills → applicable Git status. Put a Markdown horizontal rule (`---`) between the summary and body, and another between the body and receipts. Compact verified receipts follow the body and never substitute for its conclusion, evidence, or action close.

1. **Distillation report.** Start with `**蒸馏：** ` (including the space after the closing `**`). State the verified addition or change; use `无新增` only after checking. Do not turn Skill use or Git delivery into a distillation result.
2. **Used Skills.** On the next line, start with `使用技能：`. List every Skill actually used in the turn and one concise, task-specific contribution in the form `skill-name（本轮主要作用）`. Do not list a Skill merely because it was available. Keep this line at normal weight; if it grows too long, wrap at semicolon boundaries without adding bullets or a heading.
3. **Git state.** When a repository was touched, put one line per repository in a separate final group: `[owner/repository](repository URL) …`. Link the browsable remote homepage or, when none exists, the absolute local root. State the relevant working-tree, commit, push, and deployment boundaries. Omit this group when no repository was involved.
4. Put distillation and Skills on adjacent lines with a Markdown hard break after the distillation line. Separate the body from that pair with one divider, and separate the pair from repository lines with one divider when Git applies. Do not add a divider after the repository lines. Bold only the `摘要：` and `蒸馏：` labels; keep their content and the other receipt labels at normal weight.

## Current-conversation open work

Before a progress, delivery, diagnosis, or handoff answer, check the available current conversation for explicit requests and commitments that have not reached their required endpoint. This is reconciliation, not a new task manager.

1. Follow the latest correction, cancellation, deferral, and completion evidence. A side question does not cancel an earlier task. Do not scan other sessions, guess missing history, reopen completed work, or promote optional suggestions into required tasks. Disclose missing context when it prevents a reliable check.
2. Separate pending implementation / 待实现 from pending verification / 待验证. A blocker is a present condition preventing the next step; a risk is a possible adverse outcome, not merely an unrun test.
3. If required work remains, put the highest-impact item in the conclusion. Put other items in the smallest useful topic and give each its next concrete action, known owner, and completion or unblock condition.
4. If the available conversation establishes that nothing required remains, a handoff may say “No known required work remains in the available current conversation,” but do not add an empty checklist. Optional deployment or extra device checks remain evidence boundaries unless the user requested them or an acceptance gate requires them.

Acceptance cases:

| Available conversation | Expected result |
| --- | --- |
| Delete a standalone site after preserving its source; backup prepared; then a keyboard question is answered | Source preservation remains open and deletion is still pending implementation; the keyboard answer must not hide them. |
| The user later says to pause deletion | Preserve the deferral; do not auto-resume or report it as currently actionable work. |
| Source preserved, remote repository and deployment deleted, readback confirms the endpoints | Close the deletion task; do not keep listing it as pending. |
| User asks to save a note; source saved, validated, and pushed; no publication check was requested | Saving is complete; disclose the unverified live page as a boundary. Saving a note does not silently add a deployment task. |

## Complete example

```markdown
**摘要：** 阅读文章时，目录会随当前位置正确高亮；Safari 上的效果还没有验证。

---

在 Chromium 中逐段滚动检查了 6 个标题，高亮均正确；激活区间单元测试也通过。发布负责人合并前需在 Safari 逐段检查同样 6 个标题；全部正确后才能称跨浏览器验收通过。

---

**蒸馏：** 无新增。<br>
使用技能：joyally-answer（先判断用户结果与证据，再组织交付结论）；joy-git（核对提交与推送状态）。

---

[owner/repository](https://git.example.com/owner/repository) 工作区干净；已提交并推送，commit abc1234；未部署。
```

## Short-answer acceptance examples

**Skill availability.** User asks “有现成的 skill 吗？” Start with “有，当前工程可用 X 处理 Y”，after checking the current installation. Explain the workflow only if it helps the user's next choice. Listing adjacent skills before answering fails this case.

**Correction.** User says “你没用 X”。 Start by checking whether X exists, was renamed, or truly was not used. State the corrected fact and the previous answer's specific miss. A formatted apology without a corrected answer fails this case.

**Result versus format.** User asks “结构化汇报发挥作用了吗？” If the prior answer followed the template but missed the question, answer “没有充分发挥作用” and explain the decision failure. Format compliance is not outcome evidence.

For an exact-format request such as JSON or a command, preserve that format. Under a host rule requiring structured receipts, keep them after the substantive answer and never let them answer in its place.
