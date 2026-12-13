# Measurement protocol

## Choose evidence by question

| Question | Primary evidence | Supporting evidence | Invalid shortcut |
| --- | --- | --- | --- |
| Are real users healthy? | Field p75 LCP, INP, CLS by segment | RUM attribution, CrUX/PageSpeed Insights | One local Lighthouse run |
| Why is first load slow? | Repeated clean navigations plus trace/waterfall | Navigation/paint timing, coverage, server timing | An aged tab |
| Why is an action laggy? | Replayed user-flow trace around the interaction | INP/event timing, long tasks/frames, React/app marks | Navigation timing |
| Is this a regression? | Compatible baseline and candidate runs | Build diff and trace attribution | Comparing different devices or cache states |
| Is this a leak? | Memory time series plus retained/allocation evidence | DOM/listener/worker counts, process footprint | One heap or RSS number |

Field and lab data answer different questions. Field Core Web Vitals are evaluated at p75 and should be segmented by mobile/desktop; lab runs help reproduce and attribute a problem. Keep their values and provenance separate.

## Experiment card

Record this before measurement:

```yaml
target: https://example.com/route
mode: navigation | user-flow | long-session | release-gate
task: what the user is trying to complete
build: immutable revision or deployed version
browser: product and version
device: hardware or emulation profile
viewport: width x height and DPR
network: native or named throttling profile
cpu: native or slowdown multiplier
cache: cold | warm
auth: anonymous | named non-sensitive test state
service_worker: controlled | uncontrolled | cleared-before-run
extensions: disabled | fixed set
start_state: reproducible page and data state
repetitions: 5
collection_time: ISO-8601 timestamp
```

Do not put credentials, cookies, tokens, private query strings or user data in this card.

## Run design

### Navigation

- Create a fresh tab or isolated context and navigate in the current run.
- Keep cold and warm cache runs in separate result sets.
- Confirm redirects and authentication did not land on a different page.
- Collect the waterfall and trace from navigation start, not after the page has aged.
- Record load milestones, but use LCP rather than `load` as the primary content milestone when it is available and valid.

### User flow

- Define a start checkpoint, exact actions, end checkpoint and expected UI result.
- Capture a timespan/user-flow trace around the actions.
- Include at least one representative interaction so INP-like latency can be investigated; a navigation-only run cannot establish interaction health.
- Treat route transitions as application actions unless a hard navigation actually occurred.

### Long session and memory

- Sample after initial settle, after every fixed workload cycle, and during an idle window.
- Track elapsed time, workload count, page/route state, DOM nodes, relevant listeners/workers, JS heap when supported, and process/system memory when available.
- Separate a bounded mount/cache increase from continued idle growth.
- Compare RSS only with RSS under the same process scope. In multi-process browsers, summed RSS can double-count shared pages. Use platform footprint/working-set evidence for system pressure and heap/allocation evidence for JavaScript retention.
- `measureUserAgentSpecificMemory()` is experimental, requires cross-origin isolation, and is not comparable across browsers or browser versions. Prefer a time series over a single value.

## Repetitions and statistics

- Use at least 3 runs for exploratory diagnosis and preferably 5+ for release comparison.
- Preserve raw runs. Report median, p75, minimum and maximum; do not publish only the fastest run.
- Use the same percentile method for baseline and candidate. The bundled summarizer uses nearest-rank p75 for small local samples and labels it as a lab summary, not a field percentile.
- If setup differs, split the result sets. If noise is high or ranges overlap materially, report an inconclusive comparison and gather more runs.
- Change one major variable at a time when attributing an improvement.

## Run summary JSON and CLI

The bundled summarizer accepts one candidate document, plus optional compatible baseline and budget documents. `context` is the experiment identity; every run must use that context. Metric names must include their unit (`lcpMs`, `transferKb`, `heapMb`) unless the metric is unitless (`cls`, ratios, counts). Do not mix bytes and kilobytes or seconds and milliseconds under one name.

Candidate `candidate.json`:

```json
{
  "label": "candidate-sha",
  "context": {
    "url": "https://example.com/",
    "mode": "navigation",
    "browser": "Chromium 130",
    "device": "desktop-native",
    "network": "native",
    "cache": "cold"
  },
  "runs": [
    { "metrics": { "lcpMs": 2100, "cls": 0.04, "transferKb": 430 } },
    { "metrics": { "lcpMs": 2250, "cls": 0.05, "transferKb": 428 } },
    { "metrics": { "lcpMs": 2050, "cls": 0.03, "transferKb": 431 } }
  ]
}
```

The baseline uses the same shape and must have a semantically equal `context`. Put the intentionally different build identity in top-level `label` and preserve both revisions alongside the artifacts. Keep browser, device, network, cache and every other controlled variable inside `context`; the summarizer deliberately rejects differences there.

Budgets `budgets.json` map metric names to a `min` or `max` and an optional statistic (`median`, `p75`, `min`, or `max`; default `p75`):

```json
{
  "lcpMs": { "statistic": "p75", "max": 2500 },
  "cls": { "statistic": "p75", "max": 0.1 },
  "transferKb": { "statistic": "median", "max": 500 }
}
```

Run:

```sh
node scripts/summarize-runs.mjs candidate.json \
  --baseline baseline.json \
  --budgets budgets.json
```

The output keeps `runCount` and per-metric `samples`. A budget is `inconclusive` with `pass: false` if its metric is absent from any candidate run. Baseline deltas are likewise marked `comparisonStatus: inconclusive` when baseline samples are incomplete. Fix the collection gap instead of treating a partial metric as a release pass.

## Current public thresholds and sources

Core Web Vitals currently use these p75 boundaries:

| Metric | Good | Needs improvement | Poor |
| --- | ---: | ---: | ---: |
| LCP | ≤ 2500 ms | > 2500–4000 ms | > 4000 ms |
| INP | ≤ 200 ms | > 200–500 ms | > 500 ms |
| CLS | ≤ 0.1 | > 0.1–0.25 | > 0.25 |

Sources:

- [Web Vitals](https://web.dev/articles/vitals)
- [How Core Web Vitals thresholds were defined](https://web.dev/articles/defining-core-web-vitals-thresholds)
- [Debug performance in the field](https://web.dev/articles/debug-performance-in-the-field)
- [Lighthouse navigation, timespan and snapshot modes](https://developer.chrome.com/docs/devtools/lighthouse)
- [PerformanceObserver](https://developer.mozilla.org/en-US/docs/Web/API/PerformanceObserver)
- [measureUserAgentSpecificMemory](https://developer.mozilla.org/en-US/docs/Web/API/Performance/measureUserAgentSpecificMemory)
