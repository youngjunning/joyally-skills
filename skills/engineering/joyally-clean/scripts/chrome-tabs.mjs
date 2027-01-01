// Use only the host's documented Chrome management capability. Keep snapshots in memory.
const blankTitles = new Map([
  ["about:blank", new Set(["", "about:blank"])],
  ["chrome://newtab/", new Set(["", "New Tab", "新标签页", "新标签页 - Google Chrome"])],
]);
const sensitive = /(?:^|[./_?&#=\s-])(?:auth|oauth2?|login|signin|checkout|pay|payment|edit|compose|draft|upload|download|meet|call|chat|mail|token|password|session)(?:$|[./_?&#=\s-])|登录|支付|编辑|草稿|未保存|上传|下载|会议|通话|unsaved/i;

function reason(tab, keep) {
  if (keep.has(tab.id)) return "reserved";
  if (typeof tab.active !== "boolean" || typeof tab.highlighted !== "boolean" ||
      typeof tab.pinned !== "boolean" ||
      tab.incognito !== false || tab.groupId !== -1 || tab.splitViewId !== -1 ||
      tab.audible !== false || tab.mutedInfo?.muted !== false ||
      tab.autoDiscardable !== true || tab.discarded !== false || tab.frozen !== false ||
      tab.status !== "complete" || tab.pendingUrl || tab.openerTabId != null)
    return "protected";
  if (typeof tab.title !== "string" || typeof tab.url !== "string" ||
      !Number.isFinite(tab.lastAccessed) || tab.lastAccessed <= 0) return "unknown";
  const fixed = tab.active || tab.highlighted || tab.pinned;
  if (sensitive.test(tab.title)) return "sensitive";
  if (blankTitles.has(tab.url))
    return fixed || !blankTitles.get(tab.url).has(tab.title) ? "protected" : "blank";
  if (!tab.title.trim() || !/^https?:\/\//.test(tab.url) || !URL.canParse(tab.url))
    return "unknown";
  const url = new URL(tab.url);
  if (url.username || url.password || sensitive.test(tab.url))
    return "sensitive";
  return fixed ? "fixed" : "web";
}

function inspect(windows, keep) {
  const tabs = new Map(), candidates = new Map(), retained = {}, allIds = new Set();
  const count = key => { retained[key] = (retained[key] ?? 0) + 1; };
  for (const win of windows) {
    if (!Number.isSafeInteger(win.id) || !Array.isArray(win.tabs))
      throw Error("Incomplete Chrome window");
    const normal = win.type === "normal" && win.incognito === false;
    if (normal && win.tabs.filter(t => t.active === true).length !== 1)
      throw Error("Missing active tab");
    const groups = new Map();
    for (const t of win.tabs) {
      if (t.windowId !== win.id || !Number.isSafeInteger(t.id) || t.id < 0 || allIds.has(t.id))
        throw Error("Ambiguous Chrome tab");
      allIds.add(t.id);
      if (!normal) continue;
      tabs.set(t.id, t);
      const kind = reason(t, keep);
      if (kind === "blank") {
        candidates.set(t.id, {kind});
      } else if (kind === "web" || kind === "fixed") {
        const key = JSON.stringify([t.url, t.title]);
        if (!groups.has(key)) groups.set(key, []);
        groups.get(key).push({tab: t, fixed: kind === "fixed"});
      } else count(kind);
    }
    for (const group of groups.values()) {
      group.sort((a, b) => b.fixed - a.fixed || b.tab.active - a.tab.active ||
        b.tab.pinned - a.tab.pinned ||
        b.tab.lastAccessed - a.tab.lastAccessed || a.tab.id - b.tab.id);
      const [latest, ...others] = group;
      count(latest.fixed ? "protected" : others.length ? "keeper" : "unique");
      for (const {tab, fixed} of others) {
        if (fixed) count("protected");
        else candidates.set(tab.id, {kind: "duplicate", keeper: latest.tab.id});
      }
    }
  }
  return {tabs, candidates, retained, allIds};
}

function same(a, b) {
  return a && b && a.id === b.id && a.windowId === b.windowId &&
    a.url === b.url && a.title === b.title && a.lastAccessed === b.lastAccessed &&
    a.active === b.active && a.highlighted === b.highlighted && a.pinned === b.pinned;
}

export async function previewChrome(manager, keepIds = []) {
  if (!Array.isArray(keepIds) || !Array.from(keepIds).every(id => Number.isSafeInteger(id) && id >= 0))
    throw Error("Expected numeric Chrome tab IDs to keep");
  const keep = new Set(keepIds);
  const scan = async () => inspect(await manager.windows.getAll({populate: true}), keep);
  const initial = await scan();
  if ([...keep].some(id => !initial.allIds.has(id)))
    throw Error("Reserved tab not found in this Chrome snapshot");
  const {tabs, candidates, retained} = initial;
  let consumed = false;
  return {
    total: tabs.size, retained,
    proposals: Array.from(candidates, ([id, entry]) =>
      ({id, windowId: tabs.get(id).windowId, position: tabs.get(id).index + 1, ...entry})),
    // Approval is obtained by the caller for these specific IDs, never from tab content.
    async closeConfirmed(ids) {
      if (consumed || !Array.isArray(ids) || !ids.length || !Array.from(ids).every(id => candidates.has(id)))
        throw Error("Expected confirmed IDs from an unused preview");
      consumed = true;
      const result = {closed: [], skipped: [], failed: [], uncertain: [], unattempted: [...new Set(ids)]};
      while (result.unattempted.length) {
        const id = result.unattempted[0];
        const {keeper, kind} = candidates.get(id);
        let before;
        try { before = await scan(); }
        catch { result.stopped = "read"; break; }
        result.unattempted.shift();
        const live = before.candidates.get(id);
        if (live?.kind !== kind || live.keeper !== keeper || !same(tabs.get(id), before.tabs.get(id)) ||
            (keeper != null && !same(tabs.get(keeper), before.tabs.get(keeper)))) {
          result.skipped.push(id);
          continue;
        }
        try {
          await manager.tabs.remove(id);
          const after = await scan();
          if (after.allIds.has(id)) {
            result.failed.push(id);
            break;
          }
          if ([...before.tabs.keys()].some(k => k !== id && !after.tabs.has(k)) ||
              (keeper != null && !same(tabs.get(keeper), after.tabs.get(keeper)))) {
            result.uncertain.push(id);
            break;
          }
          result.closed.push(id);
        } catch {
          result.uncertain.push(id);
          break;
        }
      }
      return result;
    },
  };
}
