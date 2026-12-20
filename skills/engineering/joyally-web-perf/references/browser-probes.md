# Browser probes

Use these read-only probes only when the active browser tool can evaluate JavaScript in the target page. Wrap multi-statement probes in an IIFE when the tool returns the last expression. Check supported entry types before assuming a metric exists.

## Context and navigation

```javascript
(() => {
  const nav = performance.getEntriesByType('navigation')[0] || null;
  const paints = Object.fromEntries(
    performance.getEntriesByType('paint').map((entry) => [entry.name, Math.round(entry.startTime)])
  );
  return {
    url: location.href,
    title: document.title,
    visibility: document.visibilityState,
    pageAgeMs: Math.round(performance.now()),
    navigationType: nav?.type ?? null,
    supportedEntryTypes: PerformanceObserver.supportedEntryTypes ?? [],
    timing: nav ? {
      ttfbMs: Math.round(nav.responseStart),
      responseMs: Math.round(nav.responseEnd - nav.responseStart),
      domInteractiveMs: Math.round(nav.domInteractive),
      dclMs: Math.round(nav.domContentLoadedEventEnd),
      loadMs: Math.round(nav.loadEventEnd),
      transferBytes: nav.transferSize,
      encodedBytes: nav.encodedBodySize,
      decodedBytes: nav.decodedBodySize,
      protocol: nav.nextHopProtocol
    } : null,
    paints
  };
})()
```

Navigation Timing still represents the initial document after SPA route changes. A high `pageAgeMs` means current DOM and memory values are accumulated state.

## Buffered visual metrics

Register observers as early as the tool allows. `buffered: true` can recover supported buffered entries, but late injection cannot guarantee a complete session metric.

```javascript
(() => {
  globalThis.__joyallyWebPerf?.stop?.();
  const supported = new Set(PerformanceObserver.supportedEntryTypes || []);
  const result = {
    lcpMs: null,
    cls: 0,
    interactions: [],
    observers: [],
    stop() {
      for (const observer of this.observers) observer.disconnect();
      this.observers = [];
      return { lcpMs: this.lcpMs, cls: this.cls, interactions: [...this.interactions] };
    }
  };

  if (supported.has('largest-contentful-paint')) {
    const observer = new PerformanceObserver((list) => {
      const entries = list.getEntries();
      result.lcpMs = entries.length ? Math.round(entries.at(-1).startTime) : result.lcpMs;
    });
    observer.observe({ type: 'largest-contentful-paint', buffered: true });
    result.observers.push(observer);
  }

  if (supported.has('layout-shift')) {
    let sessionValue = 0;
    let sessionStart = 0;
    let sessionEnd = 0;
    const observer = new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (entry.hadRecentInput) continue;
        const sameWindow = sessionValue > 0
          && entry.startTime - sessionEnd < 1000
          && entry.startTime - sessionStart < 5000;
        if (sameWindow) {
          sessionValue += entry.value;
        } else {
          sessionValue = entry.value;
          sessionStart = entry.startTime;
        }
        sessionEnd = entry.startTime;
        result.cls = Math.max(result.cls, sessionValue);
      }
    });
    observer.observe({ type: 'layout-shift', buffered: true });
    result.observers.push(observer);
  }

  if (supported.has('event')) {
    const observer = new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (entry.interactionId) {
          result.interactions.push({
            name: entry.name,
            durationMs: Math.round(entry.duration),
            interactionId: entry.interactionId
          });
        }
      }
    });
    observer.observe({ type: 'event', buffered: true, durationThreshold: 16 });
    result.observers.push(observer);
  }

  globalThis.__joyallyWebPerf = result;
  return { installed: true, supported: [...supported] };
})()
```

After performing the authorized interaction, call `globalThis.__joyallyWebPerf.stop()` to read the final snapshot and disconnect all observers. Re-running the installer first stops an earlier instance. Do not call the maximum event duration “INP” unless the observation covers the intended visit and follows the current INP aggregation rules. Prefer a maintained Web Vitals library or trace tooling when available.

## Resources and current document state

```javascript
(() => {
  const resources = performance.getEntriesByType('resource');
  const byType = {};
  for (const entry of resources) {
    const type = entry.initiatorType || 'other';
    const item = byType[type] ||= { count: 0, transferBytes: 0, decodedBytes: 0 };
    item.count += 1;
    item.transferBytes += entry.transferSize || 0;
    item.decodedBytes += entry.decodedBodySize || 0;
  }
  return {
    pageAgeMs: Math.round(performance.now()),
    resourceEntryCount: resources.length,
    bufferSize: performance.getEntriesByType('resource').length,
    byType,
    document: {
      elements: document.querySelectorAll('*').length,
      scripts: document.scripts.length,
      stylesheets: document.styleSheets.length,
      images: document.images.length,
      iframes: document.querySelectorAll('iframe').length
    },
    chromiumHeap: performance.memory ? {
      usedBytes: performance.memory.usedJSHeapSize,
      totalBytes: performance.memory.totalJSHeapSize,
      limitBytes: performance.memory.jsHeapSizeLimit
    } : null
  };
})()
```

Use the browser/network tool or trace as the resource inventory when available. Resource Timing can omit or obscure cross-origin details, and `transferSize === 0` can mean a cache hit or an opaque response; inspect `decodedBodySize` and request evidence before deciding.
