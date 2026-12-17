#!/usr/bin/env node
/**
 * 截园区访客管理系统的 6 张界面原型图（不加标注）。
 *
 * 用法（在工作目录里运行）：
 *   node 原型/截图.mjs                  截全部 6 张
 *   node 原型/截图.mjs ui-s2-guard ...  只截列出的几张（重截时用）
 *   加 --shot <画图>/scripts/shot.mjs    指明画图技能的截图脚本
 *
 * 画图技能的 shot.mjs 缺省按本脚本在仓库里的位置找：往上五级是仓库根，再到 skills/doc-figures/scripts/shot.mjs。
 * 把工作目录拷到别处运行时，用 --shot 指明。
 * 页面是同目录的 HTML 文件，用 file:// 打开，不起本地服务器；PNG 写到 parts/images/。
 * 电脑页面截页头和主内容区（二者同宽居中，取外接矩形），手机页面和门禁设备画面截整屏。
 * 倍率一律 2。
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const out_dir = path.resolve(here, '..', 'parts', 'images');

const args = process.argv.slice(2);
let shot_path = path.resolve(here, '..', '..', '..', '..', '..', 'skills', 'doc-figures', 'scripts', 'shot.mjs');
const at = args.indexOf('--shot');
if (at >= 0) {
  if (!args[at + 1]) {
    console.error('--shot 后面要写画图技能 shot.mjs 的路径');
    process.exit(2);
  }
  shot_path = path.resolve(args[at + 1]);
  args.splice(at, 2);
}
if (!fs.statSync(shot_path, { throwIfNoEntry: false })?.isFile()) {
  console.error(`找不到画图技能的 shot.mjs：${shot_path}\n用 --shot <画图>/scripts/shot.mjs 指明`);
  process.exit(2);
}
const { launch, capture } = await import(pathToFileURL(shot_path).href);

const PC = { name: '电脑页面', width: 1440, height: 900 };
const PHONE = { name: '手机页面', width: 390, height: 844 };
const DEVICE = { name: '门禁设备屏幕', width: 800, height: 480 };

// 页头里与主内容区同宽的那一条，加上主内容区
const header_and_main = (page) => [page.locator('.topbar-inner'), page.locator('main')];

const shots = [
  { name: 'ui-s1-invite', html: 's1-invite.html', viewport: PC, clip: header_and_main },
  { name: 'ui-s1-self', html: 's1-self.html', viewport: PHONE },
  { name: 'ui-s1-confirm', html: 's1-confirm.html', viewport: PC, clip: header_and_main },
  { name: 'ui-s2-device', html: 's2-device.html', viewport: DEVICE },
  { name: 'ui-s2-guard', html: 's2-guard.html', viewport: PC, clip: header_and_main },
  { name: 'ui-s2-records', html: 's2-records.html', viewport: PC, clip: header_and_main },
];

const wanted = args.map((n) => n.replace(/\.png$/, ''));
const unknown = wanted.filter((n) => !shots.some((s) => s.name === n));
if (unknown.length) {
  console.error(`没有这几张图：${unknown.join('、')}。可选：${shots.map((s) => s.name).join('、')}`);
  process.exit(1);
}
const todo = wanted.length ? shots.filter((s) => wanted.includes(s.name)) : shots;

// 视口相同的几张共用一个浏览器，截完即关
for (const viewport of [PC, PHONE, DEVICE]) {
  const group = todo.filter((s) => s.viewport === viewport);
  if (!group.length) continue;
  const { browser, page } = await launch({ width: viewport.width, height: viewport.height, scale: 2 });
  try {
    for (const s of group) {
      await page.goto(pathToFileURL(path.join(here, s.html)).href);
      await page.waitForTimeout(800);
      const out_path = path.join(out_dir, `${s.name}.png`);
      if (s.clip) {
        await capture(page, out_path, { clip: s.clip(page) });
      } else {
        await capture(page, out_path);
      }
      console.log(`已生成 ${out_path}（${viewport.name} ${viewport.width}×${viewport.height}，2 倍像素）`);
    }
  } finally {
    await browser.close();
  }
}
