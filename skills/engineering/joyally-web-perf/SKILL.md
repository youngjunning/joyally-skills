---
name: joyally-web-perf
description: Audit and improve website performance with reproducible lab runs, field data, user-flow traces, resource and rendering diagnosis, memory/long-session analysis, and performance budgets. Use for slow loads, poor Core Web Vitals, laggy interactions, regressions, leaks, or release performance gates.
metadata:
  author: 杨俊宁
  email: luozhu2021@gmail.com
---

# Joyally Web Perf

Turn a vague “the page feels slow” report into a comparable experiment, a supported diagnosis, and a verification plan. Cover the user-visible website experience; do not present browser-process overhead, server capacity, or one synthetic score as the whole result.

## Route the question before measuring

Choose the smallest mode that answers the request:

| Mode | Use it for | Required comparison unit |
| --- | --- | --- |
| Field health | Real-user Core Web Vitals or segment regressions | p75 by page/route, device class, geography and time window |
| Cold/warm navigation | First visit, repeat visit, cache or loading regressions | Same URL, build, browser, device, network and cache state |
| User flow | Search, login, checkout, route transition or interaction lag | Same start state and scripted action sequence |
| Long session | SPA accumulation, memory growth or degradation over time | Same workload cycles plus idle/settle checkpoints |
| Release gate | Before/after or candidate/baseline performance | Repeated comparable runs and explicit budgets |

Field data describes real users but is coarse and delayed; lab data is reproducible and diagnostic but not proof of population-wide experience. Use both when available and explain disagreements instead of averaging them together. Read [the measurement protocol](references/measurement-protocol.md) before collecting evidence.

## Establish the experiment contract

Record target URL or route, task, build identity, browser/version, device/viewport, network/CPU settings, authentication state, cache state, extensions, service worker state, start state, repetitions, and collection time. Do not compare results until the material fields match.

For load work, create a fresh tab or context and navigate during the current run. Separate cold and warm cache results. For a user flow, make the start state and action sequence replayable. For long sessions, distinguish initial mount cost, workload-driven growth, idle settling, and post-GC or post-navigation retention.

Run enough repetitions to expose variance. Three runs are a diagnostic floor; five or more are preferred for a release comparison. Keep every run, summarize the median and p75, and report the range. A single trace can locate a bottleneck but cannot establish a stable regression.

Use `scripts/summarize-runs.mjs` when run data is available in its documented JSON format. It rejects mixed contexts, reports median/p75/range, compares a compatible baseline, and evaluates explicit budgets.

## Collect evidence without changing the workload

Prefer the environment’s supported browser, DevTools, Lighthouse, trace, network and console capabilities. Detect capabilities rather than naming a required host tool. Do not switch browsers or automation products behind the user’s back. If the necessary capability is unavailable, report the missing evidence instead of inventing a substitute.

Keep probes read-only: do not mutate DOM, storage, cache, service workers, feature flags, or application data merely to observe performance. Normal navigation and the user-authorized test flow are part of the workload; unrelated cleanup is not. Do not bypass authentication or expose private URLs, request bodies, headers, cookies, tokens, or user content in reports.

Collect evidence in this order:

1. Confirm URL, build, navigation type, page age, visibility and test context.
2. Capture field Core Web Vitals when available: LCP, INP and CLS at p75, segmented by mobile and desktop.
3. Capture lab navigation or flow evidence: milestones, trace, main-thread work, long tasks or long animation frames, network waterfall and console failures.
4. Attribute the slow interval to server response, transfer, JavaScript, style/layout, paint, third parties, rendering or application work.
5. For memory, sample a time series across repeated workload and idle checkpoints; use heap/allocation or process evidence to explain retained growth.

Use [browser probes](references/browser-probes.md) only as fallbacks or supplements. Late injection cannot reconstruct metrics it did not observe. Resource Timing is not an authoritative inventory after buffer eviction, SPA navigation does not reset Navigation Timing, and DOM/heap values always describe the current accumulated state.

## Diagnose, then try to disprove

For every proposed optimization, write down:

- the user-visible symptom and measured bottleneck;
- the evidence source, context and value;
- the ownership layer that can change it;
- a counter-test that would falsify the diagnosis;
- the expected metric movement and regression risk.

Drop a proposal when the counter-test fails. Do not recommend caching when the target is already served from cache, connection tuning when multiplexing has removed the claimed cost, code splitting when transfer is not on the critical path, or memory cleanup when growth plateaus after the workload is fully mounted.

For detailed attribution patterns, read [the diagnosis playbook](references/diagnosis-playbook.md). Keep site code, CDN/network, origin/backend, third-party and browser/runtime ownership distinct. A browser process RSS increase is an investigation signal, not proof of a JavaScript leak; compare like-for-like metrics and use retained-object or allocation evidence before calling it a leak.

## Decide and verify

Current Core Web Vitals “good” thresholds are LCP ≤ 2500 ms, INP ≤ 200 ms and CLS ≤ 0.1 at the 75th percentile. Treat them as broad experience thresholds, not project budgets. Product budgets may be stricter and can cover route latency, JavaScript bytes, image bytes, long tasks, memory slope or task completion time.

Rank findings by user impact, confidence and fix cost. Separate observed facts, supported inferences and hypotheses. For a before/after claim, rerun the same contract and show baseline, candidate, absolute delta, percentage delta where meaningful, variance and pass/fail budget. Do not claim a win when contexts differ or ranges overlap too much to support it.

Before reporting, apply [the report contract](references/report-contract.md). State unavailable evidence and remaining target-environment checks. A passing Lighthouse score, unit test or local run does not prove field improvement, deployment, or user acceptance.
