/**
 * 截图标注工具：驱动本机 Chrome 打开页面，叠加红框、红字标签与箭头，再按区域裁剪截图。
 * 一份文档的截图统一用它，保证标注风格一致。
 *
 * Playwright 的查找（lib/launch-browser.mjs）：设了环境变量 FIGURE_PLAYWRIGHT_DIR 时先找它指向的目录，没设时先找
 * 系统临时目录下的 figure-playwright；之后都接着找当前目录及其下一级子目录；都找不到时报错，并给出安装命令。
 * 浏览器用本机安装的 Chrome，可用环境变量 FIGURE_BROWSER_CHANNEL 换成别的通道。
 *
 * 用法（在自己的截图脚本里 import）：
 *   import { launch, annotate, clearAnnotations, capture } from '<doc-figures 技能目录>/scripts/shot.mjs';
 *   const { browser, page } = await launch();                    // 缺省视口 1440x900、2 倍像素
 *   await page.goto('http://localhost:<前端端口>/#/...'); await page.waitForTimeout(1500);
 *   await annotate(page, {
 *     boxes: [{ target: page.getByRole('button', { name: '新建' }), label: '1' }],
 *     arrows: [{ from: locator_a, to: locator_b }],
 *   });
 *   await capture(page, '/abs/path/out.png', { clip: page.locator('main') });   // 不给 clip 截整个视口
 *   await clearAnnotations(page);
 *   await browser.close();
 *
 * target、from、to、clip 都可以是 Locator、{ x, y, width, height }（视口坐标），或它们的数组（取外接矩形）。
 * 画布里在 DOM 中定位不到的元素，直接传视口坐标矩形。
 * annotate 等标注画稳才返回，紧接着 capture，同一画面每次截出的图逐字节相同。
 */
import { launchBrowser } from './lib/launch-browser.mjs';

const OVERLAY_ID = '__manual_overlay';
const RED = '#E02424';

/**
 * 启动本机 Chrome（无头）并打开一个页面。
 * @param {{ width?: number, height?: number, scale?: number }} [option] 视口宽高与像素倍数
 * @returns {Promise<{ browser: any, context: any, page: any }>} 浏览器、上下文与页面
 */
export async function launch({ width = 1440, height = 900, scale = 2 } = {}) {
  const browser = await launchBrowser();
  const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: scale, locale: 'zh-CN' });
  const page = await context.newPage();
  return { browser, context, page };
}

/**
 * 把 Locator、矩形或它们的数组解析成一个视口坐标矩形（数组取外接矩形）。
 * @param {any} target Locator、{x,y,width,height} 或数组
 * @returns {Promise<{ x: number, y: number, width: number, height: number }>} 矩形
 */
async function resolveRect(target) {
  if (Array.isArray(target)) {
    const rect_list = await Promise.all(target.map(resolveRect));
    const left = Math.min(...rect_list.map((r) => r.x));
    const top = Math.min(...rect_list.map((r) => r.y));
    const right = Math.max(...rect_list.map((r) => r.x + r.width));
    const bottom = Math.max(...rect_list.map((r) => r.y + r.height));
    return { x: left, y: top, width: right - left, height: bottom - top };
  }
  if (target && typeof target.boundingBox === 'function') {
    const box = await target.first().boundingBox();
    if (!box) throw new Error('标注或裁剪的目标不可见，找不到位置');
    return box;
  }
  return target;
}

/** 框内标签放在哪个角（label_corner），只在 label_side 为 'inside' 时起作用 */
const CORNER_LIST = ['top-left', 'top-right', 'bottom-left', 'bottom-right'];

/**
 * 在页面最上层叠加标注：红框（可带红字标签）与箭头。框和标签都限在视口以内。重复调用会先清掉上一次的标注。
 * 标签放在框外的上下左右，或用 label_side 'inside' 放进框内的一个角（区域互相贴着、贴着视口的边时用），
 * 哪个角由 label_corner 定，缺省左上角；那个角上有要看的字时换一个角。
 * 返回前等两帧，让标注画稳。
 * @param {any} page Playwright 页面
 * @param {{ boxes?: Array<{ target: any, label?: string, label_side?: 'top'|'bottom'|'left'|'right'|'inside', label_corner?: 'top-left'|'top-right'|'bottom-left'|'bottom-right', padding?: number }>, arrows?: Array<{ from: any, to: any }> }} spec 标注
 * @returns {Promise<void>}
 */
export async function annotate(page, { boxes = [], arrows = [] } = {}) {
  const box_list = [];
  for (const box of boxes) {
    if (box.label_corner !== undefined && !CORNER_LIST.includes(box.label_corner)) {
      throw new Error(`label_corner 只能是 ${CORNER_LIST.join('、')}，现在是 ${JSON.stringify(box.label_corner)}`);
    }
    const rect = await resolveRect(box.target);
    const pad = box.padding ?? 4;
    box_list.push({
      x: rect.x - pad,
      y: rect.y - pad,
      width: rect.width + pad * 2,
      height: rect.height + pad * 2,
      label: box.label ?? '',
      label_side: box.label_side ?? 'top',
      label_corner: box.label_corner ?? 'top-left',
    });
  }
  const arrow_list = [];
  for (const arrow of arrows) {
    arrow_list.push({ from: await resolveRect(arrow.from), to: await resolveRect(arrow.to) });
  }
  await page.evaluate(
    ({ box_list, arrow_list, OVERLAY_ID, RED }) => {
      document.getElementById(OVERLAY_ID)?.remove();
      const ns = 'http://www.w3.org/2000/svg';
      /** 标签基线离视口顶边至少这么远，14 号字的上沿才在视口里 */
      const LABEL_TOP = 14;
      /** 放在框内的标签：离框的左边或右边这么远；靠上的基线离框的上边、靠下的基线离框的下边各这么远，字与框线隔开几个像素 */
      const INSIDE_X = 6;
      const INSIDE_Y = 18;
      const INSIDE_BOTTOM = 8;
      /** 框线宽 2，一半在框外：框的边离视口的边至少这么远，框线才整条在视口里 */
      const FRAME_MARGIN = 1;
      /** 框越出视口的那一条边收回视口里，没越出的边不动 */
      const fitFrame = (frame) => {
        const b = { ...frame };
        const [right, bottom] = [window.innerWidth - FRAME_MARGIN, window.innerHeight - FRAME_MARGIN];
        if (b.x < FRAME_MARGIN) [b.width, b.x] = [b.width - (FRAME_MARGIN - b.x), FRAME_MARGIN];
        if (b.y < FRAME_MARGIN) [b.height, b.y] = [b.height - (FRAME_MARGIN - b.y), FRAME_MARGIN];
        if (b.x + b.width > right) b.width = right - b.x;
        if (b.y + b.height > bottom) b.height = bottom - b.y;
        return b;
      };
      const svg = document.createElementNS(ns, 'svg');
      svg.id = OVERLAY_ID;
      svg.setAttribute('width', String(window.innerWidth));
      svg.setAttribute('height', String(window.innerHeight));
      svg.style.cssText = 'position:fixed;left:0;top:0;pointer-events:none;z-index:2147483647;overflow:visible';
      // 先放进页面：下面要量标签排出来的大小
      document.body.appendChild(svg);
      const defs = document.createElementNS(ns, 'defs');
      defs.innerHTML = `<marker id="${OVERLAY_ID}-head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="${RED}"/></marker>`;
      svg.appendChild(defs);

      /** 从矩形中心沿方向 (dx, dy) 出发，与矩形边界的交点。 */
      const edgePoint = (r, dx, dy) => {
        const cx = r.x + r.width / 2;
        const cy = r.y + r.height / 2;
        const tx = dx === 0 ? Infinity : r.width / 2 / Math.abs(dx);
        const ty = dy === 0 ? Infinity : r.height / 2 / Math.abs(dy);
        const t = Math.min(tx, ty);
        return { x: cx + dx * t, y: cy + dy * t };
      };
      for (const { from, to } of arrow_list) {
        const dx = to.x + to.width / 2 - (from.x + from.width / 2);
        const dy = to.y + to.height / 2 - (from.y + from.height / 2);
        const len = Math.hypot(dx, dy) || 1;
        const start = edgePoint(from, dx / len, dy / len);
        const end = edgePoint(to, -dx / len, -dy / len);
        const line = document.createElementNS(ns, 'line');
        line.setAttribute('x1', String(start.x));
        line.setAttribute('y1', String(start.y));
        line.setAttribute('x2', String(end.x - (dx / len) * 6));
        line.setAttribute('y2', String(end.y - (dy / len) * 6));
        line.setAttribute('stroke', RED);
        line.setAttribute('stroke-width', '2.5');
        line.setAttribute('marker-end', `url(#${OVERLAY_ID}-head)`);
        svg.appendChild(line);
      }
      for (const frame of box_list) {
        const b = fitFrame(frame);
        const rect = document.createElementNS(ns, 'rect');
        rect.setAttribute('x', String(b.x));
        rect.setAttribute('y', String(b.y));
        rect.setAttribute('width', String(b.width));
        rect.setAttribute('height', String(b.height));
        rect.setAttribute('rx', '3');
        rect.setAttribute('fill', 'none');
        rect.setAttribute('stroke', RED);
        rect.setAttribute('stroke-width', '2');
        svg.appendChild(rect);
        if (!b.label) continue;
        const text = document.createElementNS(ns, 'text');
        text.textContent = b.label;
        text.setAttribute('fill', RED);
        text.setAttribute('font-size', '14');
        text.setAttribute('font-weight', '600');
        text.setAttribute('font-family', 'PingFang SC, Microsoft YaHei, sans-serif');
        text.setAttribute('stroke', '#ffffff');
        text.setAttribute('stroke-width', '3');
        text.setAttribute('paint-order', 'stroke');
        const side = b.label_side;
        let x;
        let y;
        if (side === 'bottom') {
          [x, y] = [b.x, b.y + b.height + 16];
        } else if (side === 'left') {
          [x, y] = [b.x - 6, b.y + b.height / 2 + 5];
          text.setAttribute('text-anchor', 'end');
        } else if (side === 'right') {
          [x, y] = [b.x + b.width + 6, b.y + b.height / 2 + 5];
        } else if (side === 'inside') {
          const [vertical, horizontal] = b.label_corner.split('-');
          y = vertical === 'bottom' ? b.y + b.height - INSIDE_BOTTOM : b.y + INSIDE_Y;
          if (horizontal === 'right') {
            x = b.x + b.width - INSIDE_X;
            text.setAttribute('text-anchor', 'end');
          } else {
            x = b.x + INSIDE_X;
          }
        } else {
          [x, y] = [b.x, Math.max(LABEL_TOP, b.y - 6)];
        }
        text.setAttribute('x', String(x));
        text.setAttribute('y', String(y));
        svg.appendChild(text);
        // 标签限在视口以内：左右越出的横着挪回来；越出顶边的照放在上方的标签，基线挪到 LABEL_TOP；越出底边的往上挪
        const label_box = text.getBBox();
        let shift_x = 0;
        if (label_box.x < 0) shift_x = -label_box.x;
        else if (label_box.x + label_box.width > window.innerWidth) shift_x = Math.max(-label_box.x, window.innerWidth - label_box.x - label_box.width);
        let shift_y = 0;
        if (y < LABEL_TOP) shift_y = LABEL_TOP - y;
        else if (label_box.y + label_box.height > window.innerHeight) shift_y = window.innerHeight - label_box.y - label_box.height;
        if (shift_x) text.setAttribute('x', String(x + shift_x));
        if (shift_y) text.setAttribute('y', String(y + shift_y));
      }
    },
    { box_list, arrow_list, OVERLAY_ID, RED },
  );
  // 标注层刚加进页面就截图，偶尔截到还没画稳的一帧，红框圆角上几个像素的抗锯齿与平常不同；等两帧再返回
  await page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))));
}

/**
 * 去掉 annotate 叠加的标注。
 * @param {any} page Playwright 页面
 * @returns {Promise<void>}
 */
export async function clearAnnotations(page) {
  await page.evaluate((id) => document.getElementById(id)?.remove(), OVERLAY_ID);
}

/**
 * 截图。给 clip 时按其外接矩形加 padding 裁剪（超出视口的部分截掉），不给时截整个视口。
 * @param {any} page Playwright 页面
 * @param {string} out_path 输出 PNG 的绝对路径
 * @param {{ clip?: any, padding?: number }} [option] 裁剪区域与留白
 * @returns {Promise<void>}
 */
export async function capture(page, out_path, { clip, padding = 12 } = {}) {
  if (!clip) {
    await page.screenshot({ path: out_path });
    return;
  }
  const rect = await resolveRect(clip);
  const viewport = page.viewportSize();
  const left = Math.max(0, rect.x - padding);
  const top = Math.max(0, rect.y - padding);
  const right = Math.min(viewport.width, rect.x + rect.width + padding);
  const bottom = Math.min(viewport.height, rect.y + rect.height + padding);
  await page.screenshot({ path: out_path, clip: { x: left, y: top, width: right - left, height: bottom - top } });
}
