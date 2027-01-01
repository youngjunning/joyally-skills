import test from "node:test";
import assert from "node:assert/strict";
import {previewChrome} from "../scripts/chrome-tabs.mjs";

function tab(id, extra = {}) {
  return {id, index: id - 1, windowId: 1, url: "https://example.org/article?q=private#one",
    title: "Example", active: false, highlighted: false, pinned: false, incognito: false,
    groupId: -1, splitViewId: -1, audible: false, mutedInfo: {muted: false},
    autoDiscardable: true, discarded: false, frozen: false, status: "complete",
    lastAccessed: 1000 + id, ...extra};
}

function fixture(...background) {
  const tabs = [tab(1, {active: true, url: "https://example.org/"}), ...background];
  const windows = [{type: "normal", incognito: false, id: 1, tabs}];
  const removed = [];
  const manager = {
    windows: {getAll: async () => structuredClone(windows)},
    tabs: {remove: async id => {
      removed.push(id);
      const i = tabs.findIndex(t => t.id === id);
      assert.ok(i > 0);
      tabs.splice(i, 1);
    }},
  };
  return {tabs, windows, removed, manager};
}

test("read-only, window-local, exact match, no private text, keep newest", async () => {
  const {windows, manager, removed} = fixture(tab(2), tab(3), tab(4),
    tab(5, {url: tab(2).url + "x"}), tab(6, {title: "different"}),
    tab(7, {url: "https://example.org/article?q=other#one"}));
  windows.push({type: "normal", incognito: false, id: 2, tabs: [
    tab(8, {windowId: 2, active: true, url: "about:blank"}), tab(9, {windowId: 2})]});
  const batch = await previewChrome(manager);
  assert.deepEqual(removed, []);
  assert.deepEqual(batch.proposals.map(t => [t.id, t.keeper]), [[3, 4], [2, 4]]);
  assert.doesNotMatch(JSON.stringify(batch), /private|example/i);
  await assert.rejects(batch.closeConfirmed([3, 4]));
  await assert.rejects(batch.closeConfirmed([]));
  assert.deepEqual((await batch.closeConfirmed([2, 2])).closed, [2]);
  assert.deepEqual(removed, [2]);
  await assert.rejects(batch.closeConfirmed([3]));
});

test("prefer active or pinned keeper, never remove protected tabs", async () => {
  const guards = [{pinned:true}, {highlighted:true}, {incognito:true}, {audible:true},
    {mutedInfo:{muted:true}}, {autoDiscardable:false}, {discarded:true}, {frozen:true},
    {groupId:0}, {splitViewId:0}, {status:"loading"}, {pendingUrl:"https://example.org"},
    {openerTabId:1}, {audible:undefined}, {lastAccessed:undefined}, {splitViewId:undefined}];
  const {tabs, manager} = fixture(tab(2), tab(3), ...guards.map((g, i) => tab(4+i, g)));
  const batch = await previewChrome(manager, [3]);
  assert.deepEqual(batch.proposals.map(p => [p.id, p.keeper]), [[2, 4]]);
  tabs[0].url = tab(2).url;
  tabs[3].pinned = false;
  assert.ok((await previewChrome(manager)).proposals.every(p => p.keeper === 1));
});

test("ignore private windows, popups, sensitive and non-web pages", async () => {
  const {windows, manager} = fixture(tab(2, {url:"chrome://newtab/", title:"新标签页"}),
    tab(3, {url:"about:blank", title:"about:blank"}));
  for (const url of ["chrome://settings/", "file:///a", "https://example.org/edit",
    "https://example.org/?token=x", "https://a:b@example.org"]) {
    for (let j=0; j<2; j++) windows[0].tabs.push(tab(windows[0].tabs.length+1, {url}));
  }
  windows.push({type:"popup", id:2, incognito:false, tabs:[tab(41,{windowId:2,url:"about:blank"})]},
    {type:"normal", id:3, incognito:true, tabs:[tab(42,{windowId:3,url:"about:blank"})]});
  assert.deepEqual((await previewChrome(manager)).proposals.map(p => p.id), [2,3]);
});

test("protect custom and draft titles even on blank URLs", async () => {
  const {manager} = fixture(tab(2, {url:"about:blank", title:"未保存草稿"}),
    tab(3, {url:"about:blank", title:"Canvas"}), tab(4, {url:"chrome://newtab/", title:"Workspace"}));
  assert.deepEqual((await previewChrome(manager)).proposals, []);
});

test("reject mistyped or stale keep IDs before planning", async () => {
  const {manager, tabs} = fixture(tab(3));
  tabs[0].url = tab(3).url;
  for (const invalid of [["3"], [9], [-1], [null], null, "3"])
    await assert.rejects(previewChrome(manager, invalid));
  assert.deepEqual((await previewChrome(manager, [3])).proposals, []);
});

test("navigation, focus, missing keeper, new group or recent use invalidates consent", async () => {
  for (const mutate of [ts => ts.pop(), ts => ts[1].url += "x", ts => ts[2].title += "x",
    ts => ts[1].groupId = 1, ts => ts[1].lastAccessed++, ts => ts[2].pinned = true,
    ts => { ts[0].active = false; ts[1].active = true; }]) {
    const {tabs, manager, removed} = fixture(tab(2),tab(3));
    const batch = await previewChrome(manager);
    mutate(tabs);
    assert.deepEqual((await batch.closeConfirmed([2])).skipped, [2]);
    assert.deepEqual(removed, []);
  }
});

test("recheck every ID, stop on unsuccessful, uncertain or concurrent removal", async () => {
  for (const mode of ["blocked","error","changed","missing","success"]) {
    const {tabs, manager, removed} = fixture(tab(2),tab(3),tab(4));
    const batch = await previewChrome(manager);
    const remove = manager.tabs.remove;
    manager.tabs.remove = async id => {
      if (mode === "blocked") return;
      if (mode === "error") throw Error("denied");
      await remove(id);
      if (mode === "changed") tabs[1].audible = true;
      if (mode === "missing") tabs.pop();
    };
    const result = await batch.closeConfirmed([2,3]);
    if (mode === "success") assert.deepEqual(result.closed, [2,3]);
    else if (mode === "changed") assert.deepEqual(result.skipped, [3]);
    else {
      assert.deepEqual(result.unattempted, [3]);
      assert.deepEqual(mode === "blocked" ? result.failed : result.uncertain, [2]);
    }
    assert.equal(removed.includes(3), mode === "success");
  }
});

test("ambiguous snapshot or unavailable API fails closed", async () => {
  const {manager, tabs, removed} = fixture(tab(2), tab(3));
  const batch = await previewChrome(manager);
  tabs.push(tab(2));
  await assert.rejects(previewChrome(manager));
  assert.equal((await batch.closeConfirmed([2])).stopped, "read");
  assert.deepEqual(removed, []);
});
