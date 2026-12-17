#!/usr/bin/env node
/**
 * 样稿写作者 A 的截图脚本：第 1 章的登录页和主界面。
 * 用法：node shoot.mjs <原型目录> <images 目录>
 */
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { annotate, capture, clearAnnotations, launch } from '../../../../../../skills/doc-figures/scripts/shot.mjs';

const [proto_dir, image_dir] = process.argv.slice(2).map((p) => path.resolve(p));
const page_url = (name) => pathToFileURL(path.join(proto_dir, name)).href;

// 视口宽 1100：整屏的图宽 2200 像素，放进文档字还看得清（画图 references/screenshot.md“截图怎样截”）
const { browser, page } = await launch({ width: 1100 });
try {
  await page.goto(page_url('login.html'));
  await page.waitForTimeout(300);
  await annotate(page, {
    boxes: [
      { target: page.locator('#no'), label: '1', label_side: 'right' },
      { target: page.locator('#pwd'), label: '2', label_side: 'right' },
      { target: page.getByRole('button', { name: '登录' }), label: '3', label_side: 'right' },
    ],
  });
  await capture(page, path.join(image_dir, '1-7-login.png'), { clip: page.locator('.login') });
  await clearAnnotations(page);

  await page.goto(page_url('home.html'));
  await page.waitForTimeout(300);
  // 菜单贴着窗口左边：框越出视口的左边由 shot.mjs 收回视口里，标签也是
  const menu = page.locator('#menu a');
  await annotate(page, {
    boxes: [
      { target: page.locator('#top .name'), label: '顶栏', label_side: 'right' },
      { target: [menu.first(), menu.last()], label: '菜单区', label_side: 'bottom' },
      { target: page.locator('#work .panel'), label: '工作区', label_side: 'bottom' },
    ],
  });
  await capture(page, path.join(image_dir, '1-8-main-layout.png'), { clip: page.locator('body') });
  await clearAnnotations(page);
} finally {
  await browser.close();
}
console.log('A：已截 2 张');
