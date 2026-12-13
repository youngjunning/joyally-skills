import test from 'node:test';
import assert from 'node:assert/strict';

import { median, nearestRank, summarizeDocument } from '../scripts/summarize-runs.mjs';

const context = {
  url: 'https://example.com/',
  mode: 'navigation',
  browser: 'Chromium 130',
  cache: 'cold'
};

test('calculates median and nearest-rank p75 without discarding slow runs', () => {
  assert.equal(median([100, 200, 300, 900]), 250);
  assert.equal(nearestRank([100, 200, 300, 900], 0.75), 300);
});
test('summarizes numeric metrics, compares baseline, and evaluates budgets', () => {
  const candidate = {
    context,
    runs: [1000, 1200, 1100, 1300, 5000].map((lcpMs) => ({ metrics: { lcpMs } }))
  };
  const baseline = {
    context,
    runs: [1500, 1600, 1700].map((lcpMs) => ({ metrics: { lcpMs } }))
  };

  const result = summarizeDocument(candidate, {
    baseline,
    budgets: { lcpMs: { statistic: 'p75', max: 2500 } }
  });

  assert.equal(result.runCount, 5);
  assert.deepEqual(result.metrics.lcpMs, {
    samples: 5,
    min: 1000,
    median: 1200,
    p75: 1300,
    max: 5000,
    baselineSamples: 3,
    baselineMedian: 1600,
    medianDelta: -400,
    medianDeltaPercent: -25,
    comparisonStatus: 'comparable',
    budget: { statistic: 'p75', max: 2500, value: 1300, status: 'pass', pass: true }
  });
});

test('compares semantically equal contexts regardless of object key order', () => {
  const result = summarizeDocument(
    { context, runs: [{ metrics: { lcpMs: 1000 } }] },
    {
      baseline: {
        context: { cache: 'cold', browser: 'Chromium 130', mode: 'navigation', url: 'https://example.com/' },
        runs: [{ metrics: { lcpMs: 1100 } }]
      }
    }
  );
  assert.equal(result.metrics.lcpMs.comparisonStatus, 'comparable');
});

test('rejects genuinely mixed candidate or baseline contexts', () => {
  assert.throws(
    () => summarizeDocument({
      context,
      runs: [{ context: { ...context, cache: 'warm' }, metrics: { lcpMs: 1000 } }]
    }),
    /context differs/
  );

  assert.throws(
    () => summarizeDocument(
      { context, runs: [{ metrics: { lcpMs: 1000 } }] },
      { baseline: { context: { ...context, cache: 'warm' }, runs: [{ metrics: { lcpMs: 900 } }] } }
    ),
    /Baseline context differs/
  );
});

test('marks a budget inconclusive when a metric is missing from any run', () => {
  const result = summarizeDocument(
    {
      context,
      runs: [
        { metrics: { lcpMs: 1000 } },
        { metrics: { cls: 0.05 } },
        { metrics: { cls: 0.06 } }
      ]
    },
    { budgets: { lcpMs: { max: 2500 } } }
  );

  assert.deepEqual(result.metrics.lcpMs.budget, {
    max: 2500,
    statistic: 'p75',
    value: 1000,
    status: 'inconclusive',
    pass: false,
    reason: 'Metric present in 1/3 runs.'
  });
});

test('rejects missing numeric evidence and malformed budgets', () => {
  assert.throws(
    () => summarizeDocument({ context, runs: [{ metrics: { note: 'fast' } }] }),
    /No finite numeric metrics/
  );

  assert.throws(
    () => summarizeDocument(
      { context, runs: [{ metrics: { lcpMs: 1000 } }] },
      { budgets: { lcpMs: { statistic: 'average', max: 2500 } } }
    ),
    /unsupported statistic/
  );
});
