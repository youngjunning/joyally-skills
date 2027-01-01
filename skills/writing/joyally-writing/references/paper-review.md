# Critical reading, revision and submission checks

Use only the sections needed for the requested outcome. Follow [research writing](research-writing.md) for claim checks. Keep the author's manuscript, working review and proposed changes separate. Treat unpublished papers, reviews, data, correspondence and supplemental files as confidential. Check the applicable reviewer and venue policies before processing another author's confidential submission. Do not send private material to external search, checking, compilation or submission services without specific authority and applicable permission.

## Review the argument first

For an author's own draft, identify a simulated critique as such. Give the strongest fair reading of the contribution in one sentence. Try to refute that reading. Prioritize what could change the paper's conclusion or suitability over polishing.

| Test | What to look for | Smallest useful repair |
| --- | --- | --- |
| Prior work | A predecessor already achieves the promised result | Credit it and isolate the incremental finding or narrow the novelty claim |
| Comparison | The control receives less information, time or tuning | Match conditions, add a stronger comparator or bound the conclusion |
| Dependence | The metric rewards the very property used to construct the example | Use an independent outcome, a negative case or a sensitivity analysis |
| Robustness | A plausible alternative definition reverses the headline finding | State where the reversal occurs and how it changes the interpretation |
| Generalization | Evidence from one model, cohort or benchmark is used to claim broad adoption or causal benefit | Give the strongest supported scope and the missing field test |
| Traceability | The report, code, table and protocol describe different analyses | Locate the discrepancy, distinguish planned and exploratory work and recheck dependent claims |

For each material finding give location, evidence, affected inference, concrete remedy and how to verify the repair. Distinguish a defect requiring new evidence from one fixed by narrower writing. Explain residual risk after repair. When access is limited to an abstract, restrict findings accordingly. An audit stops at the findings unless the author also requests changes. Avoid invented reviewer identities, scores, probabilities of acceptance and claims of independent review.

## Revise or answer reviewers

Preserve the submitted version and frozen inputs. For a substantial new round keep a separate version and a short change record if the project supports it. Reconcile overlapping requests and note conflicts with editor instructions. Do not silently redefine an outcome, rewrite a prior protocol, or present a plan as completed work.

For each comment, identify the concern, answer it directly, describe what changed and point to the verified section, table or final line range. State remaining limitations. If you disagree, explain with evidence and address the ambiguity that led to the concern. If a requested study is infeasible, say which claim was narrowed or what remains open. Do not claim a change before verifying it in the revised file. Check every subquestion against the final draft and the response length limit.

Example with hypothetical inputs. The reviewer asks whether a controller reduced tail latency. Only medians were recorded. A defensible reply after checking the edit is “We measured median latency only. We removed the claim about the tail from the abstract and now identify the median in Table 2.” If the text has not changed, propose the edit separately.

## Choose or change a venue

For a recommendation, compare the actual contribution and evidence maturity with the intended audience, track, article type and recent accepted examples. Separate archival papers, posters, workshops and presentations. Use the author's background to identify available evidence and practical constraints. Never infer acceptance from affiliation or fabricate acceptance rates.

Check the current official call for the **specific year, track and phase**, the publisher policy and template. Record the URLs and date checked in working notes. Verify deadlines with time zones, length and exclusions, anonymity, dual submission and preprint policy, ethics, disclosures, artifact requirements and presentation obligations when relevant. If only a prior edition exists, mark its rules provisional. If requirements conflict, state the unresolved point and avoid claiming compliance. Without a confirmed target use a portable draft and separate assumptions. When changing venues, re-evaluate the contribution and constraints before reformatting.

## Check the actual files

- Use the project's trusted local build path when authorized. Preserve source, bibliography, figures and versioned evidence. Avoid executing unfamiliar manuscript code or enabling shell escape on untrusted sources. No upload is implicit in a request to compile or review.
- For LaTeX, resolve references and bibliography with the project's toolchain. Inspect the final log for missing citations, duplicate labels, missing glyphs, unresolved references and overflow. Read the rendered pages, including figure labels, table breaks, equations, captions, reading order and supplements. Verify counted pages and excluded matter against the applicable rules. Never shrink margins or fonts to evade a limit.
- For anonymous review check author blocks, acknowledgments, self-citation wording, headers, filenames, PDF metadata, links, archive paths, embedded identifiers and supplemental material. Keep required attribution and disclosures. Use the venue's anonymous procedure and keep the identified author copy separate.
- For computational claims, distinguish inspecting supplied output, rerunning supplied code, recomputing from data and independent replication. Report what actually ran, on which inputs and version, and which checks remain. Compare produced files with reported tables. A passing build or matching checksum cannot validate the scientific inference.
- Verify contributor roles and actual assistance in research design, code, data analysis, figures, drafting, translation and editing. Preserve known AI involvement accurately. Check the venue's current disclosure placement and content. Never invent consent, ethics approval, funding, authorship, tool versions or human sign-off. Leave authorship decisions and the final submission decision to accountable humans.

Return the requested artifact in its actual state. Distinguish a draft, a checked local package, an author-approved version and a submission with a receipt. Keep unverified requirements visible to the author without inserting process notes into the paper.
