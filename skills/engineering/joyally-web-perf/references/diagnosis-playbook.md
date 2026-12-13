# Diagnosis playbook

## Load and LCP

Split the path into server wait, transfer, discovery, scheduling, render delay and final paint. Identify the LCP element and its request before proposing image compression, preload, priority hints, server work or rendering changes.

Counter-tests:

- High TTFB disappears on a static control route: investigate application/origin work, not the network globally.
- The LCP resource is already early, cached and high priority: preload or cache advice lacks a premise.
- Transfer ends early but LCP is late: investigate main-thread/render delay rather than bytes alone.
- A text LCP has no resource request: image-only advice is irrelevant.

## Interaction and INP

Use a trace or event timing to split input delay, handler duration and presentation delay. Attribute long work to the responsible task, script, render, layout or framework update. Test the real interaction; Total Blocking Time from a navigation is only a lab proxy and is not INP.

Counter-tests:

- Removing network latency does not change the interaction: the bottleneck is local work or rendering.
- Handler time is small but presentation is late: inspect style/layout/paint and queued work.
- One slow interaction is not representative of field p75: fix the path if important, but do not call it a site-wide INP regression.

## JavaScript and main thread

Separate transfer, parse/compile, execution, hydration and application work. Bundle size is a budget signal, not proof that bytes are on the critical path. Use coverage, call trees, long tasks/frames and route ownership to find removable or deferrable work.

Counter-tests:

- The suspected chunk loads after the measured milestone: it cannot explain that milestone.
- A smaller bundle does not reduce main-thread or user-visible latency: the changed bytes were not the bottleneck.
- Third-party removal fixes the trace: keep ownership with the integration and define its product tradeoff.

## Network and caching

Inspect request start time, priority, protocol, cache status, compression, redirects, dependency chains and server timing. Avoid request-count heuristics without protocol and critical-path context; HTTP/2 or HTTP/3 multiplexing changes the cost model.

Counter-tests:

- `transferSize === 0` with a non-zero decoded size is consistent with a cache hit.
- The connection is already reused and multiplexed: preconnect/domain-sharding advice may add cost.
- A request is large but outside the critical flow: optimize it only for an explicit byte/data budget.

## Rendering and DOM

Use trace events to find style recalculation, layout, paint, compositing and raster cost. Large DOM size alone is not a diagnosis. Tie it to invalidation scope, layout duration, memory retention or interaction latency.

For keep-alive SPAs, compare fresh runs with aged state. Hidden subtrees can increase DOM and serialized HTML without increasing first-load payload.

## Memory and long sessions

Plot memory against workload count and idle time. A bounded staircase that plateaus after all views are mounted differs from continued idle growth. Process RSS, system footprint, JavaScript heap, DOM nodes and native allocations answer different questions.

Escalate from “growth observed” to “likely leak” only when a repeatable workload produces retained growth after settle/GC and allocation or retaining-path evidence identifies objects or native resources that should have died. Record browser/version because memory APIs and process architecture vary.

## Ownership and recommendation format

Classify each supported finding:

- site/application code;
- origin/backend;
- CDN/network policy;
- third-party integration;
- browser/runtime;
- measurement setup.

For each recommendation, provide evidence, counter-test, expected metric, owner, risk, validation run and rollback signal. If ownership or expected movement is unknown, keep it as an investigation, not a fix promise.
