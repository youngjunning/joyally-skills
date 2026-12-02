# Third-party components

Joyally Charts owns the public interactive-diagram capability and bundles the following upstream runtime. Ordinary user-facing documentation uses the Joyally Charts capability name; upstream identity remains visible here and in the retained legal and provenance files.

1. Archify: https://github.com/tt-a1i/archify, Apache-2.0 (current upstream runtime; historical MIT portions retain `LICENSE-MIT`), copyright 2026 tt-a1i (Archify), copyright 2025 Cocoon AI. Runtime provenance, version, notices and additional asset terms are retained in `runtime/diagram/UPSTREAM.json`, `LICENSE`, `LICENSE-MIT`, `NOTICE` and `THIRD_PARTY_NOTICES.md`.

Local modification: `runtime/diagram/assets/template.html` and `runtime/diagram/explainer/reader.css` use Joyally semantic colors for all viewer and reader styles, both themes, chrome and print. The distributed palette contract is bundled at `runtime/diagram/assets/joyally-diagram.tokens.json`, so the runtime remains verifiable when installed alone. The repository additionally checks that snapshot against the optional Joyally Design source in `../joyally-design/assets/joyally-design.tokens.json`; the upstream renderer geometry and licenses are retained. See `runtime/diagram/UPSTREAM.json` for provenance and validation.
