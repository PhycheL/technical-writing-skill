#!/usr/bin/env node
/**
 * 截图与自检：用本机 Chrome 打开目录里每个 .html，把图本体（.figure）截成同名 .png（2 倍像素密度），
 * 打印每张图的宽高，并在浏览器里逐项检查，有问题逐条报出：
 * - 文字越出所在的框、被图的边界截断、一行文字意外折行；
 * - 节点互相重叠、连线穿过节点、两条连线叠成一条（用例的椭圆按椭圆查，参与者按人形与名字查）；
 * - 标签压住节点、别的标签或连线；
 * - 写明了线端的图（用例图、部署图）另查三项：每条线的两端（有箭头的看箭头尖）落在所连元素的轮廓上，没碰到、穿进去都报
 *   （参与者一端落在人形外侧留白的边上）；不同线的箭头互相压住；线和线上的标签进了与两端都无关的框；
 * - 图宽超过 1100 像素，或宽高比大于 2.2；
 * - 图中出现不在放行清单里的英文单词（«actor» 这类构造型不算）。
 *
 * 用法：node <技能目录>/scripts/render-figures.mjs <html 目录> [文件名关键字] [--allow 词,词] [--sheet <对照图目录>] [--per-sheet 4]
 * 处理目录里的全部 .html（不进子目录），给了关键字时只处理文件名含它的；关键字可以以“-”开头，如 -s1-。PNG 与 HTML 同目录同名。
 * --allow 追加放行的英文词（项目自己的词、行业词）；--sheet 把本次截的图拼成对照图（每页 --per-sheet 张，取 4、5、6 之一，缺省 4），写到给定目录。
 * 在任何目录下运行都行，相对路径按当前目录解析。
 *
 * Playwright 的查找（lib/launch-browser.mjs）：设了环境变量 FIGURE_PLAYWRIGHT_DIR 时先找它指向的目录，没设时先找
 * 系统临时目录下的 figure-playwright；之后都接着找当前目录及其下一级子目录；都找不到时报错，并给出在系统临时目录安装 playwright-core 的命令。
 * 浏览器用本机安装的 Chrome，可用环境变量 FIGURE_BROWSER_CHANNEL 换成别的通道。
 *
 * 有问题时以退出码 1 结束，截图与对照图照常生成；参数不对、找不到 Playwright 或浏览器时以退出码 2 结束。
 */
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';
import { launchBrowser } from './lib/launch-browser.mjs';

const MAX_WIDTH = 1100;
const MAX_ASPECT = 2.2;
const SHEET_COLUMNS = 2;
const SHEET_WIDTH = 2400;

/** 放行的英文：换个项目也常见的通行缩写、格式与产品名、UML 片段关键字；项目自己的词用 --allow 追加 */
const ALLOWED_WORD_LIST = [
  'TCP', 'UDP', 'CRC', 'XML', 'ID', 'CPU', 'PNG', 'SVG', 'PDF', 'JSON', 'Word', 'Excel',
  'UML', 'IP', 'IPv4', 'IPv6', 'HTTP', 'HTTPS', 'CSV', 'alt', 'opt', 'loop',
];

const USAGE = '用法：node <技能目录>/scripts/render-figures.mjs <html 目录> [文件名关键字] [--allow 词,词] [--sheet <对照图目录>] [--per-sheet 4～6]';
const OPTION_MAP = { allow: { type: 'string', default: '' }, sheet: { type: 'string' }, 'per-sheet': { type: 'string', default: '4' } };

/**
 * 读命令行参数。文件名关键字可以以“-”开头（如 -s1-）：本脚本只有“--”开头的选项，单个“-”开头、又不是选项取值的参数
 * 都当关键字。照惯例在它前面加“--”也行。
 * @param {string[]} arg_list 命令行参数
 * @returns {{ values: object, positionals: string[] }} 选项与位置参数
 */
function readArgs(arg_list) {
  const value_option_list = Object.keys(OPTION_MAP).map((name) => `--${name}`);
  const dash_map = new Map();
  const safe_list = arg_list.map((arg, index) => {
    if (!/^-[^-]/.test(arg) || value_option_list.includes(arg_list[index - 1])) return arg;
    const stand_in = `\u0000${dash_map.size}`;
    dash_map.set(stand_in, arg);
    return stand_in;
  });
  const { values, positionals } = parseArgs({ args: safe_list, allowPositionals: true, options: OPTION_MAP });
  return { values, positionals: positionals.map((arg) => dash_map.get(arg) ?? arg) };
}

let parsed;
try {
  parsed = readArgs(process.argv.slice(2));
} catch (error) {
  console.error(`${error.message}\n${USAGE}`);
  process.exit(2);
}
const { values, positionals } = parsed;
const [html_dir, keyword = ''] = positionals;
const per_sheet = Number(values['per-sheet']);
if (!html_dir || positionals.length > 2 || !(Number.isInteger(per_sheet) && per_sheet >= 4 && per_sheet <= 6)) {
  console.error(USAGE);
  process.exit(2);
}
const allowed_word_list = [...ALLOWED_WORD_LIST, ...values.allow.split(',').map((word) => word.trim()).filter(Boolean)];

/**
 * 在页面里检查图本体（在浏览器中执行）。
 * @param {string[]} allowed_list 放行的英文词
 * @returns {{ width: number, height: number, problem_list: string[] }} 宽高与问题
 */
function inspectFigure(allowed_list) {
  const figure = document.querySelector('.figure');
  if (!figure) return { width: 0, height: 0, problem_list: ['页面里没有 .figure'] };
  const origin = figure.getBoundingClientRect();
  const problem_list = [];
  const rectOf = (element) => {
    const rect = element.getBoundingClientRect();
    return { x1: rect.left - origin.left, y1: rect.top - origin.top, x2: rect.right - origin.left, y2: rect.bottom - origin.top };
  };
  const shrink = (rect, by) => ({ x1: rect.x1 + by, y1: rect.y1 + by, x2: rect.x2 - by, y2: rect.y2 - by });
  const overlap = (a, b) => Math.min(a.x2, b.x2) - Math.max(a.x1, b.x1) > 0.5 && Math.min(a.y2, b.y2) - Math.max(a.y1, b.y1) > 0.5;
  // 矩形与椭圆（以外接矩形给出）是否相交：矩形上离椭圆中心最近的点落在椭圆里
  const overlapEllipse = (rect, ellipse) => {
    const [a, b] = [(ellipse.x2 - ellipse.x1) / 2, (ellipse.y2 - ellipse.y1) / 2];
    const [cx, cy] = [ellipse.x1 + a, ellipse.y1 + b];
    const dx = Math.max(rect.x1 - cx, 0, cx - rect.x2) / a;
    const dy = Math.max(rect.y1 - cy, 0, cy - rect.y2) / b;
    return dx * dx + dy * dy < 1;
  };
  const nameOf = (element) => {
    const text = element.textContent.trim().replace(/\s+/g, ' ');
    return text ? `“${text.slice(0, 16)}”` : element.dataset.id ? `“${element.dataset.id}”` : '（无文字）';
  };
  const text_list = [...figure.querySelectorAll('.node, .lbl, .ttl')].filter((element) => element.textContent.trim());

  // 文字越出框、意外折行：横向看字形的范围，纵向看行框（字形框比行高高，不能拿来比）
  // 用例的椭圆按椭圆查：文字范围的四个角都要落在椭圆里
  for (const element of text_list) {
    const box = element.getBoundingClientRect();
    const range = document.createRange();
    range.selectNodeContents(element);
    const rect_list = [...range.getClientRects()].filter((rect) => rect.width > 0);
    const line_rect_list = [...element.querySelectorAll('.tl')].map((line) => line.getBoundingClientRect());
    if (!rect_list.length || !line_rect_list.length) continue;
    const left = Math.min(...rect_list.map((rect) => rect.left));
    const right = Math.max(...rect_list.map((rect) => rect.right));
    const top = Math.min(...line_rect_list.map((rect) => rect.top));
    const bottom = Math.max(...line_rect_list.map((rect) => rect.bottom));
    const [a, b] = [box.width / 2, box.height / 2];
    const corner_out = ([x, y]) => ((x - box.left - a) / a) ** 2 + ((y - box.top - b) / b) ** 2 > 1;
    const outside = element.dataset.shape === 'ellipse'
      ? [[left, top], [right, top], [left, bottom], [right, bottom]].some(corner_out)
      : left < box.left - 0.5 || right > box.right + 0.5 || top < box.top - 0.5 || bottom > box.bottom + 0.5;
    if (outside) {
      problem_list.push(`文字越出框：${nameOf(element)}（文字 ${Math.round(right - left)}×${Math.round(bottom - top)}，框 ${Math.round(box.width)}×${Math.round(box.height)}）`);
    }
    for (const line of element.querySelectorAll('.tl')) {
      const line_range = document.createRange();
      line_range.selectNodeContents(line);
      if (new Set([...line_range.getClientRects()].map((rect) => Math.round(rect.top))).size > 1) problem_list.push(`意外折行：${nameOf(line)}`);
    }
  }

  // 被图的边界截断
  const width = origin.width;
  const height = origin.height;
  for (const element of figure.querySelectorAll('.node, .lbl, .ttl, .ln, .ah, .sl')) {
    const rect = rectOf(element);
    if (rect.x1 < -0.5 || rect.y1 < -0.5 || rect.x2 > width + 0.5 || rect.y2 > height + 0.5) problem_list.push(`超出图的边界、被截断：${nameOf(element)}`);
  }

  // 节点重叠
  const node_list = [...figure.querySelectorAll('.node')].map((element) => ({ element, rect: rectOf(element) }));
  for (let i = 0; i < node_list.length; i += 1) {
    for (let j = i + 1; j < node_list.length; j += 1) {
      if (overlap(node_list[i].rect, node_list[j].rect)) problem_list.push(`节点重叠：${nameOf(node_list[i].element)} 与 ${nameOf(node_list[j].element)}`);
    }
  }

  // 连线压进节点时算穿过：椭圆按椭圆；参与者按人形与名字两块（人形四周的空白里可以有线，线停在人形外侧）
  const unionOf = (rect_list) => ({
    x1: Math.min(...rect_list.map((rect) => rect.x1)),
    y1: Math.min(...rect_list.map((rect) => rect.y1)),
    x2: Math.max(...rect_list.map((rect) => rect.x2)),
    y2: Math.max(...rect_list.map((rect) => rect.y2)),
  });
  const actorParts = (element) => {
    const figure_rect = unionOf([...element.querySelectorAll('[data-part="figure"]')].map(rectOf));
    const range = document.createRange();
    range.selectNodeContents(element.querySelector('[data-part="text"]'));
    const glyph = unionOf([...range.getClientRects()].filter((rect) => rect.width > 0).map((rect) => ({ x1: rect.left - origin.left, y1: 0, x2: rect.right - origin.left, y2: 0 })));
    const lines = unionOf([...element.querySelectorAll('.tl')].map(rectOf));
    return [figure_rect, { x1: glyph.x1, y1: lines.y1, x2: glyph.x2, y2: lines.y2 }];
  };
  const crossesNode = (rect, node) => {
    const shape = node.element.dataset.shape;
    if (shape === 'ellipse') return overlapEllipse(rect, shrink(node.rect, 1.5));
    if (shape === 'actor') return actorParts(node.element).some((part) => overlap(rect, shrink(part, 1.5)));
    return overlap(rect, shrink(node.rect, 1.5));
  };

  // 连线穿过节点、两条线叠成一条（生命线与注释折角除外）
  const line_list = [...figure.querySelectorAll('.ln')]
    .filter((element) => !element.classList.contains('ll') && !element.classList.contains('fold'))
    .map((element) => ({ element, rect: rectOf(element), edge: element.dataset.edge || '' }));
  for (const line of line_list) {
    for (const node of node_list) {
      if (crossesNode(line.rect, node)) problem_list.push(`连线穿过节点：${nameOf(node.element)}`);
    }
  }
  for (let i = 0; i < line_list.length; i += 1) {
    for (let j = i + 1; j < line_list.length; j += 1) {
      const [a, b] = [line_list[i], line_list[j]];
      if (a.edge && a.edge === b.edge) continue;
      const a_horizontal = a.rect.x2 - a.rect.x1 > a.rect.y2 - a.rect.y1;
      const b_horizontal = b.rect.x2 - b.rect.x1 > b.rect.y2 - b.rect.y1;
      if (a_horizontal !== b_horizontal) continue;
      const same_line = a_horizontal ? Math.abs(a.rect.y1 - b.rect.y1) < 1.5 : Math.abs(a.rect.x1 - b.rect.x1) < 1.5;
      const shared = a_horizontal ? Math.min(a.rect.x2, b.rect.x2) - Math.max(a.rect.x1, b.rect.x1) : Math.min(a.rect.y2, b.rect.y2) - Math.max(a.rect.y1, b.rect.y1);
      if (same_line && shared > 2) problem_list.push(`两条线叠在一起（${Math.round(shared)} 像素）：在 ${a_horizontal ? `y=${Math.round(a.rect.y1)}` : `x=${Math.round(a.rect.x1)}`} 处`);
    }
  }

  // 标签压住节点、别的标签、连线或箭头
  const label_list = [...figure.querySelectorAll('.lbl, .ttl')].map((element) => ({ element, rect: rectOf(element) }));
  const mark_list = [...line_list, ...[...figure.querySelectorAll('.ah, .sl')].map((element) => ({ element, rect: rectOf(element) }))];
  for (let i = 0; i < label_list.length; i += 1) {
    const label = label_list[i];
    for (const node of node_list) if (overlap(label.rect, shrink(node.rect, 1))) problem_list.push(`标签压住节点：${nameOf(label.element)} 压住 ${nameOf(node.element)}`);
    for (let j = i + 1; j < label_list.length; j += 1) if (overlap(label.rect, label_list[j].rect)) problem_list.push(`标签互相压住：${nameOf(label.element)} 与 ${nameOf(label_list[j].element)}`);
    for (const mark of mark_list) if (overlap(shrink(label.rect, 0.5), mark.rect)) problem_list.push(`标签压线：${nameOf(label.element)}`);
  }

  // 写明了线端的图：线端、箭头、框
  problem_list.push(...inspectDeclaredEdges());

  /**
   * 用例图、部署图的线：第一段上写着两端的节点（data-from、data-to），符号的各笔带 data-head-of，标签带 data-label-of，
   * 框的四边是 data-edge 为 g-<框> 的线、标题带 data-title-of。
   * @returns {string[]} 问题
   */
  function inspectDeclaredEdges() {
    const first_list = [...figure.querySelectorAll('.ln[data-from]')];
    if (!first_list.length) return [];
    const TOLERANCE = 1.5;
    const found = [];
    const distance = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
    const gapTo = (point, rect) => Math.hypot(Math.max(rect.x1 - point[0], 0, point[0] - rect.x2), Math.max(rect.y1 - point[1], 0, point[1] - rect.y2));
    const nodeOf = (id) => figure.querySelector(`.node[data-id="${CSS.escape(id)}"]`);
    const textOf = (element) => (element ? element.textContent.trim().replace(/\s+/g, '') : '');
    // 线段的两端点（线宽的中线上）
    const endsOf = (element) => {
      const rect = rectOf(element);
      if (rect.x2 - rect.x1 >= rect.y2 - rect.y1) return [[rect.x1, (rect.y1 + rect.y2) / 2], [rect.x2, (rect.y1 + rect.y2) / 2]];
      return [[(rect.x1 + rect.x2) / 2, rect.y1], [(rect.x1 + rect.x2) / 2, rect.y2]];
    };
    // 符号：同一条线同一端的各笔合成一个外接矩形
    const head_map = new Map();
    for (const element of figure.querySelectorAll('[data-head-of]')) {
      const key = element.dataset.headOf;
      head_map.set(key, head_map.has(key) ? unionOf([head_map.get(key), rectOf(element)]) : rectOf(element));
    }
    // 框：四条边合成矩形；标题的字
    const frame_map = new Map();
    for (const element of figure.querySelectorAll('.ln[data-edge^="g-"]')) {
      const key = element.dataset.edge;
      frame_map.set(key, frame_map.has(key) ? unionOf([frame_map.get(key), rectOf(element)]) : rectOf(element));
    }
    const frameName = (key) => `“${textOf(figure.querySelector(`.ttl[data-title-of="${CSS.escape(key)}"]`)) || key.slice(2)}”`;
    const inside = (rect, frame) => rect.x1 >= frame.x1 - 0.5 && rect.x2 <= frame.x2 + 0.5 && rect.y1 >= frame.y1 - 0.5 && rect.y2 <= frame.y2 + 0.5;

    /**
     * 沿进线方向，线端离所连元素的轮廓还差多远：正数是没碰到，负数是穿进去；线偏到轮廓以外（沿线碰不到它）时为 null。
     * @param {Element} element 节点
     * @param {number[]} point 线端（有箭头时是箭头尖）
     * @param {boolean} horizontal 线是横着进来的
     * @param {number} sign 进来的方向：横线 1 向右、-1 向左；竖线 1 向下、-1 向上
     * @returns {number|null} 像素
     */
    function contourGap(element, point, horizontal, sign) {
      const box = rectOf(element);
      const [along, across] = horizontal ? [point[0], point[1]] : [point[1], point[0]];
      let low;
      let high;
      if (element.dataset.shape === 'ellipse') {
        const [center, half, center_across, half_across] = horizontal
          ? [(box.x1 + box.x2) / 2, (box.x2 - box.x1) / 2, (box.y1 + box.y2) / 2, (box.y2 - box.y1) / 2]
          : [(box.y1 + box.y2) / 2, (box.y2 - box.y1) / 2, (box.x1 + box.x2) / 2, (box.x2 - box.x1) / 2];
        const ratio = (across - center_across) / half_across;
        if (Math.abs(ratio) >= 1) return null;
        [low, high] = [center - half * Math.sqrt(1 - ratio * ratio), center + half * Math.sqrt(1 - ratio * ratio)];
      } else if (element.dataset.shape === 'actor') {
        // 连线停在人形外侧留白的边上（data-port，相对节点框），沿边的范围是人形本身
        const [left, top, right, bottom] = element.dataset.port.split(',').map(Number);
        const port = { x1: box.x1 + left, y1: box.y1 + top, x2: box.x1 + right, y2: box.y1 + bottom };
        const figure_rect = unionOf([...element.querySelectorAll('[data-part="figure"]')].map(rectOf));
        const [from, to] = horizontal ? [figure_rect.y1, figure_rect.y2] : [figure_rect.x1, figure_rect.x2];
        if (across < from - 1 || across > to + 1) return null;
        [low, high] = horizontal ? [port.x1, port.x2] : [port.y1, port.y2];
      } else if (element.classList.contains('cyl')) {
        // 圆柱：节点框是身子（上沿在顶面椭圆的中线），顶面是后面紧跟的 .cap；上下两端按椭圆弧
        const cap = rectOf(element.nextElementSibling);
        const radius = (cap.y2 - cap.y1) / 2;
        if (horizontal) {
          if (across < box.y1 || across > box.y2 - radius) return null;
          [low, high] = [box.x1, box.x2];
        } else {
          const ratio = (across - (box.x1 + box.x2) / 2) / ((box.x2 - box.x1) / 2);
          if (Math.abs(ratio) >= 1) return null;
          const bulge = radius * Math.sqrt(1 - ratio * ratio);
          [low, high] = [cap.y1 + radius - bulge, box.y2 - radius + bulge];
        }
      } else {
        const [from, to] = horizontal ? [box.y1, box.y2] : [box.x1, box.x2];
        if (across < from || across > to) return null;
        [low, high] = horizontal ? [box.x1, box.x2] : [box.y1, box.y2];
      }
      return sign > 0 ? low - along : along - high;
    }

    const edge_list = [];
    for (const first of first_list) {
      const key = first.dataset.edge;
      const name = `${first.dataset.from} → ${first.dataset.to}`;
      const segment_list = [...figure.querySelectorAll(`.ln[data-edge="${CSS.escape(key)}"]`)];
      const end_list = segment_list.map(endsOf);
      const point_list = end_list.flat();
      // 不与别的线段端点相接的两个端点，各带着它所在线段的另一端（用来定进线方向）
      const free_list = [];
      for (const [a, b] of end_list) {
        for (const [point, other] of [[a, b], [b, a]]) if (point_list.filter((item) => distance(item, point) <= 1).length === 1) free_list.push([point, other]);
      }
      edge_list.push({ key, name, first, segment_list });
      if (free_list.length !== 2) {
        found.push(`连线断开或绕成了圈：${name}`);
        continue;
      }
      const from_element = nodeOf(first.dataset.from);
      const to_element = nodeOf(first.dataset.to);
      if (!from_element || !to_element) continue;
      // 离 data-from 节点近的一端是起点
      if (first.dataset.from !== first.dataset.to && gapTo(free_list[1][0], rectOf(from_element)) < gapTo(free_list[0][0], rectOf(from_element))) free_list.reverse();
      for (const [[point, other], element, end] of [[free_list[0], from_element, 'start'], [free_list[1], to_element, 'end']]) {
        const horizontal = Math.abs(point[0] - other[0]) >= Math.abs(point[1] - other[1]);
        const sign = horizontal ? Math.sign(point[0] - other[0]) : Math.sign(point[1] - other[1]);
        const head = head_map.get(`${key}:${end}`);
        let contact = point;
        if (head) {
          if (gapTo(point, head) > 1) found.push(`连线没接上箭头：${name}`);
          contact = horizontal ? [sign > 0 ? head.x2 : head.x1, point[1]] : [point[0], sign > 0 ? head.y2 : head.y1];
        }
        const gap = contourGap(element, contact, horizontal, sign);
        const what = `${name} 的${end === 'start' ? '起点' : '终点'}`;
        if (gap === null) found.push(`连线没碰到节点：${what}偏到${nameOf(element)}的轮廓以外`);
        else if (gap > TOLERANCE) found.push(`连线没碰到节点：${what}离${nameOf(element)}还有 ${Math.round(gap)} 像素`);
        else if (gap < -TOLERANCE) found.push(`连线穿进节点：${what}进了${nameOf(element)} ${Math.round(-gap)} 像素`);
      }
    }

    // 不同线的箭头互相压住
    const head_list = [...head_map.entries()];
    const nameByKey = new Map(edge_list.map((edge) => [edge.key, edge.name]));
    for (let i = 0; i < head_list.length; i += 1) {
      for (let j = i + 1; j < head_list.length; j += 1) {
        const [[key_a, rect_a], [key_b, rect_b]] = [head_list[i], head_list[j]];
        const [edge_a, edge_b] = [key_a.split(':')[0], key_b.split(':')[0]];
        if (edge_a !== edge_b && overlap(rect_a, rect_b)) found.push(`箭头互相压住：${nameByKey.get(edge_a) || edge_a} 与 ${nameByKey.get(edge_b) || edge_b}`);
      }
    }

    // 线和线上的标签不进与两端都无关的框（两端各自所在的框才能穿出）
    for (const edge of edge_list) {
      const end_rect_list = [edge.first.dataset.from, edge.first.dataset.to].map(nodeOf).filter(Boolean).map(rectOf);
      const label = figure.querySelector(`.lbl[data-label-of="${CSS.escape(edge.key)}"]`);
      for (const [frame_key, frame] of frame_map) {
        if (end_rect_list.some((rect) => inside(rect, frame))) continue;
        const interior = shrink(frame, 1.5);
        if (edge.segment_list.some((element) => overlap(rectOf(element), interior))) found.push(`连线进了无关的框：${edge.name} 进了框${frameName(frame_key)}`);
        if (label && overlap(rectOf(label), interior)) found.push(`标签进了无关的框：${nameOf(label)}（${edge.name}）进了框${frameName(frame_key)}`);
      }
    }
    return found;
  }

  // 尺寸
  if (width > 1100) problem_list.push(`图宽 ${Math.round(width)}，超过 1100`);
  if (width / height > 2.2) problem_list.push(`宽高比 ${(width / height).toFixed(2)}，大于 2.2`);

  // 英文词：去掉 «…» 构造型后找
  const plain = [...figure.querySelectorAll('.tl')].map((element) => element.textContent.replace(/«[^»]*»/g, ' ')).join('\n');
  const word_set = new Set();
  for (const match of plain.matchAll(/[A-Za-z][A-Za-z0-9_]*(?:\+\+|#)?/g)) if (!allowed_list.includes(match[0])) word_set.add(match[0]);
  if (word_set.size) problem_list.push(`不在放行清单里的英文：${[...word_set].join('、')}（确需保留时用 --allow 追加）`);
  return { width: Math.round(width), height: Math.round(height), problem_list: [...new Set(problem_list)] };
}

const dir = path.resolve(html_dir);
if (!fs.existsSync(dir) || !fs.statSync(dir).isDirectory()) {
  console.error(`找不到目录 ${html_dir}`);
  process.exit(2);
}
const html_list = fs
  .readdirSync(dir)
  .filter((name) => name.endsWith('.html') && name.includes(keyword))
  .sort();
if (!html_list.length) {
  console.error(`${html_dir} 里没有${keyword ? `含“${keyword}”的` : ''} .html`);
  process.exit(2);
}
let browser;
try {
  browser = await launchBrowser();
} catch (error) {
  console.error(error.message);
  process.exit(2);
}
let problem_count = 0;
const shot_list = [];
try {
  const context = await browser.newContext({ viewport: { width: 1600, height: 1200 }, deviceScaleFactor: 2 });
  const page = await context.newPage();
  for (const html_name of html_list) {
    await page.goto(pathToFileURL(path.join(dir, html_name)).href);
    await page.evaluate(() => document.fonts.ready);
    const report = await page.evaluate(inspectFigure, allowed_word_list);
    const png_path = path.join(dir, html_name.replace(/\.html$/, '.png'));
    if (report.width) {
      await page.locator('.figure').screenshot({ path: png_path });
      shot_list.push(png_path);
    }
    console.log(`${html_name}：${report.width}×${report.height}${report.problem_list.length ? '' : '，没有问题'}`);
    for (const problem of report.problem_list) console.log(`  问题：${problem}`);
    problem_count += report.problem_list.length;
  }

  // 对照图：每页若干张，两列排开，供整体过目
  if (values.sheet && shot_list.length) {
    const sheet_dir = path.resolve(values.sheet);
    fs.mkdirSync(sheet_dir, { recursive: true });
    const sheet_context = await browser.newContext({ viewport: { width: SHEET_WIDTH, height: 1200 }, deviceScaleFactor: 1 });
    const sheet_page = await sheet_context.newPage();
    for (let start = 0; start < shot_list.length; start += per_sheet) {
      const body = shot_list
        .slice(start, start + per_sheet)
        .map((shot_path) => `<figure><figcaption>${path.basename(shot_path)}</figcaption><img src="data:image/png;base64,${fs.readFileSync(shot_path).toString('base64')}"></figure>`)
        .join('');
      await sheet_page.setContent(`<!doctype html><meta charset="utf-8"><style>
        body { margin: 0; background: #fff; font-family: sans-serif; }
        main { display: grid; grid-template-columns: repeat(${SHEET_COLUMNS}, 1fr); gap: 24px; padding: 24px; align-items: start; }
        figure { margin: 0; border: 1px solid #999; } figcaption { background: #eee; font-size: 20px; padding: 4px 8px; }
        img { display: block; max-width: 100%; margin: 12px auto; }
      </style><main>${body}</main>`);
      await sheet_page.waitForFunction(() => [...document.images].every((image) => image.complete && image.naturalWidth > 0));
      const sheet_path = path.join(sheet_dir, `sheet-${start / per_sheet + 1}.png`);
      await sheet_page.locator('main').screenshot({ path: sheet_path });
      console.log(`对照图 ${sheet_path}`);
    }
  }
} finally {
  await browser.close();
}
console.log(problem_count ? `自检：${problem_count} 处问题` : `自检：${html_list.length} 张图都没有问题`);
process.exit(problem_count ? 1 : 0);
