# Blog writing

For scholarly articles or academic abstracts use [research writing](research-writing.md). Use Blog mode for a persistent, reader-facing single piece: a blog post, technical article, ATA, tutorial, opinion essay, project introduction, product article, or public long-form post. Use [book-writing.md](book-writing.md) instead when the work has a book contract, chapter system, or cross-chapter continuity.

For a local edit, apply only the relevant article guidance. Keep release checks for full publication work. Choose the destination format in [the writing entrypoint](../SKILL.md) when adapting a source into a different deliverable.

## Blog contract

Before drafting, establish:

- the intended reader and what they should understand, decide, or do;
- the central judgment or useful outcome;
- the publication surface, expected length, format, frontmatter, and asset constraints;
- when the publication surface displays a character count or reading time, its actual counting and rounding algorithm; use that rendered metric to translate a requested reading-time limit into a length budget and verify the finished article, rather than substituting file bytes, raw Markdown length, or a generic words-per-minute estimate;
- the available facts, firsthand evidence, code, screenshots, measurements, and sources;
- the author position and selected voice profile;
- whether the task ends at a draft, repository change, build, or publication.

If a missing choice does not materially alter the result, make a reasonable assumption and proceed. Keep editorial workflow out of reader-facing prose unless it changes what the reader must know.

Keep writing and image-generation tools out of the article's prose. Do not append skill credits, tool-use disclosures, repository links, or requests for GitHub Stars unless the author or destination explicitly requires them. When a publication needs an author, canonical link, or reuse notice, maintain it in the site's article footer rather than repeating it in Markdown. Make the site's “copy Markdown” action append that notice to the copied text. Follow the publication's actual rights and attribution terms; do not assign a blanket open license to third-party or historically restricted material.

For Blog-mode articles, use a default ceiling of 40 minutes of estimated reading time unless the user specifies another limit. Apply the target publication's actual counting and rounding algorithm when available; otherwise state the estimation assumptions. Report the resulting length ceiling as a consequence of that algorithm: a reading-time limit is also an indirect character or word-count limit. Do not add a second, unrelated fixed word-count cap. When the user explicitly wants no length limit, do not enforce the 40-minute default.

For a full article draft or publication review, run the mandatory [publication-value gate](publication-value.md). A polished article is not useful merely because its statements are correct: it must contribute a defensible judgment, evidence-bearing process, reusable mechanism, verified result, or clearly bounded lesson that the intended reader can take away.

### ATA Markdown title convention

For an ATA article stored as `<article title>.md`, treat the filename (without the `.md` suffix) as the article title. Start the file body with the opening paragraph or other first body content; do not add a duplicate `# <article title>` heading inside the file. Preserve or add an H1 only when the target ATA surface or repository explicitly requires one.

### ATA image publication

For an internal ATA under an approved work workspace, local cover and inline image references are intermediate authoring inputs, not a finished delivery state. After visual QA, automatically use the available `publish-internal-ata-assets` Skill to upload every local image reference, atomically replace the Markdown links with immutable CDN URLs, and perform HTTP readback of each uploaded object. Keep the local source assets and generation metadata. If the publisher, credentials, or HTTP verification is unavailable, report the ATA image delivery as blocked; do not describe local files or upload responses alone as a completed ATA handoff.

### ATA headline packaging

When the user asks to select topics, write, revise, audit or reverse-engineer an article specifically for the `ATA 头条` module, load [ata-headline.md](ata-headline.md). Apply its AI-and-business topic assessment before the headline-semantic and promise-parity gates, without extending these preferences to the separate `推荐`、`最新` or `最热` feeds or to other publications. Treat inferred selection signals as time-bound hypotheses rather than facts about ATA's internal algorithm.

## Article shapes

Choose the smallest shape that earns the article's conclusion.

### Technical analysis

Start from a real engineering problem or observed constraint, state the judgment early, explain the mechanism and evidence, then close with boundaries, tradeoffs, and a decision framework.

### Practice-led engineering explainer

Start from something the author actually built, configured, compared, broke, repaired, or changed their mind about. Extract the decision criteria hidden inside that experience before widening to a product category, architecture or industry trend. Pair each abstraction with an artifact or failure detail, separate firsthand observation from external evidence, and end with selective adoption guidance rather than asking the reader to copy the author's setup wholesale.

For a tool or product comparison, define what “good” means before listing candidates. Explain why rejected alternatives failed the stated criteria, provide a usable configuration or next step for the chosen path, and name the reader or scenario for which another option would still be better.

### Evidence-led product or system analysis

When one article mixes live product observation, a reproduced task, an illustrative scenario, and proposed design, classify each material claim before drafting. Keep these evidence roles distinct in prose, captions, diagrams, and conclusions:

- **Observed** directly visible in the cited page, screenshot, log, code, or response. State the account, version, date, task, or environment when it affects scope.
- **Reproduced** observed during a deliberately executed example. Say what was exercised and which result was not inspected or could not be verified.
- **Illustrative** a fictional task, comic scene, mockup, sample datum, or simplified sequence used to explain an idea. It may clarify a mechanism but cannot prove product behavior.
- **Inferred or proposed** an explanation, architecture, or recommendation derived from the evidence. Name the inference or proposal instead of attributing it to the observed product.

For multi-stage systems, write the result as an evidence chain rather than a single success label. Identify the relevant stages—such as tool return, runtime state, source-system feedback, screenshot review, downstream writeback, notification, or production acceptance—and claim only the furthest stage independently verified. A screenshot can support a visible-state claim without proving the underlying transaction; an internal success code can support control flow without proving the external outcome. When later evidence contradicts the initial framing, revise the claim and preserve the narrower boundary rather than adding prose that tries to reconcile incompatible versions.

### Tutorial or how-to

State the end state and prerequisites, provide a reproducible path, explain only the mechanisms needed to make correct decisions, include verification and failure recovery, and separate version-specific behavior from durable principles.

### Comic article

Use [comic-articles.md](comic-articles.md) when scenes, recurring characters, and dialogue explain a mechanism or practical task. Keep the complete article and factual argument readable alongside the comic. Give verified claims, approved dialogue, and scene purpose to Joyally Design for storyboard presentation, panel system, composition, lettering layout, and design acceptance; give the approved design brief to Joyally Image for character identity, pixel art, generation or repair, export, and technical image QA. This is a Blog article shape, not Book production or an image-only deliverable.

### Product or project introduction

Show the current user, visible product surface, representative task, and observable result before project history or architecture. Use the product-facing reality gate below.

For an annual review or multi-project portfolio, open with the business constraint and the small number of operating goals that connect the work. Select representative initiatives along a meaningful progression such as simple to complex, narrow to broad, or experiment to scaled operation. For each initiative, preserve the same proof loop: **why this problem -> constraints and options -> decision -> delivered capability -> scoped result -> remaining boundary**. Use the overview as a navigation hub and link detailed articles instead of compressing every implementation into one piece.

### Opinion or personal essay

Anchor the piece in an observed scene, decision, friction, failed approach, or changed judgment. Let the conclusion emerge from concrete experience and reasoning instead of generic significance claims.

## Product-facing reality gate

Apply this gate when the title or assignment promises to explain what a product is, what it looks like, how it works, or what it does for a user. Do not force it onto a history, architecture, ADR, or personal essay whose stated promise is different.

- Answer the product promise before giving the full history or conceptual model. In the opening, identify the current user, the visible product surface, and the first useful action they can take.
- Walk through one representative task from the user's action to the observable result. Introduce architecture and terminology only when they explain something the reader has already seen in that walkthrough.
- Verify current UI and behavior from actual screenshots, running product state, source, or maintained product documentation. Keep shipped, gray, disabled, planned, and illustrative states distinct. Label a concept image or mockup instead of presenting it as the live interface.
- If the reader still cannot picture the product or explain one normal use after the first section, treat the structure as concept-first and rebuild it.
- Split the piece when product introduction, project history, architecture, and personal reflection compete for the same opening. Keep the product article focused on surface, workflow, control, and current evidence; move the longer origin story or reflection into a companion article and link the two.
- After a split, retitle each piece to match its remaining promise.

Human voice comes from observed scenes, decisions, friction, failed approaches, and changed judgment. Adding first person, colloquial particles, or emotional adjectives to an abstract structure does not make it human. In Chinese exposition, reduce recoverable `我 / 我们 / 你 / 他 / 她 / 他们` and name the exact role or system when ownership matters. Keep natural pronouns inside prompts, dialogue, quotations, and UI copy; make the surrounding explanation more precise rather than equally conversational.

## Evidence and publication checks

- For Chinese-language articles, search for an official Chinese version of each useful primary source first and cite that version when its relevant content is complete and current. If the Chinese page is absent, incomplete, or behind the original, verify the claim against the current primary source and cite that source. Keep version-specific wording and normative details aligned with the original specification or documentation; a translation alone does not establish that a technical claim is current.
- Verify load-bearing product, technical, historical, and quantitative claims from current sources or label them as inference.
- When the user chooses a named external frame, rank system, game ladder, historical periodization, or other recognizable taxonomy, treat its labels, order, and mapping as part of the assignment. Verify the taxonomy, state the single dimension being mapped, use the mapping consistently, and name where the analogy stops. Do not silently replace it with generic numbering or let the borrowed frame supply technical evidence.
- For implementation-based technical articles, link load-bearing explanations to the current code, configuration, schema, measurement, or maintained documentation that actually supports them. Prefer stable revision links when readers outside the working tree need reproducibility; a repository homepage or product overview is not evidence for a path-level mechanism.
- Keep shipped, tested, committed, pushed, deployed, and publicly available states distinct.
- For technical claims that may drift, record the version or verification date.
- Treat copied code, screenshots, diagrams, quotations, and third-party prose according to their licenses and permissions. A link or attribution does not replace permission.
- Remove private names, credentials, internal domains, account identifiers, unpublished metrics, and repository-only details from public prose unless explicitly approved.
- Validate frontmatter, links, assets, code blocks, and the rendered artifact when the publication system provides checks.
- For a Markdown source, run `python3 scripts/check_markdown_emphasis.py <article.md>` before acceptance. Keep sentence punctuation outside the closing strong delimiter: write `**结论**。下一句`, not `**结论。**下一句`. The latter can leave literal `**` visible when CommonMark applies delimiter-flanking rules. A clean source scan does not replace rendering the actual publication surface.
- Apply [article-cover.md](article-cover.md): every persistent article needs one explicit cover, and explanatory diagrams remain inline figures rather than cover substitutes.

### Local Markdown asset gate

When an article links local images, diagrams, downloads, or other files:

1. resolve each relative link from the article's final directory, not from the repository root or its previous location;
2. verify every target exists, is a regular readable file, and matches the expected file type;
3. check file permissions when previews, builders, or uploaders may run in another process or account; an asset readable only by its owner can still appear broken;
4. render or preview the final article when that path is available, and distinguish a stale preview from a broken current file;
5. repeat the check after any document or asset move, even when the literal relative link did not change.

Text inspection proves only that a link is present. Filesystem resolution proves the target is reachable from the source file. A successful render or publication smoke test is the evidence that the reader-facing path works.

## Blog delivery record

At handoff, state:

- article type, reader, and central judgment;
- facts verified and claims intentionally qualified;
- selected voice profile and whether the author's original voice was preserved;
- structural, logic, and AI-flavor changes;
- artifact path and actual publication state;
- unresolved facts, assets, permissions, or author decisions.
