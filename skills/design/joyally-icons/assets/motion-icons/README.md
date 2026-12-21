# Joyally Motion Icons

Joyally 自有的 20 枚功能图标起始族：查找与导航、反馈与状态、文件与操作、媒体控制各有一组。几何采用 24 单位网格、1.8 单位圆角线条，静止时具有完整含义；短动效由对象部件的移动、转动或强调表达动作。配色由产品的 `--jmi-ink` 和 `--jmi-accent` 提供，预览页使用 Joyally Design 的明暗语义色值。

用户提供的[视频号参考](https://weixin.qq.com/sph/AxbLj5vR6p)仅可从网页看到封面、分类搜索式目录和“开源图标动画库”的说明，视频正文及原项目身份未能访问。本套 SVG、动效和预览源码独立制作，没有复制该视频或其他图标库的图形源码。实际产品使用时仍优先遵循产品已有图标语言。

## 预览

在此目录运行 `python3 -m http.server 8769`，打开 `http://127.0.0.1:8769/index.html`。预览提供搜索、分类、16/20/24/32px、明暗背景和点击重播。完整尺寸范围由 `createIcon` 限定为 12–128px；16px 是最低建议验收尺寸，具体产品还须看相邻图标与控件背景。

## 接入

原生浏览器页面先加载 CSS，再从 ES module 创建图标：

```html
<link rel="stylesheet" href="./motion-icons.css">
<script type="module" src="./app.mjs"></script>
```

`app.mjs` 示例：

```js
import { createIcon, iconCatalog } from './icons.mjs';

const button = document.querySelector('#download-button');
button.append(createIcon('download', { size: 20 }));
button.classList.add('jmi-trigger');
button.setAttribute('aria-label', '下载');
```

支持 CSS 导入的构建器也可在其入口 `import './motion-icons.css'`；原生浏览器 ES module 使用上面的 `<link>`。

产品可在控件或主题层设置 `--jmi-ink` 与 `--jmi-accent`，缺省颜色继承文字色并以 `#3C746E` 作为交互强调色。图标默认 `aria-hidden`，可访问名称由按钮拥有；单独展示且承担语义时传 `label`，生成的 SVG 会使用 `role="img"` 与 `aria-label`。`iconCatalog` 提供英文标识、中文名和分类供产品搜索，不需要引入预览页。

CSS 从拥有交互的 `.jmi-trigger` 控件响应 hover、键盘 `:focus-visible` 或受控 `data-play="true"`。触控端点击后短暂设置 `data-play="true"` 即可重播，控制器负责清除该属性；预览页给出用法。`prefers-reduced-motion: reduce` 关闭所有部件动画，保留完整静止图形与交互颜色。颜色以外的选中状态应由文字、容器或 `aria-pressed` 等控件语义表达，图标本身不负责业务状态切换。

## 交付边界

- 本目录是无依赖的原生 DOM/SVG 资产和可见预览，没有宣称覆盖第三方图标库全集。
- 接入时按语义挑选，不把播放、完成或通知等图标用于不同动作；没有匹配图标时按 `joyally-icons` 的绘制与验收流程补齐。
- 最小显示尺寸、明暗色、焦点、触控、减少动态效果、最终打包与运行端显示都需在目标产品重新验收。预览页的通过只证明这套源资产在浏览器中可查看和筛选。
