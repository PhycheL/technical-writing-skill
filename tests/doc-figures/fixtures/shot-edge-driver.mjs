#!/usr/bin/env node
/**
 * 框贴着视口边的测试：用给定的 shot.mjs 打开一个空白页面，在视口的四条边上圈几个贴边的框（视口坐标矩形），
 * 外加一个不贴边的框作对照；标注后量出每个红框和每个标签排出来的位置，打印一行 JSON：
 * { width, height, frame_list: [{ label, x, y, right, bottom }], label_list: [{ text, side, x, y, right, bottom, attr_x, attr_y }] }。
 * 都按视口坐标：红框是 rect 的位置（框线宽 2，一半在它外面），标签是排出来的外框和 x、y 属性。
 * 给了输出路径时另把整个视口截成 PNG，供看图。
 *
 * 用法：node shot-edge-driver.mjs <shot.mjs 路径> [<输出.png>]
 */
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const [module_path, out_path] = process.argv.slice(2);
if (!module_path) {
  console.error('用法：node shot-edge-driver.mjs <shot.mjs 路径> [<输出.png>]');
  process.exit(2);
}
const { annotate, capture, launch } = await import(pathToFileURL(path.resolve(module_path)).href);

/** 视口 1440×900（launch 的缺省）里的框：贴左边、右边、下边、上边的，和一个不贴边的 */
const BOX_LIST = [
  { target: { x: 0, y: 300, width: 180, height: 120 }, label: '菜单区', label_side: 'bottom' },
  { target: { x: 0, y: 500, width: 180, height: 40 }, label: '左上', label_side: 'top' },
  { target: { x: 0, y: 600, width: 100, height: 30 }, label: '左侧', label_side: 'left' },
  { target: { x: 1340, y: 300, width: 100, height: 30 }, label: '右侧', label_side: 'right' },
  { target: { x: 1400, y: 400, width: 40, height: 30 }, label: '右上方的长标签', label_side: 'top' },
  { target: { x: 600, y: 860, width: 200, height: 40 }, label: '底边', label_side: 'bottom' },
  { target: { x: 900, y: 0, width: 100, height: 10 }, label: '顶边', label_side: 'left' },
  { target: { x: 600, y: 400, width: 100, height: 30 }, label: '中间', label_side: 'top' },
];

const { browser, page } = await launch();
try {
  await page.setContent('<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0;background:#fff"></body></html>');
  await annotate(page, { boxes: BOX_LIST });
  const measured = await page.evaluate((box_list) => {
    const number = (element, name) => Number(element.getAttribute(name));
    // 每个框画一个 rect，次序与 box_list 相同
    const frame_list = [...document.querySelectorAll('svg rect')].map((rect, index) => ({
      label: box_list[index].label,
      x: number(rect, 'x'),
      y: number(rect, 'y'),
      right: number(rect, 'x') + number(rect, 'width'),
      bottom: number(rect, 'y') + number(rect, 'height'),
    }));
    const label_list = [...document.querySelectorAll('svg text')].map((text, index) => {
      const box = text.getBBox();
      return {
        text: text.textContent,
        side: box_list[index].label_side,
        x: box.x,
        y: box.y,
        right: box.x + box.width,
        bottom: box.y + box.height,
        attr_x: number(text, 'x'),
        attr_y: number(text, 'y'),
      };
    });
    return { frame_list, label_list };
  }, BOX_LIST.map(({ label, label_side }) => ({ label, label_side })));
  if (out_path) await capture(page, path.resolve(out_path));
  const { width, height } = page.viewportSize();
  console.log(JSON.stringify({ width, height, ...measured }));
} finally {
  await browser.close();
}
