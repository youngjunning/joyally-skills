// Joyally Motion Icons: original 24-unit SVG geometry. No runtime dependencies.
const NS = 'http://www.w3.org/2000/svg';

// Each part is [SVG tag, attributes]. The class names expose only semantic moving parts.
const ICONS = {
  search: { label: '搜索', category: '查找与导航', motion: 'search', parts: [
    ['circle', { cx: 10.8, cy: 10.8, r: 6.3, class: 'jmi__lens' }],
    ['path', { d: 'm15.5 15.5 4.2 4.2', class: 'jmi__handle' }],
  ] },
  menu: { label: '菜单', category: '查找与导航', motion: 'menu', parts: [
    ['path', { d: 'M4 6.5h16', class: 'jmi__top' }], ['path', { d: 'M4 12h16' }],
    ['path', { d: 'M4 17.5h16', class: 'jmi__bottom' }],
  ] },
  'arrow-right': { label: '向右', category: '查找与导航', motion: 'right', parts: [
    ['path', { d: 'M4 12h15m-6-6 6 6-6 6', class: 'jmi__main' }],
  ] },
  home: { label: '首页', category: '查找与导航', motion: 'home', parts: [
    ['path', { d: 'm3.5 10 8.5-7 8.5 7', class: 'jmi__roof' }],
    ['path', { d: 'M5.5 9.5V20h13V9.5M10 20v-6h4v6' }],
  ] },
  compass: { label: '探索', category: '查找与导航', motion: 'turn', parts: [
    ['circle', { cx: 12, cy: 12, r: 9 }],
    ['path', { d: 'm15.5 8.5-2.2 4.8-4.8 2.2 2.2-4.8z', class: 'jmi__main' }],
  ] },
  heart: { label: '喜欢', category: '反馈与状态', motion: 'pulse', parts: [
    ['path', { d: 'M12 20.3 4.3 13A5.2 5.2 0 0 1 11.7 5.7L12 6l.3-.3A5.2 5.2 0 0 1 19.7 13z', class: 'jmi__main' }],
  ] },
  star: { label: '收藏', category: '反馈与状态', motion: 'turn', parts: [
    ['path', { d: 'm12 2.8 2.8 5.8 6.4.9-4.6 4.5 1.1 6.3-5.7-3-5.7 3 1.1-6.3-4.6-4.5 6.4-.9z', class: 'jmi__main' }],
  ] },
  bell: { label: '通知', category: '反馈与状态', motion: 'bell', parts: [
    ['path', { d: 'M18 8a6 6 0 0 0-12 0c0 7-2 8-2 8h16s-2-1-2-8', class: 'jmi__main' }],
    ['path', { d: 'M10 20h4', class: 'jmi__clapper' }],
  ] },
  check: { label: '完成', category: '反馈与状态', motion: 'pop', parts: [
    ['circle', { cx: 12, cy: 12, r: 9, class: 'jmi__main' }],
    ['path', { d: 'm7.7 12 2.8 2.8 5.8-5.8', class: 'jmi__mark' }],
  ] },
  info: { label: '信息', category: '反馈与状态', motion: 'pop', parts: [
    ['circle', { cx: 12, cy: 12, r: 9, class: 'jmi__main' }],
    ['path', { d: 'M12 11v5', class: 'jmi__mark' }], ['circle', { cx: 12, cy: 7.5, r: 0.8, fill: 'currentColor', stroke: 'none' }],
  ] },
  download: { label: '下载', category: '文件与操作', motion: 'down', parts: [
    ['path', { d: 'M12 3v12m-4-4 4 4 4-4', class: 'jmi__main' }],
    ['path', { d: 'M4 17v3h16v-3' }],
  ] },
  upload: { label: '上传', category: '文件与操作', motion: 'up', parts: [
    ['path', { d: 'M12 16V4M8 8l4-4 4 4', class: 'jmi__main' }],
    ['path', { d: 'M4 17v3h16v-3' }],
  ] },
  refresh: { label: '刷新', category: '文件与操作', motion: 'spin', parts: [
    ['path', { d: 'M19 8a8 8 0 1 0 1 7M19 3v5h-5', class: 'jmi__main' }],
  ] },
  share: { label: '分享', category: '文件与操作', motion: 'right', parts: [
    ['path', { d: 'M15 5h5v5M20 5l-9 9', class: 'jmi__main' }],
    ['path', { d: 'M18 14v5H4V5h6' }],
  ] },
  bookmark: { label: '书签', category: '文件与操作', motion: 'up', parts: [
    ['path', { d: 'M6 3.5h12v17l-6-4-6 4z', class: 'jmi__main' }],
  ] },
  settings: { label: '设置', category: '文件与操作', motion: 'turn', parts: [
    ['path', { d: 'm10 2.9.5 2a7.3 7.3 0 0 0-1.6.9L7 4.7 4.7 7l1.1 1.9a7.3 7.3 0 0 0-.9 1.6l-2 .5v3l2 .5a7.3 7.3 0 0 0 .9 1.6L4.7 18 7 20.3l1.9-1.1a7.3 7.3 0 0 0 1.6.9l.5 2h3l.5-2a7.3 7.3 0 0 0 1.6-.9l1.9 1.1L20.3 18l-1.1-1.9a7.3 7.3 0 0 0 .9-1.6l2-.5v-3l-2-.5a7.3 7.3 0 0 0-.9-1.6L20.3 7 18 4.7l-1.9 1.1a7.3 7.3 0 0 0-1.6-.9l-.5-2z', class: 'jmi__main' }],
    ['circle', { cx: 12, cy: 12.5, r: 2.5, class: 'jmi__main' }],
  ] },
  play: { label: '播放', category: '媒体控制', motion: 'right', parts: [
    ['path', { d: 'm7 4.5 12 7.5L7 19.5z', class: 'jmi__main' }],
  ] },
  pause: { label: '暂停', category: '媒体控制', motion: 'pause', parts: [
    ['path', { d: 'M7 4v16', class: 'jmi__left' }], ['path', { d: 'M17 4v16', class: 'jmi__right' }],
  ] },
  volume: { label: '音量', category: '媒体控制', motion: 'volume', parts: [
    ['path', { d: 'M4 9h4l5-4v14l-5-4H4z' }],
    ['path', { d: 'M16 9a4 4 0 0 1 0 6', class: 'jmi__wave' }],
    ['path', { d: 'M18.5 6a8 8 0 0 1 0 12', class: 'jmi__outer' }],
  ] },
  microphone: { label: '麦克风', category: '媒体控制', motion: 'up', parts: [
    ['rect', { x: 9, y: 3, width: 6, height: 12, rx: 3, class: 'jmi__main' }],
    ['path', { d: 'M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3m-3 0h6' }],
  ] },
};

export const iconNames = Object.freeze(Object.keys(ICONS));
export const iconCatalog = Object.freeze(iconNames.map(name => Object.freeze({
  name, label: ICONS[name].label, category: ICONS[name].category,
})));

/** Return a new SVG. Pass label only when the SVG itself owns its accessible name. */
export function createIcon(name, { size = 24, label } = {}) {
  const icon = ICONS[name];
  if (!icon) throw new RangeError(`Unknown Joyally icon: ${name}`);
  if (typeof size !== 'number' || !Number.isFinite(size) || size < 12 || size > 128) {
    throw new RangeError('Icon size must be a number between 12 and 128');
  }
  const svg = document.createElementNS(NS, 'svg');
  for (const [key, value] of Object.entries({
    viewBox: '0 0 24 24', width: size, height: size, fill: 'none',
    stroke: 'currentColor', 'stroke-width': 1.8, 'stroke-linecap': 'round',
    'stroke-linejoin': 'round', class: 'jmi', 'data-motion': icon.motion,
  })) svg.setAttribute(key, String(value));
  if (label) {
    svg.setAttribute('role', 'img');
    svg.setAttribute('aria-label', String(label));
  } else {
    svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('focusable', 'false');
  }
  for (const [tag, attrs] of icon.parts) {
    const part = document.createElementNS(NS, tag);
    for (const [key, value] of Object.entries(attrs)) part.setAttribute(key, String(value));
    svg.append(part);
  }
  return svg;
}
