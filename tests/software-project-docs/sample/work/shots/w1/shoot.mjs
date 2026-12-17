#!/usr/bin/env node
/**
 * 样稿用户手册的截图脚本：打开原型页面，逐个画面标注、裁剪，截出手册的 4 张图。
 * 截图清单就是下面的 SHOTS：画面、文件名、标注、裁剪的区域。
 *
 * 用法：node shoot.mjs <画图技能目录> <原型页面> <images 目录>
 */
import { mkdirSync } from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const [draw_dir, prototype_page, image_dir] = process.argv.slice(2).map((p) => p && path.resolve(p));
if (!image_dir) {
  console.error('用法：node shoot.mjs <画图技能目录> <原型页面> <images 目录>');
  process.exit(2);
}
const { annotate, capture, clearAnnotations, launch } = await import(
  pathToFileURL(path.join(draw_dir, 'scripts', 'shot.mjs')).href
);

/** 截图清单：画面是原型页面的锚点；标注的标签是步骤号或区域名 */
const SHOTS = [
  {
    screen: 'login',
    file: '1-8-login.png',
    boxes: (page) => [
      { target: page.locator('#login .fields'), label: '1', label_side: 'left' },
      { target: page.getByRole('button', { name: '登录' }), label: '2', label_side: 'left' },
    ],
    clip: (page) => page.locator('#login .card'),
  },
  {
    screen: 'main',
    file: '1-9-main.png',
    boxes: (page) => [
      { target: page.locator('#main .top'), label: '顶栏', label_side: 'top' },
      { target: page.locator('#main nav'), label: '导航栏', label_side: 'bottom' },
      { target: page.locator('#my-bookings'), label: '我的预约', label_side: 'bottom' },
    ],
    clip: (page) => page.locator('#main'),
    padding: 48,
    viewport: { width: 1100, height: 760 },   // 整屏的画面用较窄的视口，放进文档字还看得清
  },
  {
    screen: 'booking',
    file: '2-1-1-new-booking.png',
    boxes: (page) => [
      { target: page.locator('#time-row'), label: '1', label_side: 'right' },
      { target: page.locator('#rooms-free tr.selected'), label: '2', label_side: 'right' },
      { target: [page.locator('#topic-row'), page.getByRole('button', { name: '提交预约' })], label: '3', label_side: 'right' },
    ],
    clip: (page) => page.locator('#booking main'),
  },
  {
    screen: 'rooms',
    file: '3-1-rooms.png',
    boxes: (page) => [
      { target: page.getByRole('button', { name: '新增会议室' }) },
      { target: page.locator('#room-list td button').first() },
    ],
    clip: (page) => page.locator('#rooms main'),
  },
];

mkdirSync(image_dir, { recursive: true });
const VIEWPORT = { width: 1280, height: 760 };
const { browser, page } = await launch(VIEWPORT);
try {
  for (const shot of SHOTS) {
    await page.setViewportSize(shot.viewport ?? VIEWPORT);
    await page.goto(`${pathToFileURL(prototype_page).href}#${shot.screen}`);
    await page.waitForTimeout(300);
    await annotate(page, { boxes: shot.boxes(page) });
    const out_path = path.join(image_dir, shot.file);
    await capture(page, out_path, { clip: shot.clip(page), padding: shot.padding ?? 12 });
    await clearAnnotations(page);
    console.log(`已截 ${out_path}`);
  }
} finally {
  await browser.close();
}
