#!/usr/bin/env node
/**
 * 通用 HTML+CSS / SVG 图源 → 扁平静态 SVG 导出器（转 Visio 的第一段；第二段在 doc-output 技能，把静态 SVG 转为原生可编辑 Visio .vsdx）。
 * 静态 SVG 里能写什么、怎样写，是与 doc-output 转换脚本的约定，见 ../../doc-output/references/static-svg.md；改这里的输出前先读它。
 *
 * 自动识别并无损导出三类 HTML 图源：
 * 1. 纯 HTML+CSS UML 图（.figure[data-type]：时序图、活动图、状态图、概念类图、组件图、用例图、部署图；gen-figure.mjs 输出）
 *    - 节点、圆角框、旋转菱形、实心圆/牛眼、圆柱、类分隔线、注释折角框；颜色照页面上画出来的取（线、边框、填色），
 *      所以用了主题色的图压平后还是这些颜色
 *    - 用例的椭圆（原生椭圆，名字在里面）；参与者的人形（头是椭圆，身体、手臂、两腿是三条折线，名字是单独的文字）；
 *      部署图外部边界的虚线框
 *    - 按 data-edge 合并正交折线，延伸端点贴合目标框边并挂标准 marker，使 Visio 自动建立粘连动态连接线。线端符号：
 *      · 用例图、部署图的线在第一段上写明了两端的节点、符号与尖端坐标（data-from、data-to、data-start、data-end、
 *        data-tip-start、data-tip-end），照写；折线从 data-from 的节点画到 data-to 的节点；符号的各笔（带 data-head-of）不再收；
 *      · 其余五种图按 lineEnd 的画法认符号：CSS border 三角是实心三角（背靠背一对是实心菱形），从同一个尖端画出的两笔斜线
 *        是开口箭头（有封底短线时是空心三角），首尾相接的四笔是空心菱形；笔画端点要重合，不拿相距几像素的笔画去凑。
 *        每个符号挂到离它最近、还没挂符号的那一端（6 像素以内）
 * 2. 纯 HTML+CSS 层次框图（.diagram 且不含 <svg>：gen-layers.mjs 输出）
 *    - 层框、竖排/横排层标题框、分区框与顶标题、原子框、数据源圆柱、层间支撑箭头、侧栏
 * 3. 内嵌 <svg> 图源（gen-composition.mjs 的组成图、gen_gantt.mjs 的甘特图、部署架构图、自定义矢量图、Mermaid 渲染 SVG）
 *    - 压平全部 transform 与路径判形，支持已知与自定义 marker 几何自动推断箭头类型
 * 三类都照页面上画出来的颜色写进静态 SVG。<defs> 里给浏览器预览的六个箭头，挂了箭头的线都是同一种颜色时画成这种颜色，
 * 否则画成黑色；转换脚本只认线上写的箭头名字，不看这里画的颜色。
 *
 * 一个页面里有不止一张图（几个 .figure / .diagram，如 gen-layers.mjs 不加 --split 出的合并页面）时不导出：
 * 每张图在这次输入里都有单图页面（以图 id 命名、只有这一张图、图 id 与文件名相同，gen-layers.mjs --split 出的
 * <图 id>.html 就是）时打印一行“跳过”，由单图页面导出；缺任何一张、或同名页面对不上时按失败报，列出缺的 id。
 *
 * Playwright 的查找见 lib/launch-browser.mjs。
 *
 * 用法：
 *   node export-html-to-svg.mjs <输入.html或目录> <输出静态SVG目录> [文件名关键字]
 * 每个页面一行：导出的写“<文件名> [方式] -> 宽x高 (N 图元)”，跳过的写“跳过 <文件名>: 原因”，
 * 失败的写“失败 <文件名>: 原因”（stderr）。有失败时退出码 1，用法或输入路径不对时 2。
 */
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { launchBrowser } from './lib/launch-browser.mjs';

const PREVIEW_MARKER_DEFS = [
  '<marker id="filled-triangle" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="#000000"/></marker>',
  '<marker id="hollow-triangle" viewBox="0 0 14 14" refX="14" refY="7" markerWidth="14" markerHeight="14" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M1 1L13 7L1 13Z" fill="#ffffff" stroke="#000000" stroke-width="1"/></marker>',
  '<marker id="filled-diamond" viewBox="0 0 18 14" refX="18" refY="7" markerWidth="18" markerHeight="14" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M1 7L9 1L18 7L9 13Z" fill="#000000"/></marker>',
  '<marker id="hollow-diamond" viewBox="0 0 18 14" refX="18" refY="7" markerWidth="18" markerHeight="14" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M1 7L9 1L18 7L9 13Z" fill="#ffffff" stroke="#000000" stroke-width="1"/></marker>',
  '<marker id="open-arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 0L10 5L0 10" fill="none" stroke="#000000" stroke-width="1.2"/></marker>',
  '<marker id="filled-circle" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse"><circle cx="5" cy="5" r="5" fill="#000000"/></marker>',
].join('');

const BASELINE_OFFSET = 0.31; // 基线在行中心下方 0.31 倍字号，见 ../../doc-output/references/static-svg.md 第 8 节

/**
 * 在浏览器页面内收集图元（自包含函数，序列化传入 page.evaluate）。
 */
function collectInBrowser() {
  const SVG_NS = 'http://www.w3.org/2000/svg';
  const KNOWN_MARKERS = {
    'flowchart-v2-pointEnd': 'filled-triangle',
    'flowchart-v2-pointStart': 'filled-triangle',
    'usecase-pointEnd': 'filled-triangle',
    arrowhead: 'filled-triangle',
    arr: 'filled-triangle',
    'arr-s': 'filled-triangle',
    'arr-end': 'filled-triangle',
    'arr-start': 'filled-triangle',
    'arr-open': 'open-arrow',
    'open-arrow': 'open-arrow',
    'filled-triangle': 'filled-triangle',
    'hollow-triangle': 'hollow-triangle',
    'filled-diamond': 'filled-diamond',
    'hollow-diamond': 'hollow-diamond',
    'filled-circle': 'filled-circle',
    'classDiagram-dependencyStart': 'filled-triangle',
    'classDiagram-dependencyEnd': 'filled-triangle',
    'stateDiagram-barbEnd': 'filled-triangle',
    'classDiagram-extensionStart': 'hollow-triangle',
    'classDiagram-extensionEnd': 'hollow-triangle',
    'usecase-extensionEnd': 'hollow-triangle',
    'classDiagram-compositionStart': 'filled-diamond',
    'classDiagram-compositionEnd': 'filled-diamond',
    'classDiagram-aggregationStart': 'hollow-diamond',
    'classDiagram-aggregationEnd': 'hollow-diamond',
    sequencenumber: 'filled-circle',
  };

  function parseColor(value, alpha = 1) {
    if (!value || value === 'none' || value === 'transparent') return 'none';
    if (value.startsWith('#')) return value.toLowerCase();
    const m = value.match(/^rgba?\(([^)]*)\)$/);
    if (!m) return 'none';
    const parts = m[1].split(/[\s,/]+/).filter(Boolean).map(Number);
    const a = (parts.length > 3 ? parts[3] : 1) * alpha;
    if (a <= 0.01) return 'none';
    return '#' + parts.slice(0, 3)
      .map((v) => Math.round(v * a + 255 * (1 - a)).toString(16).padStart(2, '0'))
      .join('');
  }

  /** 填色：透明时按白色（节点框都是白底或名称区的浅色底） */
  function fillOf(value) {
    const color = parseColor(value);
    return color === 'none' ? '#ffffff' : color;
  }

  /** 线和边框的颜色：透明时按黑色 */
  function strokeOf(value) {
    const color = parseColor(value);
    return color === 'none' ? '#000000' : color;
  }

  /** 画成 div 的线（.ln、.sl）的颜色：实线是它的底色，虚线是重复渐变里的第一个颜色 */
  function lineColorOf(cs) {
    const color = parseColor(cs.backgroundColor);
    if (color !== 'none') return color;
    const stop = (cs.backgroundImage || '').match(/rgba?\([^)]*\)/);
    return strokeOf(stop ? stop[0] : '');
  }

  function dist(a, b) {
    return Math.hypot(a[0] - b[0], a[1] - b[1]);
  }

  /** 按字符矩形逐行收集容器内文本（兼容横排与 vertical-rl 竖排）。 */
  function collectDomText(container, originX, originY, opt = {}) {
    const csRoot = getComputedStyle(container);
    const isVertical = (csRoot.writingMode || '').startsWith('vertical');
    const walker = document.createTreeWalker(container, NodeFilter.SHOW_TEXT);
    const chars = [];

    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      const parent = node.parentElement;
      if (!parent) continue;
      const cs = getComputedStyle(parent);
      if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) <= 0.01) continue;
      const size = parseFloat(cs.fontSize) || 14;
      const color = parseColor(cs.color, 1);
      const forcedBold = opt.forceBold === true || (typeof opt.forceBold === 'function' && opt.forceBold(parent));
      const bold = forcedBold || parseInt(cs.fontWeight, 10) >= 600 || cs.fontWeight === 'bold';
      const alignRaw = cs.textAlign || 'left';
      const anchor = { center: 'middle', right: 'end', end: 'end' }[alignRaw] || 'start';

      for (let k = 0; k < node.data.length; k += 1) {
        const ch = node.data[k];
        if (!ch || ch === '\n' || ch === '\r') continue;
        const range = document.createRange();
        range.setStart(node, k);
        range.setEnd(node, k + 1);
        const r = range.getBoundingClientRect();
        if (r.width === 0 && r.height === 0) continue;
        chars.push({
          ch: /\s/.test(ch) ? ' ' : ch,
          left: r.left - originX,
          right: r.right - originX,
          top: r.top - originY,
          bottom: r.bottom - originY,
          cx: (r.left + r.right) / 2 - originX,
          cy: (r.top + r.bottom) / 2 - originY,
          size,
          color: color === 'none' ? '#000000' : color,
          bold,
          anchor,
        });
      }
    }
    const solid = chars.filter((c) => c.ch !== ' ');
    if (!solid.length) return [];

    // 竖排文字：每字单独一行，按自上而下排（x 取各字中心），Visio 中呈现竖排
    if (isVertical) {
      solid.sort((a, b) => a.cy - b.cy);
      const line_list = solid.map((c) => ({
        text: c.ch,
        left: c.left,
        right: c.right,
        center: c.cy,
        size: c.size,
        color: c.color,
        bold: c.bold,
      }));
      return [{ kind: 'text', anchor: 'middle', bg: opt.bg || '', line_list }];
    }

    // 横排文字：按 y 中心分行
    const lines = [];
    for (const c of chars) {
      if (c.ch === ' ') {
        if (lines.length) lines[lines.length - 1].chars.push(c);
        continue;
      }
      const last = lines[lines.length - 1];
      if (last && Math.abs(c.cy - last.cy) <= 0.55 * c.size) {
        last.chars.push(c);
      } else {
        lines.push({ cy: c.cy, anchor: c.anchor, chars: [c] });
      }
    }

    const line_list = lines.map((ln) => {
      const s = ln.chars.filter((c) => c.ch !== ' ');
      const first = s[0];
      return {
        text: ln.chars.map((c) => c.ch).join('').replace(/\s+/g, ' ').trim(),
        left: Math.min(...s.map((c) => c.left)),
        right: Math.max(...s.map((c) => c.right)),
        center: s.reduce((sum, c) => sum + c.cy, 0) / s.length,
        size: Math.max(...s.map((c) => c.size)),
        color: first.color,
        bold: first.bold,
        anchor: first.anchor,
      };
    }).filter((ln) => ln.text);

    if (!line_list.length) return [];
    const anchor = opt.forceAnchor || line_list[0].anchor || 'middle';
    return [{ kind: 'text', anchor, bg: opt.bg || '', line_list }];
  }

  /* ==================== 模式 1：纯 HTML+CSS UML 图（.figure） ==================== */
  function collectCssFigure(figEl) {
    const figRect = figEl.getBoundingClientRect();
    const ox = figRect.left;
    const oy = figRect.top;
    const width = Math.round(figRect.width);
    const height = Math.round(figRect.height);

    const bgElems = [];
    const nodeElems = [];
    const textElems = [];
    const edgeSegMap = new Map(); // edgeKey -> [{p1, p2, dashed, isLifeline}]
    const rawArrows = [];         // CSS border .ah
    const rawSlants = [];         // rotated .sl
    const looseShortLns = [];     // 无 data-edge 的孤立短 .ln（空心三角底边 / 折角线）

    // 遍历 .figure 内的直系或包装层元素（sequence 图有一层 wrapper div）
    let container = figEl;
    if (figEl.children.length === 1 && !figEl.children[0].className && !figEl.children[0].dataset.edge) {
      container = figEl.children[0];
    }

    const children = [...container.children];
    // 写明线端的图：坐标相对 container（出图时整体平移过的图里是那一层包装）
    const containerRect = container.getBoundingClientRect();
    const containerOffset = [containerRect.left - ox, containerRect.top - oy];
    const edgeDeclMap = new Map(); // edgeKey -> {from, to, start, end, tipStart, tipEnd}
    const figType = figEl.dataset.type || '';
    const isMainTextEl = (p) => Boolean(p && (p.classList.contains('t15') || p.closest('.t15')));
    const boldMainTypes = new Set(['activity', 'sequence', 'state', 'component', 'class']);

    // 预扫描圆柱顶面 .cap，与对应 .node.cyl 合并为原生单形状圆柱体
    const capEntries = [];
    for (const el of children) {
      if (el.classList.contains('cap')) {
        const cr = el.getBoundingClientRect();
        capEntries.push({
          el,
          x: cr.left - ox,
          y: cr.top - oy,
          w: cr.width,
          h: cr.height,
          consumed: false,
        });
      }
    }

    for (const el of children) {
      // 写明了线端的图，符号的各笔由线上的 data-start、data-end 写成 marker，不再收
      if (el.dataset.headOf) continue;
      const cls = el.classList;
      const r = el.getBoundingClientRect();
      const x = r.left - ox;
      const y = r.top - oy;
      const w = r.width;
      const h = r.height;
      const cs = getComputedStyle(el);

      // 1) 线段 .ln
      if (cls.contains('ln')) {
        const edgeKey = el.dataset.edge || '';
        const isDashed = cls.contains('dh') || cls.contains('dv');
        const isLifeline = cls.contains('ll');
        const isFold = cls.contains('fold');
        const horizontal = w >= h;
        const p1 = horizontal ? [x, y + h / 2] : [x + w / 2, y];
        const p2 = horizontal ? [x + w, y + h / 2] : [x + w / 2, y + h];
        const color = lineColorOf(cs);

        if (isFold) {
          nodeElems.push({ kind: 'polyline', point_list: [p1, p2], fill: 'none', stroke: color, stroke_width: 1, dash: '', marker_start: '', marker_end: '' });
          continue;
        }
        if (isLifeline) {
          bgElems.push({ kind: 'polyline', point_list: [p1, p2], fill: 'none', stroke: color, stroke_width: 1, dash: '5 4', marker_start: '', marker_end: '' });
          continue;
        }
        if (edgeKey) {
          if (!edgeSegMap.has(edgeKey)) edgeSegMap.set(edgeKey, []);
          edgeSegMap.get(edgeKey).push({ p1, p2, dashed: isDashed, color });
          if (el.dataset.from !== undefined) {
            const d = el.dataset;
            edgeDeclMap.set(edgeKey, { from: d.from, to: d.to, start: d.start, end: d.end, tipStart: d.tipStart, tipEnd: d.tipEnd });
          }
        } else {
          looseShortLns.push({ p1, p2, used: false, color });
        }
        continue;
      }

      // 2) CSS border 实心三角箭头 .ah
      if (cls.contains('ah')) {
        const bl = parseFloat(cs.borderLeftWidth) || 0;
        const br = parseFloat(cs.borderRightWidth) || 0;
        const bt = parseFloat(cs.borderTopWidth) || 0;
        const bb = parseFloat(cs.borderBottomWidth) || 0;
        const cl = parseColor(cs.borderLeftColor);
        const cr = parseColor(cs.borderRightColor);
        const ct = parseColor(cs.borderTopColor);
        const cb = parseColor(cs.borderBottomColor);
        let dir = '', tip = [0, 0], back = [0, 0];
        if (bl > 0 && cl !== 'none') {
          dir = 'right'; tip = [x + bl, y + h / 2]; back = [x, y + h / 2];
        } else if (br > 0 && cr !== 'none') {
          dir = 'left'; tip = [x, y + h / 2]; back = [x + br, y + h / 2];
        } else if (bt > 0 && ct !== 'none') {
          dir = 'down'; tip = [x + w / 2, y + bt]; back = [x + w / 2, y];
        } else if (bb > 0 && cb !== 'none') {
          dir = 'up'; tip = [x + w / 2, y]; back = [x + w / 2, y + bb];
        }
        if (dir) rawArrows.push({ dir, tip, back, cx: x + w / 2, cy: y + h / 2, used: false });
        continue;
      }

      // 3) 旋转斜线 .sl
      if (cls.contains('sl')) {
        const len = parseFloat(el.style.width) || Math.hypot(w, h);
        const mAngle = (el.style.transform || '').match(/rotate\((-?[\d.]+)rad\)/);
        const angle = mAngle ? parseFloat(mAngle[1]) : 0;
        // 旋转原点在 CSS (0, 50%)，用父容器偏移精确还原
        const parentRect = el.parentElement.getBoundingClientRect();
        const sx = (parseFloat(el.style.left) || 0) + (parentRect.left - ox);
        const sy = (parseFloat(el.style.top) || 0) + 0.5 + (parentRect.top - oy);
        const ex = sx + len * Math.cos(angle);
        const ey = sy + len * Math.sin(angle);
        rawSlants.push({ p1: [sx, sy], p2: [ex, ey], len, used: false, color: lineColorOf(cs) });
        continue;
      }

      // 4) 圆柱顶面椭圆 .cap（已与 .cyl 合并为原生圆柱时跳过）
      if (cls.contains('cap')) {
        const matchedCap = capEntries.find((c) => c.el === el);
        if (matchedCap && matchedCap.consumed) continue;
        nodeElems.push({
          kind: 'ellipse', cx: x + w / 2, cy: y + h / 2, rx: w / 2, ry: h / 2,
          fill: fillOf(cs.backgroundColor), stroke: strokeOf(cs.borderTopColor), stroke_width: 1, dash: '',
        });
        continue;
      }

      // 5) 节点 .node
      if (cls.contains('node')) {
        // 5-1) 用例图的用例：原生椭圆，名字是椭圆里的文字（字重按画出来的取）
        if (el.dataset.shape === 'ellipse') {
          nodeElems.push({
            kind: 'ellipse', cx: x + w / 2, cy: y + h / 2, rx: w / 2, ry: h / 2,
            fill: fillOf(cs.backgroundColor), stroke: strokeOf(cs.borderTopColor), stroke_width: 1, dash: '',
          });
          textElems.push(...collectDomText(el, ox, oy, { forceAnchor: 'middle' }));
          continue;
        }
        // 5-2) 参与者：头是椭圆，身体、手臂、两腿是三条折线，名字在人形下面；透明的节点框不输出。
        //      几何取自节点的 data-head（圆心 x、y 与半径）与 data-lines（分号隔开的折线），坐标相对节点框左上角
        if (el.dataset.shape === 'actor') {
          const [hx, hy, hr] = el.dataset.head.split(',').map(Number);
          // 颜色取画出来的人形：头是第一笔（边框是线色、底是填色），其余各笔的底色是线色
          const [headEl, strokeEl] = el.querySelectorAll('[data-part="figure"]');
          const headCs = getComputedStyle(headEl);
          nodeElems.push({
            kind: 'ellipse', cx: x + hx, cy: y + hy, rx: hr, ry: hr,
            fill: fillOf(headCs.backgroundColor), stroke: strokeOf(headCs.borderTopColor), stroke_width: 1, dash: '',
          });
          const figureStroke = strokeOf(getComputedStyle(strokeEl).backgroundColor);
          for (const line of el.dataset.lines.split(';')) {
            nodeElems.push({
              kind: 'polyline',
              point_list: line.split(' ').map((pair) => pair.split(',').map(Number)).map(([px_, py_]) => [x + px_, y + py_]),
              fill: 'none', stroke: figureStroke, stroke_width: 1, dash: '', marker_start: '', marker_end: '',
            });
          }
          textElems.push(...collectDomText(el, ox, oy, { forceAnchor: 'middle' }));
          continue;
        }
        // 5a) 起点实心圆（填线色）
        if (cls.contains('dot')) {
          nodeElems.push({
            kind: 'ellipse', cx: x + w / 2, cy: y + h / 2, rx: w / 2, ry: h / 2,
            fill: strokeOf(cs.backgroundColor), stroke: strokeOf(cs.borderTopColor), stroke_width: 1, dash: '',
          });
          continue;
        }
        // 5b) 终点牛眼（外圆 + 填线色的内圆）
        if (el.querySelector(':scope > .dot')) {
          const dotEl = el.querySelector(':scope > .dot');
          const inner = dotEl.getBoundingClientRect();
          const dotColor = strokeOf(getComputedStyle(dotEl).backgroundColor);
          nodeElems.push({
            kind: 'ellipse', cx: x + w / 2, cy: y + h / 2, rx: w / 2, ry: h / 2,
            fill: fillOf(cs.backgroundColor), stroke: strokeOf(cs.borderTopColor), stroke_width: 1, dash: '',
          });
          nodeElems.push({
            kind: 'ellipse',
            cx: inner.left - ox + inner.width / 2,
            cy: inner.top - oy + inner.height / 2,
            rx: inner.width / 2,
            ry: inner.height / 2,
            fill: dotColor, stroke: dotColor, stroke_width: 1, dash: '',
          });
          continue;
        }
        // 5c) 菱形判断/选择（外透明内 rotate(45deg)）
        if (cs.borderTopStyle === 'none' && el.firstElementChild && (el.firstElementChild.style.transform || '').includes('rotate(45deg)')) {
          const cx = x + w / 2, cy = y + h / 2;
          const diamondCs = getComputedStyle(el.firstElementChild);
          nodeElems.push({
            kind: 'polygon',
            point_list: [[cx, y], [x + w, cy], [cx, y + h], [x, cy]],
            fill: fillOf(diamondCs.backgroundColor), stroke: strokeOf(diamondCs.borderTopColor), stroke_width: 1, dash: '',
          });
          continue;
        }
        // 5d) 圆柱体（与对应 .cap 合并输出为原生双椭圆弧单形状圆柱）
        if (cls.contains('cyl')) {
          const cap = capEntries.find(
            (c) => !c.consumed && Math.abs(c.x - x) <= 2 && Math.abs(c.w - w) <= 2 && Math.abs((c.y + c.h / 2) - y) <= 3,
          );
          if (cap) {
            cap.consumed = true;
            nodeElems.push({
              kind: 'cylinder',
              x: cap.x,
              y: cap.y,
              w: cap.w,
              h: (y + h) - cap.y,
              cap_h: cap.h,
              fill: fillOf(cs.backgroundColor), stroke: strokeOf(cs.borderLeftColor), stroke_width: 1, dash: '',
            });
          } else {
            nodeElems.push({
              kind: 'rect', x, y, w, h, rx: 0,
              fill: fillOf(cs.backgroundColor), stroke: strokeOf(cs.borderLeftColor), stroke_width: 1, dash: '',
            });
          }
          // 旧有的五种图把 15 号字一律压成粗体；用例图、部署图按画出来的字重取（数据库的说明行是常规字）
          textElems.push(...collectDomText(el, ox, oy, { forceAnchor: 'middle', forceBold: boldMainTypes.has(figType) ? isMainTextEl : false }));
          continue;
        }
        // 5e) 常规矩形/圆角/类图/状态图/注释节点
        const rx = parseFloat(cs.borderTopLeftRadius) || 0;
        nodeElems.push({
          kind: 'rect', x, y, w, h, rx,
          fill: fillOf(cs.backgroundColor), stroke: strokeOf(cs.borderTopColor), stroke_width: 1, dash: '',
        });
        const nodeBold = !cls.contains('note') && boldMainTypes.has(figType) ? isMainTextEl : false;
        // 检查内部带 border-top 的分隔区（类图属性栏、状态图内部活动栏）
        const innerDivs = [...el.children].filter((ch) => !ch.classList.contains('tl'));
        if (innerDivs.length > 0) {
          for (const sub of innerDivs) {
            const scs = getComputedStyle(sub);
            const sr = sub.getBoundingClientRect();
            const hasTopSep = parseFloat(scs.borderTopWidth) > 0 && parseColor(scs.borderTopColor) !== 'none';
            if (hasTopSep) {
              const sy = sr.top - oy;
              nodeElems.push({
                kind: 'polyline',
                point_list: [[x, sy], [x + w, sy]],
                fill: 'none', stroke: strokeOf(scs.borderTopColor), stroke_width: 1, dash: '', marker_start: '', marker_end: '',
              });
            }
            const subAlign = scs.textAlign === 'left' ? 'start' : 'middle';
            textElems.push(...collectDomText(sub, ox, oy, { forceAnchor: subAlign, forceBold: hasTopSep ? false : nodeBold }));
          }
        } else {
          const forceAnchor = cls.contains('note') ? 'start' : 'middle';
          textElems.push(...collectDomText(el, ox, oy, { forceAnchor, forceBold: nodeBold }));
        }
        continue;
      }

      // 6) 标签与标题 .lbl / .ttl
      if (cls.contains('lbl') || cls.contains('ttl')) {
        const bg = cls.contains('lbl') ? '#ffffff' : '';
        const anchor = cs.textAlign === 'left' ? 'start' : cs.textAlign === 'right' ? 'end' : 'middle';
        textElems.push(...collectDomText(el, ox, oy, { bg, forceAnchor: anchor }));
        continue;
      }
    }

    // 处理边界框与折线（edgeSegMap）
    const edgePolylines = [];
    for (const [edgeKey, segs] of edgeSegMap.entries()) {
      // 泳道池外框 g-__pool、组件分组框与用例图系统边界、部署图的框 g-*、时序片段外框 f\d+ → 合并 4 边为透明矩形
      // （部署图的外部边界四边是虚线，矩形也是虚线）
      if (/^(g-|f\d+$)/.test(edgeKey) && segs.length === 4) {
        const xs = segs.flatMap((s) => [s.p1[0], s.p2[0]]);
        const ys = segs.flatMap((s) => [s.p1[1], s.p2[1]]);
        const rx0 = Math.min(...xs), ry0 = Math.min(...ys);
        const rx1 = Math.max(...xs), ry1 = Math.max(...ys);
        bgElems.push({
          kind: 'rect', x: rx0, y: ry0, w: rx1 - rx0, h: ry1 - ry0, rx: 0,
          fill: 'none', stroke: segs[0].color, stroke_width: 1, dash: segs.some((s) => s.dashed) ? '5 4' : '',
        });
        continue;
      }
      // 泳道分隔线 / 片段顶角 / 片段虚线分隔
      if (/^(lane-|f\d+[ts])/.test(edgeKey)) {
        for (const s of segs) {
          bgElems.push({
            kind: 'polyline', point_list: [s.p1, s.p2],
            fill: 'none', stroke: s.color, stroke_width: 1,
            dash: s.dashed ? '5 4' : '', marker_start: '', marker_end: '',
          });
        }
        continue;
      }

      // 将同一连线的多段正交线段拼接成有序点列
      const dashed = segs.some((s) => s.dashed);
      const pts = stitchSegments(segs);
      const decl = edgeDeclMap.get(edgeKey);
      if (decl) {
        // 写明了线端：从 data-from 的节点画到 data-to 的节点，有符号的一端延到尖端，挂上写明的 marker
        orientFrom(pts, decl);
        const tipOf = (text) => text.split(',').map(Number).map((value, index) => value + containerOffset[index]);
        const markerOf = (name) => (name && name !== 'none' ? name : '');
        if (markerOf(decl.start)) pts[0] = tipOf(decl.tipStart);
        if (markerOf(decl.end)) pts[pts.length - 1] = tipOf(decl.tipEnd);
        edgePolylines.push({
          edgeKey, kind: 'polyline', point_list: pts, fill: 'none', stroke: segs[0].color, stroke_width: 1,
          dash: dashed ? '5 4' : '', marker_start: markerOf(decl.start), marker_end: markerOf(decl.end), declared: true,
        });
        continue;
      }
      edgePolylines.push({
        edgeKey,
        kind: 'polyline',
        point_list: pts,
        fill: 'none',
        stroke: segs[0].color,
        stroke_width: 1,
        dash: dashed ? '5 4' : '',
        marker_start: '',
        marker_end: '',
      });
    }

    /** 把拼好的折线掉过头来，让它从 data-from 的节点出发（自连线两端是同一个节点，不动）。 */
    function orientFrom(pts, decl) {
      if (decl.from === decl.to) return;
      const fromEl = figEl.querySelector(`.node[data-id="${CSS.escape(decl.from)}"]`);
      if (!fromEl) return;
      const fr = fromEl.getBoundingClientRect();
      const box = { x1: fr.left - ox, y1: fr.top - oy, x2: fr.right - ox, y2: fr.bottom - oy };
      const gap = (p) => Math.hypot(Math.max(box.x1 - p[0], 0, p[0] - box.x2), Math.max(box.y1 - p[1], 0, p[1] - box.y2));
      if (gap(pts[pts.length - 1]) < gap(pts[0])) pts.reverse();
    }

    // 识别线端符号集合
    const markers = [];

    // a) 先配对实心菱形（两个 .ah 背靠背紧贴，方向相反）
    const oppositeDir = { right: 'left', left: 'right', down: 'up', up: 'down' };
    for (let i = 0; i < rawArrows.length; i += 1) {
      if (rawArrows[i].used) continue;
      for (let j = i + 1; j < rawArrows.length; j += 1) {
        if (rawArrows[j].used) continue;
        const a = rawArrows[i], b = rawArrows[j];
        if (oppositeDir[a.dir] === b.dir && dist(a.back, b.back) <= 2.5) {
          a.used = true;
          b.used = true;
          markers.push({ type: 'filled-diamond', tips: [a.tip, b.tip] });
          break;
        }
      }
    }
    // 剩余单个 .ah 为实心三角
    for (const a of rawArrows) {
      if (!a.used) {
        a.used = true;
        markers.push({ type: 'filled-triangle', tip: a.tip, back: a.back });
      }
    }

    // b) 识别 .sl 组成的线端，照 lineEnd 的画法：空心菱形是首尾相接围成一圈的四笔（尖端→侧角→后角→侧角→尖端），
    //    开口箭头、空心三角是从同一个尖端画出的两笔（空心三角另有一条封底的短 .ln）；端点重合（SAME_POINT 以内）才算一组，
    //    挤在一起的几个符号不会凑成一个。凑不成组的单笔（片段标签折角、注释折角）原样输出
    const SAME_POINT = 0.75;
    for (let i = 0; i < rawSlants.length; i += 1) {
      if (rawSlants[i].used) continue;
      const first = rawSlants[i];
      const ring = [first];
      while (ring.length < 4) {
        const tail = ring[ring.length - 1].p2;
        const next = rawSlants.find((sl) => !sl.used && !ring.includes(sl) && dist(sl.p1, tail) <= SAME_POINT);
        if (!next) break;
        ring.push(next);
      }
      const mate = rawSlants.find((sl) => sl !== first && !sl.used && dist(sl.p1, first.p1) <= SAME_POINT);
      let cluster = [first];
      if (ring.length === 4 && dist(ring[3].p2, first.p1) <= SAME_POINT) cluster = ring;
      else if (mate) cluster = [first, mate];
      for (const sl of cluster) sl.used = true;
      if (cluster.length === 4) {
        // 空心菱形：找对角线两端点（距离最远的一对顶点或水平/竖直轴向两端）
        const verts = cluster.map((c) => c.p1);
        let bestPair = [verts[0], verts[2]];
        let bestD = 0;
        for (let u = 0; u < verts.length; u += 1) {
          for (let v = u + 1; v < verts.length; v += 1) {
            const d = dist(verts[u], verts[v]);
            if (d > bestD) { bestD = d; bestPair = [verts[u], verts[v]]; }
          }
        }
        markers.push({ type: 'hollow-diamond', tips: bestPair });
      } else if (cluster.length === 2) {
        // 两笔从同一个尖端画出：尖端是共同的起点，两个底端点是各自的终点
        const [a, b] = cluster;
        const tip = a.p1, o1 = a.p2, o2 = b.p2;
        const baseMid = [(o1[0] + o2[0]) / 2, (o1[1] + o2[1]) / 2];
        // 检查是否存在封底的短 .ln
        const baseLn = looseShortLns.find((ln) => !ln.used &&
          ((dist(ln.p1, o1) <= 3 && dist(ln.p2, o2) <= 3) || (dist(ln.p1, o2) <= 3 && dist(ln.p2, o1) <= 3)));
        if (baseLn) {
          baseLn.used = true;
          markers.push({ type: 'hollow-triangle', tip, back: baseMid });
        } else {
          markers.push({ type: 'open-arrow', tip, back: baseMid });
        }
      } else {
        // 单独斜线（例如片段标签折角、注释折角），放进 nodeElems 确保绘制在节点框之上可见
        for (const sl of cluster) {
          nodeElems.push({
            kind: 'polyline', point_list: [sl.p1, sl.p2],
            fill: 'none', stroke: sl.color, stroke_width: 1, dash: '', marker_start: '', marker_end: '',
          });
        }
      }
    }

    // 剩余未消耗的孤立 .ln 作为普通线条保留
    for (const ln of looseShortLns) {
      if (!ln.used) {
        bgElems.push({
          kind: 'polyline', point_list: [ln.p1, ln.p2],
          fill: 'none', stroke: ln.color, stroke_width: 1, dash: '', marker_start: '', marker_end: '',
        });
      }
    }

    // 将识别出的 marker 绑定到对应的折线端点并延伸端点至尖端（贴合节点框边）：
    // 先量出每个符号到每个端点的距离（6 像素以内），由近到远一一配对，一个端点只挂一个符号；写明了线端的折线不参与
    const pairList = [];
    markers.forEach((mk, index) => {
      for (const pl of edgePolylines) {
        if (pl.declared) continue;
        const startPt = pl.point_list[0];
        const endPt = pl.point_list[pl.point_list.length - 1];
        for (const [isStart, pt] of [[true, startPt], [false, endPt]]) {
          let d = Infinity;
          let targetTip = null;
          if (mk.tips) {
            // 菱形：哪一端贴近折线端点，另一端就是贴着节点框的尖端
            const d0 = dist(pt, mk.tips[0]);
            const d1 = dist(pt, mk.tips[1]);
            if (d0 <= d1) { d = d0; targetTip = mk.tips[1]; }
            else { d = d1; targetTip = mk.tips[0]; }
          } else if (mk.type === 'open-arrow') {
            d = dist(pt, mk.tip);
            targetTip = mk.tip;
          } else {
            // filled-triangle / hollow-triangle：折线末端停在 back 附近（或略微插进 1px）
            d = Math.min(dist(pt, mk.back), dist(pt, mk.tip));
            targetTip = mk.tip;
          }
          if (d <= 6) pairList.push({ d, index, pl, isStart, targetTip, type: mk.type });
        }
      }
    });
    pairList.sort((a, b) => a.d - b.d || a.index - b.index);
    const markerBound = new Set();
    const endBound = new Set();
    for (const { index, pl, isStart, targetTip, type } of pairList) {
      if (markerBound.has(index) || endBound.has(`${pl.edgeKey}:${isStart}`)) continue;
      markerBound.add(index);
      endBound.add(`${pl.edgeKey}:${isStart}`);
      if (isStart) {
        pl.point_list[0] = targetTip;
        pl.marker_start = type;
      } else {
        pl.point_list[pl.point_list.length - 1] = targetTip;
        pl.marker_end = type;
      }
    }

    return {
      width,
      height,
      view_box: `0 0 ${width} ${height}`,
      element_list: [...bgElems, ...nodeElems, ...edgePolylines, ...textElems],
    };
  }

  /** 将同属一条正交连线的多段线段按端点连接拼成单条有序折线。 */
  function stitchSegments(segs) {
    if (segs.length === 1) return [segs[0].p1, segs[0].p2];
    // 先将邻近点聚类成图顶点，再从度数为 1 的端点出发遍历
    const remaining = segs.map((s) => [s.p1, s.p2]);
    // 找度数为 1 的起始点
    const allPts = remaining.flat();
    let startIdx = 0;
    let startPt = remaining[0][0];
    for (let i = 0; i < remaining.length; i += 1) {
      for (const end of [0, 1]) {
        const p = remaining[i][end];
        const deg = allPts.filter((q) => dist(p, q) <= 2.5).length;
        if (deg === 1) {
          startIdx = i;
          startPt = p;
          break;
        }
      }
    }
    const used = new Array(remaining.length).fill(false);
    used[startIdx] = true;
    const firstSeg = remaining[startIdx];
    const pts = dist(startPt, firstSeg[0]) <= dist(startPt, firstSeg[1])
      ? [firstSeg[0], firstSeg[1]]
      : [firstSeg[1], firstSeg[0]];

    for (let step = 1; step < remaining.length; step += 1) {
      const tail = pts[pts.length - 1];
      let best = -1, bestD = Infinity, flip = false;
      for (let i = 0; i < remaining.length; i += 1) {
        if (used[i]) continue;
        const d0 = dist(tail, remaining[i][0]);
        const d1 = dist(tail, remaining[i][1]);
        if (d0 < bestD) { bestD = d0; best = i; flip = false; }
        if (d1 < bestD) { bestD = d1; best = i; flip = true; }
      }
      if (best < 0) break;
      used[best] = true;
      const seg = remaining[best];
      // 拐角交点取精确正交交点（对齐水平/竖直坐标）
      const nextPt = flip ? seg[0] : seg[1];
      const connPt = flip ? seg[1] : seg[0];
      if (Math.abs(pts[pts.length - 2][0] - tail[0]) < 1.5) {
        // 前一段是竖线，当前段是横线
        pts[pts.length - 1] = [tail[0], connPt[1]];
      } else {
        pts[pts.length - 1] = [connPt[0], tail[1]];
      }
      pts.push(nextPt);
    }
    return pts;
  }

  /* ==================== 模式 2：纯 HTML+CSS 层次框图（.diagram 无 svg） ==================== */
  function collectLayerDiagram(diagEl) {
    const rootRect = diagEl.getBoundingClientRect();
    const ox = rootRect.left;
    const oy = rootRect.top;
    const width = Math.round(rootRect.width);
    const height = Math.round(rootRect.height);
    const elements = [];

    function walkDom(el) {
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) <= 0.01) return;
      const r = el.getBoundingClientRect();
      if (r.width <= 0 || r.height <= 0) return;
      const x = r.left - ox;
      const y = r.top - oy;
      const w = r.width;
      const h = r.height;
      const cls = el.classList;

      // 圆柱数据源（.cylinder 含 ::before 顶面椭圆，合并输出为原生双椭圆弧单形状圆柱）
      if (cls.contains('cylinder')) {
        const beforeCs = getComputedStyle(el, '::before');
        const capH = parseFloat(beforeCs.height) || 20;
        const capTop = parseFloat(beforeCs.top);
        const topOff = Number.isFinite(capTop) ? capTop : -(capH / 2);
        const bw = parseFloat(cs.borderLeftWidth) || 1;
        const stroke = parseColor(cs.borderLeftColor) || '#000000';
        const fill = parseColor(cs.backgroundColor);
        elements.push({
          kind: 'cylinder',
          x,
          y: y + topOff,
          w,
          h: h - topOff,
          cap_h: capH,
          fill: fill === 'none' ? '#ffffff' : fill,
          stroke,
          stroke_width: bw,
          dash: '',
        });
        elements.push(...collectDomText(el, ox, oy, { forceAnchor: 'middle', forceBold: true }));
        return;
      }

      // 层标题框 .layer-name：使用无框承载框吸收居中文字（底色照画出来的取：黑白图透明，用了主题时是浅色），
      // 仅对 CSS 实际有边框的一侧画分隔线（避免与外层 .layer 边框双线叠加）
      if (cls.contains('layer-name')) {
        elements.push({
          kind: 'rect', x, y, w, h, rx: 0,
          fill: parseColor(cs.backgroundColor), stroke: 'none', stroke_width: 0, dash: '',
        });
        const bwT = parseFloat(cs.borderTopWidth) || 0;
        const bwR = parseFloat(cs.borderRightWidth) || 0;
        const bwB = parseFloat(cs.borderBottomWidth) || 0;
        const bwL = parseFloat(cs.borderLeftWidth) || 0;
        if (bwR > 0 && parseColor(cs.borderRightColor) !== 'none') {
          const sx = x + w - bwR / 2;
          elements.push({ kind: 'polyline', point_list: [[sx, y], [sx, y + h]], fill: 'none', stroke: parseColor(cs.borderRightColor), stroke_width: bwR, dash: '', marker_start: '', marker_end: '' });
        }
        if (bwB > 0 && parseColor(cs.borderBottomColor) !== 'none') {
          const sy = y + h - bwB / 2;
          elements.push({ kind: 'polyline', point_list: [[x, sy], [x + w, sy]], fill: 'none', stroke: parseColor(cs.borderBottomColor), stroke_width: bwB, dash: '', marker_start: '', marker_end: '' });
        }
        if (bwL > 0 && parseColor(cs.borderLeftColor) !== 'none') {
          const sx = x + bwL / 2;
          elements.push({ kind: 'polyline', point_list: [[sx, y], [sx, y + h]], fill: 'none', stroke: parseColor(cs.borderLeftColor), stroke_width: bwL, dash: '', marker_start: '', marker_end: '' });
        }
        if (bwT > 0 && parseColor(cs.borderTopColor) !== 'none') {
          const sy = y + bwT / 2;
          elements.push({ kind: 'polyline', point_list: [[x, sy], [x + w, sy]], fill: 'none', stroke: parseColor(cs.borderTopColor), stroke_width: bwT, dash: '', marker_start: '', marker_end: '' });
        }
        elements.push(...collectDomText(el, ox, oy, { forceAnchor: 'middle', forceBold: true }));
        return;
      }

      // 原子框、侧栏纯框（主文字统一加粗）
      if (cls.contains('atom') || cls.contains('side-box')) {
        const bw = parseFloat(cs.borderTopWidth) || 1;
        const stroke = parseColor(cs.borderTopColor) || '#000000';
        const fill = parseColor(cs.backgroundColor);
        const rx = parseFloat(cs.borderTopLeftRadius) || 0;
        elements.push({
          kind: 'rect', x, y, w, h, rx,
          fill: fill === 'none' ? '#ffffff' : fill, stroke, stroke_width: bw, dash: '',
        });
        elements.push(...collectDomText(el, ox, oy, { forceAnchor: 'middle', forceBold: true }));
        return;
      }

      if (cls.contains('support') || cls.contains('zone-name')) {
        elements.push(...collectDomText(el, ox, oy, { forceAnchor: 'middle' }));
        return;
      }

      // 容器框（.layer / .zone 等有四边边框的盒模型）
      if (el !== diagEl) {
        const bwT = parseFloat(cs.borderTopWidth) || 0;
        const bwR = parseFloat(cs.borderRightWidth) || 0;
        const bwB = parseFloat(cs.borderBottomWidth) || 0;
        const bwL = parseFloat(cs.borderLeftWidth) || 0;
        const scT = parseColor(cs.borderTopColor);
        const bg = parseColor(cs.backgroundColor);
        if (bwT > 0 && bwR > 0 && bwB > 0 && bwL > 0 && scT !== 'none') {
          const dashed = cs.borderTopStyle === 'dashed' ? '5 4' : '';
          const rx = parseFloat(cs.borderTopLeftRadius) || 0;
          elements.push({
            kind: 'rect', x, y, w, h, rx,
            fill: bg === 'none' ? '#ffffff' : bg, stroke: scT, stroke_width: bwT, dash: dashed,
          });
        }
      }

      for (const child of el.children) walkDom(child);
    }

    walkDom(diagEl);
    return {
      width,
      height,
      view_box: `0 0 ${width} ${height}`,
      element_list: elements,
    };
  }

  /* ==================== 模式 3：内嵌 <svg> 图源（部署图 / Mermaid SVG） ==================== */
  function collectSvg(svg) {
    const SKIP = new Set(['defs', 'marker', 'clipPath', 'mask', 'pattern', 'symbol', 'style', 'title', 'desc', 'linearGradient', 'radialGradient', 'metadata']);
    const rootInv = svg.getScreenCTM().inverse();
    const tempPath = document.createElementNS(SVG_NS, 'path');
    tempPath.setAttribute('visibility', 'hidden');
    svg.appendChild(tempPath);
    const elements = [];

    function toRoot(el) { return rootInv.multiply(el.getScreenCTM()); }
    function applyM(m, x, y) { return [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]; }
    function mScale(m) { return Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)); }

    function inferMarkerType(markerEl, id) {
      const stripped = id.replace(/^mermaid-\d+[_-]/, '');
      if (KNOWN_MARKERS[stripped]) return KNOWN_MARKERS[stripped];
      if (KNOWN_MARKERS[id]) return KNOWN_MARKERS[id];
      const child = markerEl.firstElementChild;
      if (!child) return 'filled-triangle';
      const tag = child.tagName.toLowerCase();
      if (tag === 'circle' || tag === 'ellipse') return 'filled-circle';
      const cs = getComputedStyle(child);
      const fill = parseColor(cs.fill, 1);
      const d = (child.getAttribute('d') || '').toLowerCase();
      if (fill === 'none') return 'open-arrow';
      const isWhite = fill === '#ffffff';
      const vertexCount = (d.match(/[ml]/g) || []).length;
      if (vertexCount >= 4) return isWhite ? 'hollow-diamond' : 'filled-diamond';
      return isWhite ? 'hollow-triangle' : 'filled-triangle';
    }

    function resolveMarker(el, attrName, scale) {
      const val = el.getAttribute(attrName);
      if (!val || val === 'none') return null;
      const id = val.replace(/^url\(["']?#/, '').replace(/["']?\)$/, '');
      const marker = svg.querySelector('#' + CSS.escape(id));
      if (!marker || !marker.firstElementChild) return { type: 'filled-triangle', tip_length: 0 };
      const type = inferMarkerType(marker, id);
      const vb = marker.viewBox.baseVal;
      const unit = marker.markerUnits.baseVal === 1 ? 1 : (parseFloat(getComputedStyle(el).strokeWidth) || 1);
      const ratio = vb && vb.width > 0 ? marker.markerWidth.baseVal.value / vb.width : 1;
      const factor = unit * ratio * scale;
      const box = marker.firstElementChild.getBBox();
      const refX = marker.refX.baseVal.value;
      if (type === 'filled-circle') {
        return { type, radius: (box.width / 2) * factor, fill: parseColor(getComputedStyle(marker.firstElementChild).fill, 1) };
      }
      const reverse = attrName === 'marker-start' && marker.getAttribute('orient') === 'auto-start-reverse';
      const tip = attrName === 'marker-end' || reverse ? box.x + box.width - refX : refX - box.x;
      return { type, tip_length: Math.max(0, tip) * factor };
    }

    function paintStyle(el, scale) {
      const cs = getComputedStyle(el);
      const op = parseFloat(cs.opacity) || 1;
      const sw = (parseFloat(cs.strokeWidth) || 0) * scale;
      const dashRaw = cs.strokeDasharray;
      let dash = '';
      if (dashRaw && dashRaw !== 'none') {
        const arr = dashRaw.split(/[\s,]+/).filter(Boolean).map((v) => +(parseFloat(v) * scale).toFixed(2));
        if (arr.some((v) => v > 0)) dash = arr.join(' ');
      }
      return {
        fill: parseColor(cs.fill, op * parseFloat(cs.fillOpacity)),
        stroke: sw > 0 ? parseColor(cs.stroke, op * parseFloat(cs.strokeOpacity)) : 'none',
        stroke_width: +sw.toFixed(2),
        dash,
      };
    }

    /** 按 SVG path 规范将含多个 M/m 子路径的 d 字符串拆分为独立子路径，并转换相对 m 起点为绝对坐标。 */
    function splitSvgSubpaths(d) {
      const subpaths = [];
      let cur = [];
      let cx = 0, cy = 0, sx = 0, sy = 0;
      let i = 0;
      const n = d.length;
      const numRe = /^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?/;
      const skipWs = () => {
        while (i < n && /[\s,]/.test(d[i])) i += 1;
      };
      const readNum = () => {
        skipWs();
        const m = d.slice(i).match(numRe);
        if (!m) return null;
        i += m[0].length;
        return parseFloat(m[0]);
      };
      const readFlag = () => {
        skipWs();
        if (i < n && (d[i] === '0' || d[i] === '1')) {
          const v = Number(d[i]);
          i += 1;
          return v;
        }
        return readNum();
      };
      const hasMoreArgs = () => {
        skipWs();
        return i < n && !/[A-Za-z]/.test(d[i]);
      };

      let cmd = '';
      while (i < n) {
        skipWs();
        if (i >= n) break;
        if (/[A-Za-z]/.test(d[i])) {
          cmd = d[i];
          i += 1;
        }
        if (!cmd) break;
        const u = cmd.toUpperCase();
        const rel = cmd !== u;
        if (u === 'Z') {
          cur.push('Z');
          cx = sx; cy = sy;
          subpaths.push(cur.join(' '));
          cur = [];
          cmd = '';
          continue;
        }
        if (u === 'M') {
          const x0 = readNum(), y0 = readNum();
          if (x0 === null || y0 === null) break;
          if (cur.length) subpaths.push(cur.join(' '));
          cx = rel ? cx + x0 : x0;
          cy = rel ? cy + y0 : y0;
          sx = cx; sy = cy;
          cur = [`M ${cx} ${cy}`];
          // SVG 规范：M/m 后续隐式坐标对视作 L/l
          while (hasMoreArgs()) {
            const x1 = readNum(), y1 = readNum();
            if (x1 === null || y1 === null) break;
            cx = rel ? cx + x1 : x1;
            cy = rel ? cy + y1 : y1;
            cur.push(`L ${cx} ${cy}`);
          }
          cmd = rel ? 'l' : 'L';
          continue;
        }
        if (u === 'L' || u === 'T') {
          while (hasMoreArgs()) {
            const x1 = readNum(), y1 = readNum();
            if (x1 === null || y1 === null) break;
            const ax = rel ? cx + x1 : x1, ay = rel ? cy + y1 : y1;
            cur.push(`${u} ${ax} ${ay}`);
            cx = ax; cy = ay;
          }
        } else if (u === 'H') {
          while (hasMoreArgs()) {
            const x1 = readNum();
            if (x1 === null) break;
            cx = rel ? cx + x1 : x1;
            cur.push(`H ${cx}`);
          }
        } else if (u === 'V') {
          while (hasMoreArgs()) {
            const y1 = readNum();
            if (y1 === null) break;
            cy = rel ? cy + y1 : y1;
            cur.push(`V ${cy}`);
          }
        } else if (u === 'C') {
          while (hasMoreArgs()) {
            const a = [readNum(), readNum(), readNum(), readNum(), readNum(), readNum()];
            if (a.some((v) => v === null)) break;
            const pts = rel ? [cx + a[0], cy + a[1], cx + a[2], cy + a[3], cx + a[4], cy + a[5]] : a;
            cur.push(`C ${pts.join(' ')}`);
            cx = pts[4]; cy = pts[5];
          }
        } else if (u === 'S' || u === 'Q') {
          while (hasMoreArgs()) {
            const a = [readNum(), readNum(), readNum(), readNum()];
            if (a.some((v) => v === null)) break;
            const pts = rel ? [cx + a[0], cy + a[1], cx + a[2], cy + a[3]] : a;
            cur.push(`${u} ${pts.join(' ')}`);
            cx = pts[2]; cy = pts[3];
          }
        } else if (u === 'A') {
          while (hasMoreArgs()) {
            const rx = readNum(), ry = readNum(), rot = readNum(), laf = readFlag(), sf = readFlag(), ex = readNum(), ey = readNum();
            if ([rx, ry, rot, laf, sf, ex, ey].some((v) => v === null)) break;
            const ax = rel ? cx + ex : ex, ay = rel ? cy + ey : ey;
            cur.push(`A ${rx} ${ry} ${rot} ${laf} ${sf} ${ax} ${ay}`);
            cx = ax; cy = ay;
          }
        } else {
          break;
        }
      }
      if (cur.length) subpaths.push(cur.join(' '));
      return subpaths.length ? subpaths : [d];
    }

    function sampleSvgPath(d, m) {
      tempPath.setAttribute('d', d);
      const len = tempPath.getTotalLength();
      if (len <= 0) return [];
      const count = Math.min(2000, Math.max(24, Math.ceil(len / 2)));
      const pts = [];
      for (let k = 0; k <= count; k += 1) {
        const p = tempPath.getPointAtLength((len * k) / count);
        pts.push(applyM(m, p.x, p.y));
      }
      return pts;
    }

    function simplifyPts(pts, tol = 0.45) {
      if (pts.length < 3) return pts;
      let idx = 0, maxD = 0;
      const a = pts[0], b = pts[pts.length - 1];
      const dx = b[0] - a[0], dy = b[1] - a[1], denom = dx * dx + dy * dy || 1;
      for (let i = 1; i < pts.length - 1; i += 1) {
        const t = Math.max(0, Math.min(1, ((pts[i][0] - a[0]) * dx + (pts[i][1] - a[1]) * dy) / denom));
        const d = Math.hypot(pts[i][0] - a[0] - t * dx, pts[i][1] - a[1] - t * dy);
        if (d > maxD) { maxD = d; idx = i; }
      }
      if (maxD <= tol) return [a, b];
      return simplifyPts(pts.slice(0, idx + 1), tol).slice(0, -1).concat(simplifyPts(pts.slice(idx), tol));
    }

    function localTransform(el) {
      const t = el.transform && el.transform.baseVal && el.transform.baseVal.consolidate();
      return t ? t.matrix : svg.createSVGMatrix();
    }

    /** 读取 <use> 展开子树节点的样式（显式属性/行内样式优先，否则继承 <use> 父样式）。 */
    function paintStyleFromUse(el, scale, inherited) {
      const attrOrStyle = (prop, attr) => {
        const sv = el.style ? el.style.getPropertyValue(prop) : '';
        if (sv) return sv.trim();
        const av = el.getAttribute(attr || prop);
        if (av !== null) return av.trim();
        return null;
      };
      const cs = getComputedStyle(el);
      const opRaw = attrOrStyle('opacity');
      const op = (opRaw !== null ? parseFloat(opRaw) : 1) * (inherited.opacity ?? 1);
      const fillRaw = attrOrStyle('fill') ?? inherited.fill ?? cs.fill ?? '#000000';
      const fillOpRaw = attrOrStyle('fill-opacity');
      const fillOp = fillOpRaw !== null ? parseFloat(fillOpRaw) : (inherited.fillOpacity ?? 1);
      const strokeRaw = attrOrStyle('stroke') ?? inherited.stroke ?? cs.stroke ?? 'none';
      const strokeOpRaw = attrOrStyle('stroke-opacity');
      const strokeOp = strokeOpRaw !== null ? parseFloat(strokeOpRaw) : (inherited.strokeOpacity ?? 1);
      const swRaw = attrOrStyle('stroke-width');
      const swBase = swRaw !== null ? parseFloat(swRaw) : (inherited.strokeWidth ?? parseFloat(cs.strokeWidth) ?? 1);
      const sw = (Number.isFinite(swBase) ? swBase : 1) * scale;
      const dashRaw = attrOrStyle('stroke-dasharray') ?? inherited.dashRaw ?? 'none';
      let dash = '';
      if (dashRaw && dashRaw !== 'none') {
        const arr = dashRaw.split(/[\s,]+/).filter(Boolean).map((v) => +(parseFloat(v) * scale).toFixed(2));
        if (arr.some((v) => v > 0)) dash = arr.join(' ');
      }
      return {
        fill: parseColor(fillRaw, op * fillOp),
        stroke: sw > 0 ? parseColor(strokeRaw, op * strokeOp) : 'none',
        stroke_width: +sw.toFixed(2),
        dash,
        nextInherited: {
          opacity: op,
          fill: fillRaw,
          fillOpacity: fillOp,
          stroke: strokeRaw,
          strokeOpacity: strokeOp,
          strokeWidth: swBase,
          dashRaw,
        },
      };
    }

    function collectSvgText(el, isHtml) {
      const scale = mScale(toRoot(el));
      const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      const lines = [];
      let anchor = '';
      for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        const parent = node.parentElement;
        if (!parent) continue;
        const cs = getComputedStyle(parent);
        if (cs.display === 'none' || cs.visibility === 'hidden') continue;
        const size = (parseFloat(cs.fontSize) || 12) * scale;
        const color = parseColor(isHtml ? cs.color : cs.fill, 1);
        const bold = parseInt(cs.fontWeight, 10) >= 600 || cs.fontWeight === 'bold';
        for (let k = 0; k < node.data.length; k += 1) {
          const ch = node.data[k];
          if (ch === '\n' || ch === '\r') continue;
          const range = document.createRange();
          range.setStart(node, k);
          range.setEnd(node, k + 1);
          const r = range.getBoundingClientRect();
          if (r.width === 0 && r.height === 0) continue;
          const c0 = new DOMPoint(r.left, r.top).matrixTransform(rootInv);
          const c1 = new DOMPoint(r.right, r.bottom).matrixTransform(rootInv);
          const item = {
            ch: /\s/.test(ch) ? ' ' : ch,
            left: Math.min(c0.x, c1.x),
            right: Math.max(c0.x, c1.x),
            cy: (c0.y + c1.y) / 2,
            size,
            color: color === 'none' ? '#000000' : color,
            bold,
          };
          if (item.ch === ' ') {
            if (lines.length) lines[lines.length - 1].chars.push(item);
            continue;
          }
          if (!anchor) {
            const rawAlign = isHtml ? cs.textAlign : cs.textAnchor;
            anchor = { center: 'middle', middle: 'middle', right: 'end', end: 'end' }[rawAlign] || 'start';
          }
          const last = lines[lines.length - 1];
          if (last && Math.abs(item.cy - last.cy) <= 0.55 * size) last.chars.push(item);
          else lines.push({ cy: item.cy, chars: [item] });
        }
      }
      const line_list = lines.map((ln) => {
        const s = ln.chars.filter((c) => c.ch !== ' ');
        const first = s[0];
        return {
          text: ln.chars.map((c) => c.ch).join('').replace(/\s+/g, ' ').trim(),
          left: Math.min(...s.map((c) => c.left)),
          right: Math.max(...s.map((c) => c.right)),
          center: s.reduce((sum, c) => sum + c.cy, 0) / s.length,
          size: Math.max(...s.map((c) => c.size)),
          color: first.color,
          bold: first.bold,
        };
      }).filter((ln) => ln.text);
      return line_list.length ? { kind: 'text', anchor: anchor || 'start', bg: '', line_list } : null;
    }

    function emitSvgShape(ch, m, style) {
      const tag = ch.tagName;
      const scale = mScale(m);
      if (style.fill === 'none' && style.stroke === 'none') return;
      if (tag === 'rect') {
        const x = ch.x.baseVal.value, y = ch.y.baseVal.value;
        const w = ch.width.baseVal.value, h = ch.height.baseVal.value;
        if (w < 0.5 || h < 0.5) return;
        const [x0, y0] = applyM(m, x, y);
        const [x1, y1] = applyM(m, x + w, y + h);
        const rx = (ch.rx.baseVal.value || ch.ry.baseVal.value) * scale;
        elements.push({ kind: 'rect', x: Math.min(x0, x1), y: Math.min(y0, y1), w: Math.abs(x1 - x0), h: Math.abs(y1 - y0), rx, ...style });
      } else if (tag === 'circle' || tag === 'ellipse') {
        const cx = ch.cx.baseVal.value, cy = ch.cy.baseVal.value;
        const rx = tag === 'circle' ? ch.r.baseVal.value : ch.rx.baseVal.value;
        const ry = tag === 'circle' ? ch.r.baseVal.value : ch.ry.baseVal.value;
        if (rx <= 0 || ry <= 0) return;
        const [nx, ny] = applyM(m, cx, cy);
        elements.push({ kind: 'ellipse', cx: nx, cy: ny, rx: rx * Math.hypot(m.a, m.b), ry: ry * Math.hypot(m.c, m.d), ...style });
      } else if (tag === 'polygon') {
        const pts = [...ch.points].map((p) => applyM(m, p.x, p.y));
        if (pts.length >= 3) elements.push({ kind: 'polygon', point_list: pts, ...style });
      } else if (tag === 'line' || tag === 'polyline') {
        const pts = tag === 'line'
          ? [applyM(m, ch.x1.baseVal.value, ch.y1.baseVal.value), applyM(m, ch.x2.baseVal.value, ch.y2.baseVal.value)]
          : [...ch.points].map((p) => applyM(m, p.x, p.y));
        const ms = resolveMarker(ch, 'marker-start', scale);
        const me = resolveMarker(ch, 'marker-end', scale);
        elements.push({
          kind: 'polyline', point_list: pts, ...style, fill: 'none',
          marker_start: ms && ms.type !== 'filled-circle' ? ms.type : '',
          marker_end: me && me.type !== 'filled-circle' ? me.type : '',
        });
      } else if (tag === 'path') {
        const d = ch.getAttribute('d') || '';
        const subpaths = splitSvgSubpaths(d);
        const ms = resolveMarker(ch, 'marker-start', scale);
        const me = resolveMarker(ch, 'marker-end', scale);
        for (let si = 0; si < subpaths.length; si += 1) {
          const subD = subpaths[si];
          const closed = /[zZ]\s*$/.test(subD.trim());
          const sampled = sampleSvgPath(subD, m);
          if (sampled.length < 2) continue;
          const pts = simplifyPts(sampled);
          if (closed || (style.fill !== 'none' && dist(pts[0], pts[pts.length - 1]) <= 2)) {
            elements.push({ kind: 'polygon', point_list: pts, ...style });
          } else {
            // 开放但带填充的路径（如圆柱 U 形底弧）：先保留无框填充底，再输出开放描边折线
            if (style.fill !== 'none' && pts.length >= 3) {
              elements.push({ kind: 'polygon', point_list: pts, fill: style.fill, stroke: 'none', stroke_width: 0, dash: '' });
            }
            if (style.stroke !== 'none') {
              elements.push({
                kind: 'polyline', point_list: pts, ...style, fill: 'none',
                marker_start: si === 0 && ms && ms.type !== 'filled-circle' ? ms.type : '',
                marker_end: si === subpaths.length - 1 && me && me.type !== 'filled-circle' ? me.type : '',
              });
            }
          }
        }
      }
    }

    function walkUseTarget(node, parentM, inherited, depth, visited) {
      if (!node || depth > 8) return;
      const tag = node.tagName;
      if (SKIP.has(tag) && tag !== 'symbol') return;
      const cs = getComputedStyle(node);
      if (cs.display === 'none' || cs.visibility === 'hidden') return;
      const m = parentM.multiply(localTransform(node));
      const scale = mScale(m);
      const stInfo = paintStyleFromUse(node, scale, inherited);
      const cleanStyle = { fill: stInfo.fill, stroke: stInfo.stroke, stroke_width: stInfo.stroke_width, dash: stInfo.dash };
      if (tag === 'g' || tag === 'a' || tag === 'switch' || tag === 'symbol') {
        for (const child of node.children) {
          walkUseTarget(child, m, stInfo.nextInherited, depth + 1, visited);
        }
        return;
      }
      if (tag === 'use') {
        expandUse(node, m, stInfo.nextInherited, depth + 1, visited);
        return;
      }
      emitSvgShape(node, m, cleanStyle);
    }

    function expandUse(useEl, baseM, inherited, depth, visited) {
      const href = useEl.getAttribute('href') || useEl.getAttributeNS('http://www.w3.org/1999/xlink', 'href') || '';
      if (!href.startsWith('#')) return;
      const refId = href.slice(1);
      if (!refId || visited.has(refId)) return;
      const refEl = svg.querySelector('#' + CSS.escape(refId));
      if (!refEl) return;
      const ux = useEl.x && useEl.x.baseVal ? useEl.x.baseVal.value : 0;
      const uy = useEl.y && useEl.y.baseVal ? useEl.y.baseVal.value : 0;
      let m = baseM.translate(ux, uy);
      if (refEl.tagName === 'symbol' && refEl.viewBox && refEl.viewBox.baseVal && refEl.viewBox.baseVal.width > 0) {
        const vb = refEl.viewBox.baseVal;
        const uw = useEl.width && useEl.width.baseVal && useEl.width.baseVal.value > 0 ? useEl.width.baseVal.value : vb.width;
        const uh = useEl.height && useEl.height.baseVal && useEl.height.baseVal.value > 0 ? useEl.height.baseVal.value : vb.height;
        m = m.scale(uw / vb.width, uh / vb.height).translate(-vb.x, -vb.y);
      }
      const nextVisited = new Set(visited);
      nextVisited.add(refId);
      walkUseTarget(refEl, m, inherited, depth + 1, nextVisited);
    }

    function walkSvg(el) {
      for (const ch of el.children) {
        const tag = ch.tagName;
        if (SKIP.has(tag) || ch === tempPath) continue;
        const cs = getComputedStyle(ch);
        if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) <= 0.01) continue;
        if (tag === 'g' || tag === 'a' || tag === 'switch') {
          walkSvg(ch);
          continue;
        }
        if (tag === 'use') {
          const m = toRoot(ch);
          const inherited = {
            opacity: parseFloat(cs.opacity) || 1,
            fill: ch.getAttribute('fill') || cs.fill || '#000000',
            fillOpacity: parseFloat(cs.fillOpacity) || 1,
            stroke: ch.getAttribute('stroke') || cs.stroke || 'none',
            strokeOpacity: parseFloat(cs.strokeOpacity) || 1,
            strokeWidth: parseFloat(ch.getAttribute('stroke-width') || cs.strokeWidth) || 1,
            dashRaw: ch.getAttribute('stroke-dasharray') || cs.strokeDasharray || 'none',
          };
          expandUse(ch, m, inherited, 0, new Set());
          continue;
        }
        if (tag === 'text' || tag === 'foreignObject') {
          const t = collectSvgText(ch, tag === 'foreignObject');
          if (t) elements.push(t);
          continue;
        }
        const m = toRoot(ch);
        const scale = mScale(m);
        const style = paintStyle(ch, scale);
        emitSvgShape(ch, m, style);
      }
    }

    walkSvg(svg);
    tempPath.remove();
    const vb = svg.getAttribute('viewBox');
    const bounds = svg.getBoundingClientRect();
    let w = Math.round(bounds.width), h = Math.round(bounds.height);
    if (vb) {
      const parts = vb.trim().split(/[\s,]+/).map(Number);
      if (parts.length === 4) { w = parts[2]; h = parts[3]; }
    }
    return { width: w, height: h, view_box: vb || `0 0 ${w} ${h}`, element_list: elements };
  }

  // 自动选择最匹配的根图元容器
  const svgInDiagram = document.querySelector('.diagram svg') || document.querySelector('svg');
  const figureEl = document.querySelector('.figure');
  const diagramEl = document.querySelector('.diagram');

  if (figureEl && !svgInDiagram) return { mode: 'css-figure', ...collectCssFigure(figureEl) };
  if (svgInDiagram) return { mode: 'svg', ...collectSvg(svgInDiagram) };
  if (diagramEl) return { mode: 'layer-diagram', ...collectLayerDiagram(diagramEl) };
  throw new Error('页面中未找到 .figure、.diagram 或 <svg> 图容器');
}

function fmt(v) { return String(+Number(v).toFixed(2)); }
function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }

function paintAttrs(el) {
  let s = ` fill="${el.fill}" stroke="${el.stroke}"`;
  if (el.stroke !== 'none') s += ` stroke-width="${fmt(el.stroke_width || 1)}"`;
  if (el.stroke !== 'none' && el.dash) s += ` stroke-dasharray="${el.dash}"`;
  return s;
}

function elementToSvgXml(el) {
  const pts = (list) => list.map((p) => `${fmt(p[0])},${fmt(p[1])}`).join(' ');
  if (el.kind === 'rect') {
    const rx = el.rx > 0 ? ` rx="${fmt(el.rx)}"` : '';
    return `<rect x="${fmt(el.x)}" y="${fmt(el.y)}" width="${fmt(el.w)}" height="${fmt(el.h)}"${rx}${paintAttrs(el)}/>`;
  }
  if (el.kind === 'cylinder') {
    const rx = el.w / 2;
    const ry = (el.cap_h || 16) / 2;
    const x0 = el.x, x1 = el.x + el.w;
    const yTop = el.y + ry, yBot = el.y + el.h - ry;
    const bodyD = `M ${fmt(x0)} ${fmt(yTop)} L ${fmt(x0)} ${fmt(yBot)} A ${fmt(rx)} ${fmt(ry)} 0 0 0 ${fmt(x1)} ${fmt(yBot)} L ${fmt(x1)} ${fmt(yTop)} A ${fmt(rx)} ${fmt(ry)} 0 0 0 ${fmt(x0)} ${fmt(yTop)} Z`;
    const rimD = `M ${fmt(x0)} ${fmt(yTop)} A ${fmt(rx)} ${fmt(ry)} 0 0 0 ${fmt(x1)} ${fmt(yTop)}`;
    return `<g data-shape="cylinder" data-x="${fmt(el.x)}" data-y="${fmt(el.y)}" data-w="${fmt(el.w)}" data-h="${fmt(el.h)}" data-cap-h="${fmt(el.cap_h || 16)}"${paintAttrs(el)}><path d="${bodyD}"${paintAttrs(el)}/><path d="${rimD}" fill="none" stroke="${el.stroke}" stroke-width="${fmt(el.stroke_width || 1)}"/></g>`;
  }
  if (el.kind === 'ellipse') {
    return `<ellipse cx="${fmt(el.cx)}" cy="${fmt(el.cy)}" rx="${fmt(el.rx)}" ry="${fmt(el.ry)}"${paintAttrs(el)}/>`;
  }
  if (el.kind === 'polygon') {
    return `<polygon points="${pts(el.point_list)}"${paintAttrs(el)}/>`;
  }
  if (el.kind === 'polyline') {
    let mk = '';
    if (el.marker_start) mk += ` marker-start="url(#${el.marker_start})"`;
    if (el.marker_end) mk += ` marker-end="url(#${el.marker_end})"`;
    return `<polyline points="${pts(el.point_list)}"${paintAttrs(el)}${mk}/>`;
  }
  if (el.kind === 'text') {
    const lineAttrs = (ln) => {
      const x = { middle: (ln.left + ln.right) / 2, end: ln.right }[el.anchor] ?? ln.left;
      const y = ln.center + BASELINE_OFFSET * ln.size;
      return { x, y, attrs: ` font-size="${fmt(ln.size)}" fill="${ln.color}" font-weight="${ln.bold ? 'bold' : 'normal'}"` };
    };
    const first = lineAttrs(el.line_list[0]);
    const bg = el.bg ? ` paint-order="stroke" stroke="${el.bg}" stroke-width="4" stroke-linejoin="round"` : '';
    const tspans = el.line_list.map((ln) => {
      const a = lineAttrs(ln);
      return `<tspan x="${fmt(a.x)}" y="${fmt(a.y)}"${a.attrs}>${esc(ln.text)}</tspan>`;
    });
    return `<text x="${fmt(first.x)}" y="${fmt(first.y)}" text-anchor="${el.anchor}"${first.attrs}${bg}>${tspans.join('')}</text>`;
  }
  return '';
}

/**
 * 给浏览器预览的六个箭头：挂了箭头的线都是同一种颜色时画成这种颜色，否则画成黑色。
 * 转换脚本只认线上写的箭头名字，不看这里画的颜色（../../doc-output/references/static-svg.md 第 5 节）。
 * @param {object[]} element_list 图元
 * @returns {string} <marker> 们
 */
function previewMarkerDefs(element_list) {
  const color_set = new Set(element_list.filter((el) => el.kind === 'polyline' && (el.marker_start || el.marker_end)).map((el) => el.stroke));
  const color = color_set.size === 1 ? [...color_set][0] : '#000000';
  return PREVIEW_MARKER_DEFS.split('#000000').join(color);
}

function buildStaticHtml(title, data) {
  const body = data.element_list.map(elementToSvgXml).filter(Boolean).join('\n  ');
  return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>${esc(title)}</title>
<style>
  body { margin: 0; padding: 16px; background: #fff; font-family: "PingFang SC", "Microsoft YaHei", sans-serif; }
  svg { display: block; background: #fff; font-family: "PingFang SC", "Microsoft YaHei", sans-serif; }
</style>
</head>
<body data-rendered="1">
<div class="diagram">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="${esc(data.view_box)}" width="${fmt(data.width)}" height="${fmt(data.height)}">
  <defs>${previewMarkerDefs(data.element_list)}</defs>
  ${body}
</svg>
</div>
</body>
</html>
`;
}

/** 页面里各张图的 id：不互相嵌套的 .figure / .diagram，没有 id 的记空字符串（在浏览器里执行） */
function diagramIdList() {
  return [...document.querySelectorAll('.figure, .diagram')]
    .filter((el) => !el.parentElement || !el.parentElement.closest('.figure, .diagram'))
    .map((el) => el.id || '');
}

function collectInputFiles(inputPath, keyword) {
  const resolved = path.resolve(inputPath);
  if (!fs.existsSync(resolved)) {
    console.error(`错误：找不到输入路径 ${resolved}`);
    process.exit(2);
  }
  if (fs.statSync(resolved).isFile()) return [resolved];
  return fs.readdirSync(resolved)
    .filter((f) => /\.html?$/i.test(f) && (!keyword || f.includes(keyword)))
    .sort()
    .map((f) => path.join(resolved, f));
}

async function main() {
  const [inputArg, outDirArg, keyword] = process.argv.slice(2);
  if (!inputArg || !outDirArg) {
    console.error('用法：node export-html-to-svg.mjs <输入.html或目录> <输出静态SVG目录> [文件名关键字]');
    process.exit(2);
  }
  const files = collectInputFiles(inputArg, keyword);
  if (!files.length) {
    console.error('错误：未找到匹配的 .html 图源文件');
    process.exit(2);
  }
  const outDir = path.resolve(outDirArg);
  fs.mkdirSync(outDir, { recursive: true });

  const browser = await launchBrowser();
  const failures = [];
  const skipped = [];
  try {
    const context = await browser.newContext({ viewport: { width: 1600, height: 1200 }, deviceScaleFactor: 2 });
    const page = await context.newPage();
    // 多图页面要核对它的单图页面：另开一个标签页读单图页面里有几张图、图 id 是什么，读过的记下
    const probe = await context.newPage();
    const idCache = new Map();
    const idListOf = async (filePath) => {
      if (!idCache.has(filePath)) {
        await probe.goto(pathToFileURL(filePath).href, { waitUntil: 'load' });
        idCache.set(filePath, await probe.evaluate(diagramIdList));
      }
      return idCache.get(filePath);
    };
    for (const filePath of files) {
      const name = path.basename(filePath);
      try {
        await page.goto(pathToFileURL(filePath).href, { waitUntil: 'load' });
        await page.evaluate(() => document.fonts.ready);
        const idList = await page.evaluate(diagramIdList);
        idCache.set(filePath, idList);
        if (idList.length > 1) {
          // 单图页面：这次输入里以图 id 命名、只有一张图、那张图的 id 就是文件名的页面
          const byStem = new Map(files.filter((f) => f !== filePath).map((f) => [path.basename(f, path.extname(f)), f]));
          const missing = [];
          const singles = [];
          for (const [i, id] of idList.entries()) {
            const single = id && byStem.get(id);
            if (!single) {
              missing.push(id || `第 ${i + 1} 张（没有 id）`);
              continue;
            }
            const ids = await idListOf(single);
            if (ids.length === 1 && ids[0] === id) {
              singles.push(path.basename(single));
            } else {
              missing.push(`${id}（${path.basename(single)} ${ids.length === 1 ? `里的图 id 是 ${ids[0] || '空的'}` : `里有 ${ids.length} 张图`}）`);
            }
          }
          if (missing.length) {
            throw new Error(`多图页面，缺这些图的单图页面：${missing.join('、')}。`
              + '每张图要有一个以图 id 命名、只放这张图的单图页面（层次框图用 gen-layers.mjs --split 出），与它一起压平');
          }
          skipped.push(name);
          console.log(`跳过 ${name}: 多图页面，其中 ${idList.length} 张图都有同名的单图页面（${singles.join('、')}），由它们压平`);
          continue;
        }
        const title = (await page.title()) || path.basename(filePath, path.extname(filePath));
        const data = await page.evaluate(collectInBrowser);
        const outHtml = buildStaticHtml(title, data);
        const outPath = path.join(outDir, name);
        fs.writeFileSync(outPath, outHtml, 'utf-8');
        console.log(`${name} [${data.mode}] -> ${fmt(data.width)}x${fmt(data.height)} (${data.element_list.length} 图元)`);
      } catch (err) {
        failures.push(`${name}: ${err.message}`);
        console.error(`失败 ${name}: ${err.message}`);
      }
    }
  } finally {
    await browser.close();
  }

  if (failures.length) {
    console.error(`共 ${failures.length} 个文件导出失败`);
    process.exit(1);
  }
  const skipNote = skipped.length ? `，跳过 ${skipped.length} 个多图页面` : '';
  console.log(`导出完成：共 ${files.length - skipped.length} 个静态 SVG → ${outDir}${skipNote}`);
}

main();
