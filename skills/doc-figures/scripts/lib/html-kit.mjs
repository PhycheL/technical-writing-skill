/**
 * 出图用的 HTML 部件：样式表、直线与折线、箭头与菱形、文字行、整页外壳。
 *
 * 坐标约定：线的坐标是线条中心；横线 y=10 占 9.5～10.5 像素。节点框用整数坐标与偶数宽高，
 * 中心落在整数上，从中心引出的线在 2 倍像素密度下正好对齐像素。
 * 图里只有 div 与内嵌样式：线是 1 像素宽的 div，虚线用重复渐变，箭头用边框三角形或旋转的细线。
 *
 * 颜色由“墨色”（ink）定：line 是线和框的颜色，tint 是名称区填的浅色（黑白图为空串，名称区不填色）。
 * 黑白图用 BLACK_INK，写出的 HTML 与不分墨色时逐字节相同；用了主题时由 inkOf 按主题给出，见 figure-theme.mjs。
 */

const FONT_FAMILY = '"PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif';

/** 名称字号与行高 */
export const NAME_SIZE = 15;
export const NAME_LINE = 20;
/** 正文（标签、属性、构造型）字号与行高 */
export const TEXT_SIZE = 14;
export const TEXT_LINE = 18;

/** 箭头与线端的尺寸：长度沿线方向，半宽垂直于线 */
export const HEAD_SIZE = {
  filled: { length: 10, half: 4.5 },
  open: { length: 10, half: 5 },
  hollow: { length: 13, half: 7.5 },
  'diamond-filled': { length: 18, half: 6.5 },
  'diamond-hollow': { length: 18, half: 6.5 },
};

/** 圆柱顶面椭圆的高 */
export const CYLINDER_CAP = 12;

const DIRECTION_VECTOR = { right: [1, 0], left: [-1, 0], down: [0, 1], up: [0, -1] };

const CSS = `
  * { box-sizing: border-box; }
  body { margin: 0; padding: 24px; background: #fff; color: #000; font-family: ${FONT_FAMILY}; }
  /* 页面标题不属于图，截图只截 .figure */
  h1 { font-size: 18px; font-weight: 400; margin: 0 0 16px; }
  .figure { position: relative; background: #fff; color: #000; font-family: ${FONT_FAMILY};
    font-size: ${TEXT_SIZE}px; line-height: ${TEXT_LINE}px; overflow: hidden; }
  .figure div { position: absolute; }
  /* 线：实线为黑底细条，虚线为重复渐变 */
  .figure .ln { background: #000; }
  .figure .ln.dh { background: repeating-linear-gradient(90deg, #000 0 5px, transparent 5px 9px); }
  .figure .ln.dv { background: repeating-linear-gradient(180deg, #000 0 5px, transparent 5px 9px); }
  .figure .sl { height: 1px; background: #000; transform-origin: 0 50%; }
  .figure .ah { width: 0; height: 0; border-style: solid; border-color: transparent; }
  /* 节点、标签与其中的文字行 */
  .figure .node { border: 1px solid #000; background: #fff; display: flex; flex-direction: column;
    align-items: center; justify-content: center; text-align: center; }
  .figure .node div, .figure .lbl div, .figure .ttl div { position: static; }
  .figure .lbl, .figure .ttl { background: #fff; white-space: nowrap; }
  .figure .tl { white-space: nowrap; }
  .figure .t15 { font-size: ${NAME_SIZE}px; line-height: ${NAME_LINE}px; }
  .figure .t14 { font-size: ${TEXT_SIZE}px; line-height: ${TEXT_LINE}px; }
  .figure .b { font-weight: 700; }
  .figure .round { border-radius: 10px; }
  .figure .dot { border-radius: 50%; background: #000; }
`;

/** 黑白图的墨色：线和框是黑的，名称区不填色 */
export const BLACK_INK = Object.freeze({ line: '#000', tint: '' });

/**
 * 按主题给出墨色：没有主题时是 BLACK_INK。
 * @param {{ color: string, tint: string } | null} theme 主题，见 figure-theme.mjs 的 loadTheme
 * @returns {{ line: string, tint: string }} 墨色
 */
export function inkOf(theme) {
  return theme ? { line: theme.color, tint: theme.tint } : BLACK_INK;
}

/**
 * 用了主题时追加在样式表后面的几条：线、斜线、实心圆点和节点的边框改用主题色；字仍是黑色。
 * 节点自己在内嵌样式里写了 border:none 的（菱形、参与者）不受影响。
 * @param {string} line 线和框的颜色
 * @returns {string} 样式
 */
function themeCss(line) {
  return `  /* 主题色：线和框 */
  .figure .ln, .figure .sl, .figure .dot { background: ${line}; }
  .figure .ln.dh { background: repeating-linear-gradient(90deg, ${line} 0 5px, transparent 5px 9px); }
  .figure .ln.dv { background: repeating-linear-gradient(180deg, ${line} 0 5px, transparent 5px 9px); }
  .figure .node { border-color: ${line}; }
`;
}

/**
 * 转义写进 HTML 的文字。
 * @param {string} text 原文
 * @returns {string} 转义后的文字
 */
export function escapeHtml(text) {
  return String(text).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

/**
 * 把数值写成像素：最多保留两位小数。
 * @param {number} value 数值
 * @returns {string} 如 "12.5px"
 */
export function px(value) {
  return `${Math.round(value * 100) / 100}px`;
}

/**
 * 水平线段。
 * @param {number} x1 起点 x
 * @param {number} x2 终点 x
 * @param {number} y 线中心的 y
 * @param {{ dashed?: boolean, edge?: string, cls?: string, attrs?: string }} [option] 虚线、所属连线、附加类名、另加的属性（已转义的 HTML 属性串）
 * @returns {string} HTML 片段
 */
export function hLine(x1, x2, y, option = {}) {
  const left = Math.min(x1, x2);
  const width = Math.abs(x2 - x1);
  const cls = ['ln', option.dashed ? 'dh' : '', option.cls || ''].filter(Boolean).join(' ');
  const edge = option.edge ? ` data-edge="${escapeHtml(option.edge)}"` : '';
  return `<div class="${cls}"${edge}${extraAttrs(option.attrs)} style="left:${px(left)};top:${px(y - 0.5)};width:${px(width)};height:1px"></div>`;
}

/**
 * 竖直线段。
 * @param {number} x 线中心的 x
 * @param {number} y1 起点 y
 * @param {number} y2 终点 y
 * @param {{ dashed?: boolean, edge?: string, cls?: string, attrs?: string }} [option] 虚线、所属连线、附加类名、另加的属性
 * @returns {string} HTML 片段
 */
export function vLine(x, y1, y2, option = {}) {
  const top = Math.min(y1, y2);
  const height = Math.abs(y2 - y1);
  const cls = ['ln', option.dashed ? 'dv' : '', option.cls || ''].filter(Boolean).join(' ');
  const edge = option.edge ? ` data-edge="${escapeHtml(option.edge)}"` : '';
  return `<div class="${cls}"${edge}${extraAttrs(option.attrs)} style="left:${px(x - 0.5)};top:${px(top)};width:1px;height:${px(height)}"></div>`;
}

/**
 * 另加的属性串：有时前面补一个空格，没有时为空。
 * @param {string|undefined} attrs 已转义的 HTML 属性串
 * @returns {string} 属性串
 */
function extraAttrs(attrs) {
  return attrs ? ` ${attrs}` : '';
}

/**
 * 任意方向的细线（箭头的斜边、菱形的边），用旋转的 div 画。
 * @param {number} x1 起点 x
 * @param {number} y1 起点 y
 * @param {number} x2 终点 x
 * @param {number} y2 终点 y
 * @param {string} [attrs] 另加的属性
 * @returns {string} HTML 片段
 */
export function slantLine(x1, y1, x2, y2, attrs) {
  const length = Math.hypot(x2 - x1, y2 - y1);
  const angle = Math.atan2(y2 - y1, x2 - x1);
  return `<div class="sl"${extraAttrs(attrs)} style="left:${px(x1)};top:${px(y1 - 0.5)};width:${px(length)};transform:rotate(${Math.round(angle * 10000) / 10000}rad)"></div>`;
}

/**
 * 正交折线：相邻两点要么同 x 要么同 y。拐角处两段各多画半像素，拐角不缺口；首尾两端不加长。
 * @param {Array<[number, number]>} point_list 折点
 * @param {{ dashed?: boolean, edge?: string, cls?: string, first_attrs?: string }} [option] 虚线、所属连线、附加类名、只加在第一段上的属性
 * @returns {string} HTML 片段
 */
export function polyline(point_list, option = {}) {
  const part_list = [];
  for (let index = 0; index + 1 < point_list.length; index += 1) {
    const [x1, y1] = point_list[index];
    const [x2, y2] = point_list[index + 1];
    const head_ext = index > 0 ? 0.5 : 0;
    const tail_ext = index + 2 < point_list.length ? 0.5 : 0;
    const segment_option = index === 0 && option.first_attrs ? { ...option, attrs: option.first_attrs } : option;
    if (y1 === y2) {
      const sign = x2 >= x1 ? 1 : -1;
      part_list.push(hLine(x1 - sign * head_ext, x2 + sign * tail_ext, y1, segment_option));
    } else {
      const sign = y2 >= y1 ? 1 : -1;
      part_list.push(vLine(x1, y1 - sign * head_ext, y2 + sign * tail_ext, segment_option));
    }
  }
  return part_list.join('');
}

/**
 * 实心三角形（边框三角形），尖端在 (tip_x, tip_y)，指向 direction。
 * @param {number} tip_x 尖端 x
 * @param {number} tip_y 尖端 y
 * @param {string} direction right、left、down、up
 * @param {number} length 沿线长度
 * @param {number} half 半宽
 * @param {string} [attrs] 另加的属性
 * @param {string} [line] 颜色
 * @returns {string} HTML 片段
 */
function filledTriangle(tip_x, tip_y, direction, length, half, attrs, line = BLACK_INK.line) {
  const solid = `${px(length)} solid ${line}`;
  const clear = `${px(half)} solid transparent`;
  const style_map = {
    right: `left:${px(tip_x - length)};top:${px(tip_y - half)};border-width:0;border-left:${solid};border-top:${clear};border-bottom:${clear}`,
    left: `left:${px(tip_x)};top:${px(tip_y - half)};border-width:0;border-right:${solid};border-top:${clear};border-bottom:${clear}`,
    down: `left:${px(tip_x - half)};top:${px(tip_y - length)};border-width:0;border-top:${solid};border-left:${clear};border-right:${clear}`,
    up: `left:${px(tip_x - half)};top:${px(tip_y)};border-width:0;border-bottom:${solid};border-left:${clear};border-right:${clear}`,
  };
  return `<div class="ah"${extraAttrs(attrs)} style="${style_map[direction]}"></div>`;
}

/**
 * 线端符号：实心箭头、开口箭头、空心三角、实心菱形、空心菱形。
 * @param {string} kind filled、open、hollow、diamond-filled、diamond-hollow
 * @param {number} tip_x 尖端 x（贴着节点边框或生命线）
 * @param {number} tip_y 尖端 y
 * @param {string} direction 符号指向：right、left、down、up
 * @param {string} [attrs] 另加在符号每一笔上的属性（如标明它属于哪条线的哪一端）
 * @param {string} [line] 线的颜色：实心的符号用它填（斜线、短线的颜色由样式表定）
 * @returns {{ html: string, stop: number }} HTML 片段；stop 是连线应在离尖端多远处停下
 */
export function lineEnd(kind, tip_x, tip_y, direction, attrs, line = BLACK_INK.line) {
  const { length, half } = HEAD_SIZE[kind];
  const [ux, uy] = DIRECTION_VECTOR[direction];
  const [nx, ny] = [-uy, ux];
  const at = (along, side) => [tip_x - ux * along + nx * side, tip_y - uy * along + ny * side];
  if (kind === 'filled') return { html: filledTriangle(tip_x, tip_y, direction, length, half, attrs, line), stop: length - 1 };
  if (kind === 'open') {
    const [ax, ay] = at(length, half);
    const [bx, by] = at(length, -half);
    return { html: slantLine(tip_x, tip_y, ax, ay, attrs) + slantLine(tip_x, tip_y, bx, by, attrs), stop: 0 };
  }
  if (kind === 'hollow') {
    const [ax, ay] = at(length, half);
    const [bx, by] = at(length, -half);
    const base = ay === by ? hLine(Math.min(ax, bx) - 0.5, Math.max(ax, bx) + 0.5, ay, { attrs }) : vLine(ax, Math.min(ay, by) - 0.5, Math.max(ay, by) + 0.5, { attrs });
    return { html: slantLine(tip_x, tip_y, ax, ay, attrs) + slantLine(tip_x, tip_y, bx, by, attrs) + base, stop: length };
  }
  const [mx, my] = at(length / 2, 0);
  const [backx, backy] = at(length, 0);
  if (kind === 'diamond-filled') {
    const opposite = { right: 'left', left: 'right', down: 'up', up: 'down' }[direction];
    return { html: filledTriangle(tip_x, tip_y, direction, length / 2, half, attrs, line) + filledTriangle(backx, backy, opposite, length / 2, half, attrs, line), stop: length };
  }
  const [ax, ay] = [mx + nx * half, my + ny * half];
  const [bx, by] = [mx - nx * half, my - ny * half];
  return {
    html: slantLine(tip_x, tip_y, ax, ay, attrs) + slantLine(ax, ay, backx, backy, attrs) + slantLine(backx, backy, bx, by, attrs) + slantLine(bx, by, tip_x, tip_y, attrs),
    stop: length,
  };
}

/**
 * 一组文字行的 HTML。
 * @param {Array<{ text: string, size?: number, bold?: boolean }>} line_list 各行
 * @returns {string} HTML 片段
 */
export function textLines(line_list) {
  return line_list
    .map((line) => `<div class="tl ${line.size === NAME_SIZE ? 't15' : 't14'}${line.bold ? ' b' : ''}">${escapeHtml(line.text) || '&nbsp;'}</div>`)
    .join('');
}

/**
 * 圆柱（数据库）：顶面是一个椭圆，底边是半个椭圆。
 * @param {number} left 左
 * @param {number} top 上（顶面椭圆的上沿）
 * @param {number} width 宽
 * @param {number} height 总高
 * @param {Array<{ text: string, size?: number, bold?: boolean }>} line_list 文字行
 * @param {{ line: string }} [ink] 墨色：顶面椭圆的边框用 line
 * @param {string} [fill] 填色：空串时是白底（圆柱本身的白底来自样式表）；名称区的圆柱填浅色
 * @returns {string} HTML 片段
 */
export function cylinderHtml(left, top, width, height, line_list, ink = BLACK_INK, fill = '') {
  const half = CYLINDER_CAP / 2;
  const body_fill = fill ? `;background:${fill}` : '';
  return [
    `<div class="node cyl" style="left:${px(left)};top:${px(top + half)};width:${px(width)};height:${px(height - half)};border-top:none;border-radius:0 0 ${px(width / 2)} ${px(width / 2)} / 0 0 ${px(half)} ${px(half)};padding-top:${px(half)}${body_fill}">${textLines(line_list)}</div>`,
    `<div class="cap" style="left:${px(left)};top:${px(top)};width:${px(width)};height:${px(CYLINDER_CAP)};border:1px solid ${ink.line};border-radius:50%;background:${fill || '#fff'}"></div>`,
  ].join('');
}

/**
 * 整页 HTML：页面标题加图本体。图本体是 .figure，截图只截它。
 * @param {string} title 页面标题（不进图）
 * @param {string} type 图的种类
 * @param {number} width 图宽
 * @param {number} height 图高
 * @param {string} body 图里的元素
 * @param {{ line: string }} [ink] 墨色：不是 BLACK_INK 时在样式表后面追加主题色的几条
 * @returns {string} 完整 HTML
 */
export function pageHtml(title, type, width, height, body, ink = BLACK_INK) {
  return `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>${escapeHtml(title)}</title>
<style>${CSS}${ink === BLACK_INK ? '' : themeCss(ink.line)}</style>
</head>
<body>
<h1>${escapeHtml(title)}</h1>
<div class="figure" data-type="${escapeHtml(type)}" style="width:${px(width)};height:${px(height)}">
${body}
</div>
</body>
</html>
`;
}
