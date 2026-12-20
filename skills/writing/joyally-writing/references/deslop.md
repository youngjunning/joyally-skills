# Non-fiction Deslop Gate

Use this reference for articles, ATA, blogs, technical documentation, proposals, reports, product copy, speeches, and other reader-facing prose. It is adapted from the deslop discipline used by the fiction writing workflow, but contains no fiction-specific rules.

## Purpose

Deslop removes writing that sounds generated, padded, or over-produced while keeping the author's facts, judgment, evidence, terminology, and voice. It is a final quality gate, not a synonym for simplification and not permission to rewrite a document into a generic house style.

Optimize for first-pass comprehension, not for looking human or minimizing word count. A sentence can contain no cliché and still force the reader to guess its structure, hold several unfinished relationships in memory, or reread it. Review those costs as well as the visible style patterns.

Run it after the structure and facts are stable and before delivery. Use the smallest change that fixes the pattern. Never delete a paragraph merely because its wording is weak; preserve its information or rewrite it with a concrete actor, action, object, evidence, or consequence.

## Scope router

| Content | Required pass |
| --- | --- |
| Article, ATA, blog, product or project introduction | Gates A–F + quick checks |
| Technical documentation, proposal, report, speech | Gates A–D, F + E where the document makes broad claims |
| Short transactional copy | Gates A, B, E, F + quick checks |
| Code, configuration, logs, legal text, machine-readable data, verbatim quotation | Do not rewrite; inspect only for surrounding prose if requested |

## Two-pass workflow for long Markdown

Use a baseline-and-rescan pass when the document is long enough that repeated patterns are easy to miss.

1. **Inventory clusters before editing.** Search for repeated binary reversals, rhetorical setup, pronoun-led sentence openings, chatty explanatory transitions, bold spans, em dashes, decorative arrows, slogan-like one-line endings, and metaphor families. Counts are navigation aids, not quality scores or mandatory limits.
2. **Separate source language from narrator language.** Preserve verified product labels, UI names, quotations, domain terms, code, and deliberate voice. Review narrator-added emphasis and metaphor more aggressively.
3. **Edit from large to small.** Remove repeated claims and competing metaphors first; repair paragraph relationships and reading load; then repair templates, vague actors, and unsupported certainty; reduce decorative formatting last.
4. **Re-scan the same categories.** Read each survivor in context. Keep it only when it carries a real contrast, navigation function, product identity, or necessary emphasis.
5. **Compare the before and after meaning.** Numbers, conditions, states, links, code, examples, and decision boundaries must remain intact even when the prose becomes shorter.

Do not optimize for the lowest marker count. A technical article may legitimately need bold labels, arrow flows, or one defined metaphor. The failure mode is clustering and repetition without additional information.

### Evidence and intervention

A pattern match is an observation, not yet an editing decision. Locate the passage and explain the reading problem before changing it: ambiguity, redundant setup, an unsupported claim, or an avoidable memory burden. Keep protected content, useful structure, and deliberate voice out of the defect count. Uncertain cases stay uncertain rather than becoming automatic deletions.

Treat corpus findings as research context, not proof about this author or draft. Model-specific habits, whole-document distributions, and editorial preferences are different kinds of evidence. None justifies adding filler, inventing numbers, varying sentence length mechanically, or breaking a valid argument to resemble a reference corpus. For an explicit Chinese tone audit or rewrite, use [chinese-tone-audit.md](chinese-tone-audit.md) for the evidence and recheck contract.

## Gate A — Empty language and jargon

Replace abstract or inflated wording with the specific action, object, scope, or result.

Flag:

- filler openers and padding: “在当今……”“随着……不断发展”“值得注意的是”“从某种意义上说”;
- business jargon without a concrete meaning: “赋能”“重塑”“全链路”“闭环”“抓手”“生态”“范式”“协同创新”“降本增效”;
- AI vocabulary tells: “深入探讨”“精心打造”“量身定制”“无缝衔接”“充分体现”“彰显重要性”;
- paired adjectives that say little: “简单而强大”“优雅且稳健”“轻量但全面”;
- standalone intensifiers and hedges: “真正地”“本质上”“显著地”“无疑”“毋庸置疑”.
- colloquial or promotional narration in nonfiction: “说白了”“搞定”“神器”“炸裂”“秒杀”“一把梭”“翻车”“跑偏” when a precise standard-written verb, condition, failure, or result is available.

Do not mechanically delete every adverb or alter faithful prompts, dialogue, quotations, interview responses, or UI copy. Keep wording that changes a factual claim or belongs to a required source register; replace narrator-added colloquialism and emphasis with the exact action, state, or consequence.

## Gate B — Template structure

Prefer direct statements over familiar AI patterns:

- negation-reversal: “不是 X，而是 Y”“不只是 X，更是 Y”“问题不在 X，而在 Y”;
- throat-clearing: “下面我们来……”“让我们一起……”“本文将带你……”;
- pedagogical hand-holding: “我们先拆解一下”“不妨想象”“可以把它理解为……”;
- self-posed Q&A: “结果是什么？……”“最关键的一点？……”;
- meta-commentary: “接下来我会……”“前面已经提到……”“本文最后总结……”;
- narrator-centered framing: consecutive sentences or paragraphs opened with “我 / 我们 / 你 / 他 / 她 / 他们” when the subject is recoverable or a specific role, team, product, or system would be clearer;
- conversational technical narration: “这句话看起来像……”“说白了……”“你会发现……”“真正执行时却会……” when the phrasing simulates a chat but does not clarify the actor, mechanism, condition, or result;
- repeated sentence openings or three-item parallel lists that add rhythm but no distinction;
- listicle paragraphs disguised as prose.

Numbered headings, questions, colons, and genuine parallel lists are not defects merely because they occur. Evaluate their job: does the heading guide the reader, the question frame a real problem, the colon bind a useful label, or the list compare distinct items? Remove repeated announcement around a claim when it adds nothing; preserve the claim and its scope.

Rewrite to state the point, use a real transition, name the responsible role or system, or make the list explicit. Chinese exposition can omit a subject that is already clear. Use a direct imperative instead of “你可以……” in procedural writing. Keep a personal pronoun when it establishes verified experience, responsibility, viewpoint, or deliberate reader relationship; keep a contrast when the contrast itself is evidence-bearing.

Treat quoted prompts, dialogue, interview responses, UI messages, and other spoken artifacts as a separate register. Preserve their natural pronouns and wording when fidelity matters. Review the surrounding explanation more strictly: `打开三家供应商的网站……提交采购申请前先让我确认` can remain as a task prompt, while prose such as `这句话看起来像一个 prompt，真正执行时却会穿过整个浏览器系统` should name the mechanism directly, for example `该任务由完整的浏览器系统协同执行，链路如下`.

## Gate C — Agency, evidence, and certainty

Every material claim should have an actor, source, scope, or observable result.

Flag:

- passive claims with no owner: “系统被设计为……”“问题得到解决”;
- false agency: “数据告诉我们”“市场需要”“决策自然形成”“能力推动业务增长”;
- vague authority: “业内普遍认为”“研究表明”“用户反馈显示” without a named source or sample;
- vague importance: “意义重大”“影响深远”“这是关键一步” without the specific consequence;
- a demo, API response, model answer, or build being presented as proof of adoption, stability, scale, or business impact.

Rewrite with the responsible person or team, the actual observation, the comparison scope, and the current delivery state. Narrow the claim when evidence does not support the stronger version.

### Calibrate the answer before adding caveats

For prose that answers a reader's question, check the question's actual scope and the evidence before editing its certainty. Give a supported, ordinary answer at that scope. Add a qualification beside the claim only when it changes the answer, the reader's action, or a material risk. A simple known fact does not need a hypothetical edge case, a source-request ritual, or several layers of “可能 / 大概率 / 不一定 / 不能保证”. A genuinely uncertain fact needs the specific missing evidence or condition; do not hide uncertainty to sound decisive.

Watch for a **caveat cascade**: the answer starts, then “原则上 / 但实际上 / 从某种意义上 / 也不能排除 / 最后补充一句” keeps reopening it without changing the conclusion. Remove each qualification that leaves the reader's decision unchanged. If a condition matters, state it once and keep its scope clear. Compare the opening and ending for a contradiction introduced by late hedging, such as saying a result is confirmed and later that it cannot be established. When the reader asks for one action or fact, finish after supplying it; an unrequested second answer or repeated closing disclaimer is a defect unless it prevents a consequential misunderstanding.

For a product card or architecture diagram, name the user, the task and the benefit. For example, “Dispatchers compare open routes before assigning a driver” tells the reader more than a prototype name. Put a repository link or deployment caveat in a source note only if it changes a decision. Do not repeat it on every card.

For a management presentation, delete a slide if it only repeats the table of contents, asks the audience to wait for the next slide, or restates the previous slide's conclusion. Put the work, evidence and proposed next step on the slides where they belong. A full page of enlarged prose is a layout failure: shorten the claim or use a comparison, task flow or timeline that carries more information. Do not assign named owners in a proposal when staffing is left to the audience to decide.

**Bad case — 滥写限定条件.** A KR already specifies a controlled experiment for testing transfer and separately commits to releasing and rolling out the tool. The draft adds: “推广效果仍按另一项 KR 的口径验收，不以推广规模代替泛化证据。” Delete the added tail if it only restates another KR's ownership and a distinction the experiment already makes. End with the rollout commitment as written; keep an actual deadline such as “封版前完成”. If a condition changes whether the KR can be marked complete, state it once next to that deliverable. Do not invent an extra acceptance rule just to sound rigorous.

## Gate D — Rhythm and formatting

Check the document as a reader would see it:

- break metronomic paragraphs and vary sentence length;
- remove decorative em dashes, arrows, stars, and excessive bold labels from body prose;
- avoid making every section end with a slogan or one-line punchline;
- use a table or genuine list when repeated fields are being compared;
- keep headings, links, code blocks, quoted text, and required attribution unchanged unless the task explicitly includes them.

For Markdown, inspect formatting as a system rather than one marker at a time. Many individually defensible bold spans, em dashes, arrows, and blockquotes can combine into an over-produced page. Keep emphasis for stable labels and load-bearing distinctions; rewrite sentence-level emphasis that merely instructs the reader what to feel.

Do not optimize for a fixed paragraph length or ban a punctuation mark mechanically. The test is whether formatting carries information or merely signals emphasis.

## Gate E — Composition and tone

Review the whole piece for patterns that sentence-level edits cannot fix:

- grandiose stakes for a local change;
- invented concept labels that pretend to be established terms;
- fractal summaries that preview and repeat the same point at every level;
- one-point dilution, where several sections restate one thesis without adding evidence or a decision;
- dead metaphors repeated throughout the article;
- dismissive balance formulas such as “尽管存在挑战，但……” without engaging the challenge;
- signposted conclusions such as “综上所述”“最后总结一下”;
- internal editing or repository narration that the target reader does not need.

For spoken scripts, read only the lines the audience will hear. A character's question must reveal a real uncertainty or change the next action; remove questions whose only job is to cue the narrator's prepared answer. Put map precision, source limits, and production decisions in captions or research notes unless the listener needs a specific qualification to understand the event. For weekly and monthly reports, test each sentence against the reader's decision: result, measured evidence, change from baseline, cause, risk, or next action. Keep a qualification once at the claim it bounds; delete a second explanation of the same boundary.

Also inventory metaphor families across the whole document. Product-owned names such as a branded UI label may stay, but narrator-added metaphors should not shift repeatedly among magic, mining, finance, medicine, combat, and manufacturing unless each one explains a distinct mechanism. Prefer one useful framing and plain engineering language elsewhere. Distinguish a metaphor that misstates a mechanism from one whose appeal is a matter of taste: explain the factual mismatch in the former; preserve author-approved voice or leave an optional suggestion in the latter. A model's confidence is not evidence of the author's intended meaning.

Keep one useful metaphor or framing when it clarifies a mechanism. Remove or define invented labels. End with the next decision, observable milestone, operating boundary, or implication rather than a generic uplift.

## Gate F — First-pass comprehension

For an architecture label, read the row heading as a question and the card as its answer. Under “Which service owns this?”, name the service's job and its input or output. Under “Where does the user start?”, name the user and task. Remove audit commentary that answers a different question. Do not replace it with an unsupported claim that the service is live.

**Synthetic before/after:** Under *Application services*, “Desktop prototype; seeing the screen does not prove that data is connected” gives no responsibility. If the design documents support it, write “Desktop client: lets dispatchers sort incoming requests and prepare the shift report.” If the missing feed changes what the reader can do, keep the precise limit once: “The preview uses sample requests.” To check the edit, cover the product name and read the remaining copy: could the reader identify its job, and is a consequential restriction still visible where it matters?

Read difficult passages from left to right once. Mark the point where the reader must revise an earlier interpretation or keep an unresolved relationship in memory; repair that point before trimming words. Use context and the intended reader, not a banned-word list or a fixed sentence-length threshold.

| Reading obstacle | Editorial action |
| --- | --- |
| An abstract or inanimate subject is given intention, emotion, or an unexpected action | State the actual requirement, event, or responsible actor. Keep a metaphor when its meaning is immediately recoverable and it serves the requested voice. |
| A subject and its main verb, or a verb and its object, are separated by several qualifications | Bring the core relationship together. Move supporting detail to an adjacent sentence or a clearly attached clause; preserve each condition and its scope. |
| Stacked nouns or an unfamiliar compressed label hide how concepts relate | Keep established domain terms; unpack narrator-invented compounds into actors, actions, objects, and explicit relationships. Define an unfamiliar necessary term on first use. |
| Several names appear to refer to one concept, forcing repeated equivalence guesses | Verify the referent and return unnecessary aliases to its source name. Repeating a precise term is preferable to decorative synonym rotation; preserve names that encode different roles, states, or abstraction levels. |
| A missing connector, referent, or clause boundary creates a plausible wrong reading | Restore the minimum cue that disambiguates the relationship: an antecedent, punctuation, a relative-clause marker, or a justified condition/contrast connector. Add a causal connector only when the evidence establishes causality. |
| A shorter rewrite removes the cues needed to reconstruct the meaning | Spend words on the relationship and remove duplication elsewhere. Respect requested limits without dropping a condition, exception, uncertainty, ownership boundary, or required technical detail. |

An inanimate subject is not an error by itself: “缓存拒绝了过期请求” describes an implemented operation; “延迟增加了” describes a measurable state. Preserve those meanings. Passive voice may also be appropriate when the actor is unknown or irrelevant. Review comprehension, not grammatical category membership.

After editing, compare the propositions before and after: who did what, to which object, under which conditions, with what certainty and result? Then read the surrounding paragraph once and check that its referents and logical relationships remain clear. Passing means the marked obstacle is resolved or deliberately retained for a concrete genre or voice reason; marker counts and AI-detector scores are not acceptance evidence.

Round-trip translation can suggest an alternative paraphrase for a stubborn sentence, but is optional and never the accepted text automatically. Compare it against the protected facts, scope, terminology, and voice; translation can change all of them. Use only an available authorized tool and material permitted for that service. Ordinary editorial review needs no translation service.

### Acceptance cases

These are synthetic examples for applying the gate, not quotations or automatic replacement rules.

| Input | Expected editorial decision |
| --- | --- |
| “流程渴望更完整的证据。” | If the source establishes a submission requirement, write “流程要求提交完整证据。” Otherwise identify the real requirement before rewriting. |
| “本轮只评审了在隔离环境完成构建但尚未进行真实订单验收的版本。” | Write “本轮评审的版本已在隔离环境完成构建，但尚未进行真实订单验收。其他版本不在本轮评审范围内。” Keep the limited review scope and incomplete acceptance state. |
| “The report the analyst said the committee requested was delayed.” | Write “The report was delayed. The analyst said that the committee requested it.” Keep the attribution rather than asserting the request as an independently verified fact. |
| “上线完成，投诉下降。” | Keep the observations separate or clarify timing. Add “因此” only if there is evidence that the release caused the decline. |
| “缓存拒绝了过期请求。” / “模型预测下一个词。” | Retain the technical actions when supported by the implementation; do not replace every inanimate subject with a human actor. |
| A clear metaphor in a requested speech or an exact quotation | Preserve the voice or quotation; explain only if the intended audience would otherwise misread it. |

## Quick checks

Before delivery, ask:

- Can the first section be understood without a long preface?
- Does each section add a new fact, mechanism, comparison, decision, or boundary?
- If this sentence disappears, does the reader lose a distinct fact, judgment, or action? If not, remove it; if it is a required qualification, attach it once to the claim it limits.
- Can every broad claim be tied to a person, source, sample, date, or observed result?
- Does the piece answer its stated question at the right scope before adding qualifications, and does each retained qualification change the answer or decision?
- Do the opening and ending express the same level of certainty, without a late caveat undoing the claim?
- Are shipped, tested, gray, planned, and stable states kept separate?
- Did any “不是……而是……” or self-posed question survive only because it is genuinely necessary?
- Does each retained `我 / 我们 / 你 / 他 / 她 / 他们` establish experience, ownership, viewpoint, instruction, quotation fidelity, or a clear antecedent?
- Is conversational wording confined to a genre, voice, prompt, dialogue, quotation, or UI context that actually benefits from it?
- Is every non-fiction explanatory sentence rigorous, accurate, plain, and free of narrator-added colloquialism, vague claims, and promotional inflation?
- Did any paragraph become more abstract after editing?
- Can the reader resolve each difficult passage without guessing the clause structure, holding avoidable unfinished relationships, or losing information removed for brevity?
- Are private names, domains, identifiers, unpublished metrics, and internal process details appropriate for the target audience?
- Is the final paragraph a useful implication or next step rather than a slogan?

## Result

Classify the pass internally:

- `clean`: no repeated deslop pattern worth editing;
- `light`: a few local wording or structure fixes;
- `moderate`: several paragraphs or one section rewritten;
- `heavy`: the piece required a structural rewrite while preserving its facts and purpose.

Do not append this classification to the delivered prose unless the user asks for an editorial audit or the result blocks delivery. Do not invent a numeric “AI score”. The gate is passed when the identified patterns are resolved or intentionally retained with a documented reason.
