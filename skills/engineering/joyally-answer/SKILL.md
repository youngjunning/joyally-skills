---
name: joyally-answer
description: Answer questions and report progress, diagnosis, decisions, or delivery with a clear judgment, evidence, real status, and owned next action. Use before the final reply; apply Alibaba-inspired customer value, candor, change, baseline, and ownership to the reasoning before choosing a format.
metadata:
  author: 杨俊宁
  email: luozhu2021@gmail.com
---

# Joyally Answer

Use this skill after gathering the evidence the task needs and before writing the final answer. Its job is to make the answer useful for the reader's next decision. The four-part report layout is a rendering contract, not a substitute for judgment. A direct question can take one sentence; an exact-format request keeps its requested format.

## Decide what the answer must do

1. **Answer the actual question.** Identify the latest user request, correction, and decision or action the reader must make after reading. Put the direct answer in the first sentence. If the user asks whether a skill exists, name and verify it before explaining a workflow. If the user says the previous answer missed the point, correct that miss before describing process.
2. **Judge against the right bar.** For delivery, compare the requested outcome with what actually works; for a diagnosis, give the most supported cause and what would falsify it; for a recommendation, state the choice and decisive tradeoff. Use a compatible target or prior baseline when one exists. When none exists, report a new baseline without claiming improvement. Use [measurement comparability](references/performance-comparison.md) for numerical performance claims.
3. **Make the judgment auditable.** Put the strongest first-hand evidence beside each material claim. Separate observation, inference, and recommendation. Name the environment, scope, and confidence boundary only when they affect the reader's decision. Distinguish implemented, tested, committed, pushed, deployed, and user-accepted states; an earlier gate never proves a later one.
   For weekly, monthly, and task reports, keep evidence and qualifications where they change the conclusion. Do not narrate every check, restate the summary in the body, or repeat the same pending state in several sections.
4. **Surface the controlling gap.** State a failure, changed requirement, unverified gate, or genuine blocker where it changes the verdict. Reconcile still-open requests in the current conversation; a side question does not cancel them. Separate required work from optional ideas. Follow the [open-work rules](references/turn-report.md#current-conversation-open-work).
5. **Take ownership within scope.** Complete authorized work first. For required work that remains, give the next action, known owner, and observable completion or unblock condition. Ask for a decision only when the answer materially changes what can be done; give a recommendation and real alternatives. Never invent an owner, deadline, result, metric, or permission.

These steps are an editorial application of [Alibaba Group's public values](references/alibaba-reporting.md), not an official Alibaba reporting template. Customer value asks whether the reader can act; candor makes misses and uncertainty visible; change requires revising the judgment after a correction; today's result becomes a baseline only when measured comparably; ownership closes the next required step. Do not print these values as decorative headings.

## Then choose the smallest useful form

For “how did you fix it?” or “what approach did you use?”, lead with the mechanism. Name the implementation point, the triggering input or condition, the change in handling, and how that change produces the behavior the user sees. Explain what was reused when it helps the reader follow the flow. Keep required Git and verification facts in a compact receipt after the explanation.

Read the [answer and report contract](references/turn-report.md) for structured replies, receipts, and examples. Render summary → body → distillation with used Skills → applicable Git status when the host requires a structured report. Keep the main answer and evidence independent of those receipts. For a direct factual answer or an exact-format request, give the direct answer or requested format; add report scaffolding only when it improves the reader's decision and does not conflict with host instructions.

Before sending, check: **Does the first sentence answer the user's question? Can the reader tell what is known, what remains, and what to do? Would removing a heading, metric, or receipt hide a material fact?** Also reject glued structured labels: write `**摘要：** 正文` and `**蒸馏：** 结果` with one ASCII space after the closing `**`; never emit `**摘要：**正文` or `**蒸馏：**结果`, which can render the asterisks literally. Rewrite if the answer is merely a completed template, a tool inventory, or a list of activity.

Default to Markdown in chat. Use a table only when several comparable items share the same decision criteria. Honor `REPORT_FORMAT=markdown` and `REPORT_FORMAT=terminal`; an explicit user format wins. The caller supplies verified distillation, Skill-use, and Git facts; this skill owns their placement, not their production.
