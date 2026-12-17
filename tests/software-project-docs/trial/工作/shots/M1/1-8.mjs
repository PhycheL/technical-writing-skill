#!/usr/bin/env node
// 手册 1.8 登录与退出的截图：图 101 登录页（步骤 1、2），图 102 退出（只圈出“退出”，不标号）。
// 用法：node 1-8.mjs <端口>。截图写到文档目录的 images/。不改数据。
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const trial = path.resolve(here, '../../..');                    // tests/software-project-docs/trial
const root = path.resolve(trial, '../../..');                     // 仓库根目录
const shot = await import(pathToFileURL(path.join(root, 'skills/doc-figures/scripts/shot.mjs')).href);
const images = path.join(trial, '文档/images');
const port = process.argv[2] || '3161';
const base = `http://127.0.0.1:${port}`;

const { browser, page } = await shot.launch();
try {
  // 图 101：登录页，账号选好李文静（行政部），还没单击“登录”
  await page.goto(`${base}/login`);
  await page.selectOption('select[name=user]', 'u1');            // 李文静（行政部），报修人
  await page.evaluate(() => document.activeElement && document.activeElement.blur());
  await page.mouse.move(1430, 890);                              // 鼠标停在空白处，不留悬停效果
  await page.waitForTimeout(800);
  await shot.annotate(page, {
    boxes: [
      { target: page.locator('select[name=user]'), label: '1', label_side: 'right' },
      { target: page.getByRole('button', { name: '登录' }), label: '2', label_side: 'right' },
    ],
  });
  await shot.capture(page, path.join(images, '1-8-login.png'), { clip: page.locator('form.login') });
  await shot.clearAnnotations(page);

  // 图 102：登录后页面右上角的“退出”
  await page.getByRole('button', { name: '登录' }).click();
  await page.waitForURL(`${base}/`);
  await page.mouse.move(1430, 890);
  await page.waitForTimeout(800);
  const logout = page.locator('header.top .who a', { hasText: '退出' });
  await shot.annotate(page, { boxes: [{ target: logout }] });
  // 顶栏右半部分，连同下面一小块工作区，看得出是页面的右上角
  const top = await page.locator('header.top').boundingBox();
  await shot.capture(page, path.join(images, '1-8-logout.png'),
    { clip: { x: top.x + top.width - 560, y: top.y, width: 560, height: top.height + 36 }, padding: 0 });
  await shot.clearAnnotations(page);
} finally {
  await page.goto(`${base}/logout`).catch(() => {});
  await browser.close();
}
console.log('已生成 1-8-login.png、1-8-logout.png');
