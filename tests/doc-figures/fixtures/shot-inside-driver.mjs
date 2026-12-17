#!/usr/bin/env node
/**
 * 标签放在框内的测试：用给定的 shot.mjs 打开一个空白页面，圈几块区域、标签放在框内（label_side 'inside'，padding 0），
 * 标注后量出每个红框和每个标签排出来的位置，打印一行 JSON：
 * { width, height, frame_list: [{ label, x, y, right, bottom }],
 *   label_list: [{ text, corner, x, y, right, bottom, attr_x, attr_y, anchor }], bad_corner?: 报错的说明 }。
 * 都按视口坐标：红框是 rect 的位置（框线宽 2，一半在它外面），标签是排出来的外框、x 和 y 属性、text-anchor。
 * 给了输出路径时另把整个视口截成 PNG，供看图。
 *
 * 两种：缺省是首尾相接、占满视口的三块区域（顶栏、左侧导航、工作区），都不写 label_corner；
 * 加 --corners 时是互不相接的五块，四块各写一个 label_corner，第五块不写（应与左上角相同），
 * 另拿一个写错的 label_corner 调 annotate，记下报错。
 *
 * 用法：node shot-inside-driver.mjs <shot.mjs 路径> [<输出.png>] [--corners]
 */
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const arg_list = process.argv.slice(2);
const corners = arg_list.includes('--corners');
const [module_path, out_path] = arg_list.filter((arg) => arg !== '--corners');
if (!module_path) {
  console.error('用法：node shot-inside-driver.mjs <shot.mjs 路径> [<输出.png>] [--corners]');
  process.exit(2);
}
const { annotate, capture, launch } = await import(pathToFileURL(path.resolve(module_path)).href);

/** 视口 1440×900（launch 的缺省）里的区域；corner 不写的不传 label_corner */
const REGION_LIST = corners
  ? [
      { id: 'tl', label: '左上角', corner: 'top-left', rect: { x: 100, y: 100, width: 400, height: 180 } },
      { id: 'tr', label: '右上角', corner: 'top-right', rect: { x: 600, y: 100, width: 400, height: 180 } },
      { id: 'bl', label: '左下角', corner: 'bottom-left', rect: { x: 100, y: 360, width: 400, height: 180 } },
      { id: 'br', label: '右下角', corner: 'bottom-right', rect: { x: 600, y: 360, width: 400, height: 180 } },
      { id: 'df', label: '不写角', rect: { x: 100, y: 620, width: 400, height: 180 } },
    ]
  : [
      { id: 'top', label: '顶栏', rect: { x: 0, y: 0, width: 1440, height: 56 } },
      { id: 'nav', label: '左侧导航', rect: { x: 0, y: 56, width: 200, height: 844 } },
      { id: 'main', label: '工作区', rect: { x: 200, y: 56, width: 1240, height: 844 } },
    ];

const { browser, page } = await launch();
try {
  const block = ({ id, rect }) => `<div id="${id}" style="position:absolute;left:${rect.x}px;top:${rect.y}px;width:${rect.width}px;height:${rect.height}px;box-sizing:border-box;border:1px solid #ccc;background:#f4f6f8"></div>`;
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0;background:#fff">${REGION_LIST.map(block).join('')}</body></html>`);
  // 写错的 label_corner：annotate 报错，不画任何标注
  let bad_corner;
  if (corners) {
    try {
      await annotate(page, { boxes: [{ target: page.locator('#tl'), label: '错', label_side: 'inside', label_corner: 'center' }] });
    } catch (error) {
      bad_corner = error.message;
    }
  }
  await annotate(page, {
    boxes: REGION_LIST.map(({ id, label, corner }) => ({
      target: page.locator(`#${id}`), label, label_side: 'inside', padding: 0, ...(corner ? { label_corner: corner } : {}),
    })),
  });
  const measured = await page.evaluate((region_list) => {
    const number = (element, name) => Number(element.getAttribute(name));
    // 每个框画一个 rect、一个 text，次序与 REGION_LIST 相同
    const frame_list = [...document.querySelectorAll('svg rect')].map((rect, index) => ({
      label: region_list[index].label,
      x: number(rect, 'x'),
      y: number(rect, 'y'),
      right: number(rect, 'x') + number(rect, 'width'),
      bottom: number(rect, 'y') + number(rect, 'height'),
    }));
    const text_list = [...document.querySelectorAll('svg text')].map((text, index) => {
      const box = text.getBBox();
      return {
        text: text.textContent,
        corner: region_list[index].corner || null,
        x: box.x,
        y: box.y,
        right: box.x + box.width,
        bottom: box.y + box.height,
        attr_x: number(text, 'x'),
        attr_y: number(text, 'y'),
        anchor: text.getAttribute('text-anchor') || 'start',
      };
    });
    return { frame_list, label_list: text_list };
  }, REGION_LIST.map(({ label, corner }) => ({ label, corner })));
  if (out_path) await capture(page, path.resolve(out_path));
  const { width, height } = page.viewportSize();
  console.log(JSON.stringify({ width, height, ...measured, ...(corners ? { bad_corner: bad_corner ?? null } : {}) }));
} finally {
  await browser.close();
}
