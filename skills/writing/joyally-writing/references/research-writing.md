# Research writing

Use for a scholarly contribution, including an early idea, study protocol, thesis chapter, literature synthesis or manuscript. Work in the requested language and keep the author's terminology. A popular explanation of a paper follows [Blog writing](blog-writing.md). For a critique, rebuttal or venue conversion, start with [review and submission checks](paper-review.md) and consult the relevant sections here. For a small edit, go straight to the passage, its evidence and the meaning check.

## Find the paper the evidence can support

Recover the research question from the author's materials. What does the intended reader assume today? In what case would that assumption lead to a different prediction, decision or explanation? Identify the strongest plausible alternative account. Write a provisional answer in one sentence and a concrete observation that could weaken it. This is a working test, not a stock opening.

If the user has an idea and no results, develop the motivation, competing explanations, method, falsifiable predictions and evaluation plan. A worked example can show how a method operates. Mark invented inputs explicitly. Use future or conditional language for unperformed work. A missing study need not prevent delivering the supported sections.

Choose a contribution and the evidence it needs.

| Contribution | Decisive question | Evidence boundary |
| --- | --- | --- |
| Concept, position or design proposal | What existing practice would change, and under what condition? | Show a concrete contrast and a way to test it. Adoption and benefit need their own evidence. |
| Theory or algorithm | Which assumptions and quantifiers make the result hold? | Separate definitions, assumptions, proof obligations and conjectures. Trace the smallest difficult case and a failed assumption. Finite enumeration establishes only its domain. |
| System or empirical study | What changed relative to a credible alternative under comparable conditions? | Match inputs, budgets and tuning. Report resource costs, variation, negative cases and what remains confounded. |
| Qualitative or field work | Whose perspective and what selection produced the account? | Explain recruitment, context, analysis and dissenting cases. Respect consent and protect identities. Do not infer population prevalence from examples. |
| Literature synthesis | Which tensions or gaps emerge when studies are made comparable? | Compare definitions, populations, methods and outcomes. Record selection and exclusions. Use “systematic” only if the actual search and screening justify it. |

Use the actual discipline's reporting standard where relevant. Avoid forcing an empirical template onto a proof or position paper.

## Locate the closest challenge

Search the problem, mechanism and outcome separately, including older names and adjacent disciplines. Follow references backward and citations forward where possible. Look for work that would defeat the proposed novelty and work that reports an opposite result. Use public topic terms. Keep unpublished passages and private identifiers out of queries.

For a substantive novelty claim, compare the strongest predecessor on **same problem, same mechanism, assumptions, observable difference, remaining limitation**. Ask what would still be new if that paper were fully credited. A new label, application example or different dataset alone rarely settles this question. If the mechanism is already known, consider whether the evidence supports a boundary case, replication, synthesis or smaller contribution. State search limits honestly.

For a review, organize paragraphs by disputed question. Explain agreement first, then why apparently conflicting evidence might differ. Keep a trace of databases, dates, query terms, eligibility, duplicates, screening and appraisal when those steps are part of the requested method. Report only steps actually performed. Distinguish a preprint from its published version and avoid counting them as independent studies.

## Tie claims to evidence

Use existing notes or a compact working table for consequential claims. A sentence-level edit may need just one comparison. Keep working notes out of the manuscript unless requested.

| Claim and location | Exact support | Limit or rival explanation | Action |
| --- | --- | --- | --- |
| Abstract claims lower latency | Matched replay, table 2, median 80 to 60 ms for 12 traces | Tail latency and production loads unmeasured | Report the median and setting |
| Discussion attributes the change to caching | Both cache and batching changed | No cache-only contrast | Attribute to combined configuration or propose an ablation |

These are illustrative inputs. Replace them with the author's records. Separate what was observed, calculated, assumed, inferred and proposed. If wording changes, check the new proposition against the source again.

**Two citation checks** First resolve the exact work and version via its publisher, repository, DOI record or other primary record. Verify authors, title, year, venue, identifier, corrections and version. Then locate the passage, theorem, figure or table supporting the actual sentence, including scope and polarity. A valid DOI settles neither agreement nor strength. Use abstract-only evidence only for statements explicit in that abstract. If a reference is inaccessible, search an authorized version or narrow the statement. Leave a specific query in author notes when unresolved. Never complete a plausible citation from memory. Check that citations remain attached to the right clause after merging or translating sentences.

**Numerical checks** Trace central numbers from raw record through filters, unit of analysis, denominator and aggregation to table, caption, abstract and conclusion. Recompute when inputs permit. If they disagree, locate the earliest discrepancy and preserve conflicting values for review. Distinguish missing from zero, absolute from relative change, and repeated runs from independent samples. State what uncertainty measures represent. Exhaustive counts on a constructed set do not by themselves estimate field probabilities. Preserve the date and contents of any prior protocol. Identify exploratory choices, omitted checks and changed outcomes. A local timestamp or checksum alone cannot establish public preregistration.

## Draft in the order that resolves uncertainty

Start with the hardest unsupported link. In empirical work, drafting a result and its caption first often exposes missing controls. In theory, start with the exact statement and proof dependencies. In a short idea paper, try the smallest example in which two plausible explanations disagree. Choose the reading order separately.

- **Title and abstract** Name the phenomenon and the distinguishing contribution. Give enough setting to interpret the decisive result. Include comparator and magnitude where warranted. End with the implication the evidence earns. A protocol promises a test. A completed paper answers it. Write the final abstract against the finished results.
- **Introduction** Put the reader inside a consequential case, give the best existing answer, then show exactly where it falls short. Explain the idea that resolves the difficulty. Make each promised contribution point to a later demonstration. Remove generic scene-setting.
- **Related work** Group by competing explanation or technique. Give the nearest work its strongest fair account before distinguishing the contribution. Place enough of that comparison early for readers to understand the gap.
- **Method** Explain a design choice at the moment the reader needs it. Carry one example from input through decision to output. Give enough detail to reconstruct the comparison, including exclusions, assumptions, versions, boundary conditions and relevant ethics.
- **Results** Pose a question, report the observation with its reference point, then say what it resolves. Make captions self-contained with units, sample, symbols, aggregation and uncertainty. Explain the important pattern in prose instead of reading every cell aloud.
- **Discussion and conclusion** Separate interpretation from observation. Tie each serious threat to a specific inference, likely direction if known, and the comparison that would resolve it. Close on the changed understanding or decision. Keep unsupported future benefit in future work.

For example, given the illustrative table above, replace “Our novel cache substantially accelerates production requests” with “Across 12 replay traces, median latency fell from 80 to 60 ms with caching and batching enabled.” If the question is which component mattered, explain why that comparison cannot isolate it.

## Revise without changing the science

Read the draft backward from each conclusion to its evidence, then forward from the introduction's promises. Check title, abstract, figures and conclusion as a standalone reading path. Cut repeated setup before cutting the comparator, exceptions or a necessary definition. Preserve precise repeated technical terms when synonyms suggest different constructs. Prefer verbs that identify who measured, proved or proposed what. Keep uncertainty at the claim it qualifies.

For editing or translation compare source, revision and evidence side by side. Recheck quantifiers, negation, time, conditions, direction, unit, reference group, statistical meaning, causal force, citation scope and attribution. “No detectable difference” does not establish equivalence. “在所测配置中” must survive as a finite scope in English. Do not translate an unverified author or venue name into an invented official form. Flag a substantive correction separately when authorized only to polish.

For full drafts finish with [critical reading and artifact checks](paper-review.md). For a requested excerpt return just the excerpt and any essential unresolved issue within the requested format.
