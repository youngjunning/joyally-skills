# Continuous-page PDF acceptance

Use when the user asks for an “不分页 PDF”, “连续长页 PDF”, or “single-page continuous PDF”. The artifact must contain exactly one physical PDF page whose height grows with the content. If the user explicitly means ordinary pages without manual breaks, follow that request instead.

Keep a readable publication width. Grow the page before reducing margins, body size, leading, paragraph spacing, table padding, or code padding. For Chinese prose, roughly 30–45 Han characters per line and leading around 1.55–1.85 times body size are starting points, not quotas. Keep a requested cover or title inside the same page. Preserve selectable text, links, tables, code blocks, and CJK fonts when present.

Verify page count with `pdfinfo`, `pypdf`, or an equivalent parser and require `1`. Extract beginning, middle, and end text. Render the complete page and inspect top, middle, bottom, and a dense section at normal reading zoom for clipping, overlap, missing content, and cramped scaling. Respect the renderer's safe page-dimension limit; if the content exceeds it, report the constraint rather than silently paginating or claiming success.
