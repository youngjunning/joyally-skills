#!/usr/bin/env node

import fs from 'node:fs';
import { pathToFileURL } from 'node:url';

export function nearestRank(values, percentile) {
  if (!values.length) return null;
  const sorted = [...values].sort((a, b) => a - b);
  const index = Math.max(0, Math.ceil(percentile * sorted.length) - 1);
  return sorted[index];
}
export function median(values) {
  if (!values.length) return null;
  const sorted = [...values].sort((a, b) => a - b);
  const middle = Math.floor(sorted.length / 2);
  return sorted.length % 2
    ? sorted[middle]
    : (sorted[middle - 1] + sorted[middle]) / 2;
}

function canonicalize(value) {
  if (Array.isArray(value)) return value.map(canonicalize);
  if (value && typeof value === 'object') {
    return Object.fromEntries(
      Object.keys(value).sort().map((key) => [key, canonicalize(value[key])])
    );
  }
  return value;
}

function stableContext(context) {
  return JSON.stringify(canonicalize(context ?? {}));
}

function validateDocument(document, label) {
  if (!document || !Array.isArray(document.runs) || document.runs.length === 0) {
    throw new Error(`${label} must contain a non-empty runs array.`);
  }

  const expectedContext = stableContext(document.context);
  for (const [index, run] of document.runs.entries()) {
    if (!run || typeof run.metrics !== 'object' || run.metrics === null) {
      throw new Error(`${label} run ${index + 1} must contain a metrics object.`);
    }
    if (run.context && stableContext(run.context) !== expectedContext) {
      throw new Error(`${label} run ${index + 1} context differs from the document context.`);
    }
  }
}

export function summarizeDocument(document, { baseline = null, budgets = null } = {}) {
  validateDocument(document, 'Input');
  const expectedContext = stableContext(document.context);

  if (baseline) {
    validateDocument(baseline, 'Baseline');
    if (stableContext(baseline.context) !== expectedContext) {
      throw new Error('Baseline context differs from candidate context.');
    }
  }

  const metricNames = [...new Set(document.runs.flatMap((run) => Object.keys(run.metrics)))].sort();
  const metrics = {};

  for (const name of metricNames) {
    const values = document.runs
      .map((run) => run.metrics[name])
      .filter((value) => typeof value === 'number' && Number.isFinite(value));
    if (!values.length) continue;

    const summary = {
      samples: values.length,
      min: Math.min(...values),
      median: median(values),
      p75: nearestRank(values, 0.75),
      max: Math.max(...values)
    };

    if (baseline) {
      const baselineValues = baseline.runs
        .map((run) => run.metrics?.[name])
        .filter((value) => typeof value === 'number' && Number.isFinite(value));
      if (baselineValues.length) {
        const baselineMedian = median(baselineValues);
        summary.baselineSamples = baselineValues.length;
        summary.baselineMedian = baselineMedian;
        summary.medianDelta = summary.median - baselineMedian;
        summary.medianDeltaPercent = baselineMedian === 0
          ? null
          : (summary.medianDelta / baselineMedian) * 100;
        summary.comparisonStatus = baselineValues.length === baseline.runs.length
          ? 'comparable'
          : 'inconclusive';
      }
    }

    if (budgets?.[name]) {
      const budget = budgets[name];
      const statistic = budget.statistic ?? 'p75';
      if (!['median', 'p75', 'min', 'max'].includes(statistic)) {
        throw new Error(`Budget for ${name} uses unsupported statistic: ${statistic}`);
      }
      if (typeof budget.max !== 'number' && typeof budget.min !== 'number') {
        throw new Error(`Budget for ${name} must define numeric min or max.`);
      }
      const value = summary[statistic];
      const complete = values.length === document.runs.length;
      const passesMax = typeof budget.max !== 'number' || value <= budget.max;
      const passesMin = typeof budget.min !== 'number' || value >= budget.min;
      summary.budget = {
        ...budget,
        statistic,
        value,
        status: complete ? (passesMax && passesMin ? 'pass' : 'fail') : 'inconclusive',
        pass: complete && passesMax && passesMin
      };
      if (!complete) {
        summary.budget.reason = `Metric present in ${values.length}/${document.runs.length} runs.`;
      }
    }

    metrics[name] = summary;
  }

  if (!Object.keys(metrics).length) {
    throw new Error('No finite numeric metrics were found.');
  }

  return {
    context: document.context ?? {},
    runCount: document.runs.length,
    percentileMethod: 'nearest-rank',
    metrics
  };
}

function readJson(path) {
  return JSON.parse(fs.readFileSync(path, 'utf8'));
}

function parseArgs(argv) {
  const [input, ...rest] = argv;
  if (!input) {
    throw new Error('Usage: summarize-runs.mjs RUNS.json [--baseline BASELINE.json] [--budgets BUDGETS.json]');
  }
  const result = { input, baseline: null, budgets: null };
  for (let index = 0; index < rest.length; index += 2) {
    const flag = rest[index];
    const value = rest[index + 1];
    if (!value || !['--baseline', '--budgets'].includes(flag)) {
      throw new Error(`Unknown or incomplete argument: ${flag ?? ''}`);
    }
    result[flag.slice(2)] = value;
  }
  return result;
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    const args = parseArgs(process.argv.slice(2));
    const output = summarizeDocument(readJson(args.input), {
      baseline: args.baseline ? readJson(args.baseline) : null,
      budgets: args.budgets ? readJson(args.budgets) : null
    });
    process.stdout.write(`${JSON.stringify(output, null, 2)}\n`);
  } catch (error) {
    process.stderr.write(`${error.message}\n`);
    process.exitCode = 1;
  }
}
