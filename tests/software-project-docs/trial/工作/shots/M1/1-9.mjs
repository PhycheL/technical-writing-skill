#!/usr/bin/env node
// 手册 1.9 主界面的截图：图 103 报修人的主界面（标出顶栏、左侧导航、工作区三个区域），图 104 维修员的主界面（不加标注）。
// 用法：node 1-9.mjs <端口>。截图写到文档目录的 images/。不改数据。
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const trial = path.resolve(here, '../../..');                    // tests/software-project-docs/trial
const root = path.resolve(trial, '../../..');                     // 仓库根目录
const shot = await import(pathToFileURL(path.join(root, 'skills/doc-figures/scripts/shot.mjs')).href);
const images = path.join(trial, '文档/images');
const port = process.argv[2] || '3161';
const base = `http://127.0.0.1:${port}`;
const WIDTH = 1100;                                               // 整屏的画面用较窄的视口，截出的图宽 2200 像素，放进文档字还看得清
const HEIGHT = 600;                                               // 图 103 截视口的上部，下面是空白

async function login(page, user) {
  await page.goto(`${base}/login`);
  await page.selectOption('select[name=user]', user);
  await page.getByRole('button', { name: '登录' }).click();
  await page.waitForURL(`${base}/`);
  await page.mouse.move(WIDTH - 10, 890);                        // 鼠标停在空白处，不留悬停效果
  await page.waitForTimeout(800);
}

const { browser, page } = await shot.launch({ width: WIDTH });
try {
  // 图 103：报修人李文静登录后的“首页”，三个区域各一个框，每个区域名靠着自己的框：
  // - 顶栏：区域名放进整条顶栏的框内左上角（label_side: 'inside'）会压住左上角的软件名称，
  //   所以只圈出顶栏左边的软件名称这一小块，区域名“顶栏”放在框的右边、顶栏中间的空白处；
  // - 左侧导航：框从第一项到截图底边，标签在框右边、工作区下部的空白里；
  // - 工作区：框圈住标题、问候和两块，标签在框右边。
  await login(page, 'u1');
  const side = await page.locator('nav.side').boundingBox();
  const work = await page.locator('main.work').boundingBox();
  const cards = await page.locator('main .card').last().boundingBox();   // 两块的外接矩形：.cards 本身占满整行，取最后一块的右边
  await shot.annotate(page, {
    boxes: [
      { target: page.locator('header.top .brand'), label: '顶栏', label_side: 'right' },
      { target: { x: side.x + 3, y: side.y + 22, width: side.width - 6, height: HEIGHT - side.y - 26 }, padding: 0, label: '左侧导航', label_side: 'right' },
      { target: { x: work.x + 16, y: work.y + 14, width: cards.x + cards.width + 16 - work.x - 16, height: cards.y + cards.height + 14 - work.y - 14 }, padding: 0, label: '工作区', label_side: 'right' },
    ],
  });
  await shot.capture(page, path.join(images, '1-9-reporter-home.png'), { clip: { x: 0, y: 0, width: WIDTH, height: HEIGHT }, padding: 0 });
  await shot.clearAnnotations(page);
  await page.goto(`${base}/logout`);

  // 图 104：维修员王建国登录后的“首页”：整个宽度，含右上角的使用者和“退出”，往下截到两块下方 32 像素
  await login(page, 'm1');
  const cards_m = await page.locator('main .card').last().boundingBox();
  await shot.capture(page, path.join(images, '1-9-repairer-home.png'),
    { clip: { x: 0, y: 0, width: WIDTH, height: cards_m.y + cards_m.height + 32 }, padding: 0 });
} finally {
  await page.goto(`${base}/logout`).catch(() => {});
  await browser.close();
}
console.log('已生成 1-9-reporter-home.png、1-9-repairer-home.png');
