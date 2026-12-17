/**
 * 给旧文档里已有的 Mermaid 图出图：逐个打开页面目录里的 Mermaid 页面，等渲染完，截取 .diagram 里 Mermaid 画出的
 * svg 元素（与 SVG 视框、也就是转出的 Visio 页面同大），以同名 PNG（2 倍像素密度）写进图片目录，并打印每张图的宽高。
 * 目录里别的页面（画图技能画的图）不截，只列出来。
 *
 * 宽超过 1500、宽高比大于 2.2 时打印警告，不影响退出码。
 *
 * 用法：node render-mermaid.mjs <页面目录> <图片目录> [文件名关键字]
 * 退出码：0 全部截好；1 有页面渲染失败，或没有要截的 Mermaid 页面；2 命令行或运行环境有错。
 * 运行环境：本技能、出稿工具（doc-output）、画图技能（doc-figures）并排放；Playwright 和浏览器照画图技能的
 * references/runtime.md；页面旁边的 assets/ 里要有 mermaid.min.js、diagram.js、diagram.css。
 */
import { existsSync, mkdirSync, statSync } from 'node:fs';
import { basename, join, resolve } from 'node:path';
import { listMermaidPages, loadMermaidPage, requireAssets } from './lib/mermaid.mjs';

const MAX_WIDTH = 1500;
const MAX_ASPECT = 2.2;
const USAGE = '用法：node render-mermaid.mjs <页面目录> <图片目录> [文件名关键字]';

const argument_list = process.argv.slice(2);
if (argument_list.some((a) => a.startsWith('--')) || argument_list.length < 2 || argument_list.length > 3) {
  console.error(USAGE);
  process.exit(2);
}
const [source_dir_arg, image_dir_arg, keyword] = argument_list;
const source_dir = resolve(source_dir_arg);
if (!existsSync(source_dir) || !statSync(source_dir).isDirectory()) {
  console.error(`页面目录不存在：${source_dir}\n${USAGE}`);
  process.exit(2);
}
const image_dir = resolve(image_dir_arg);

const page_module = await loadMermaidPage();
const { pages, others } = listMermaidPages(page_module, source_dir, keyword);
if (others.length > 0) {
  console.log(`不是 Mermaid 页面，不截：${others.join('、')}`);
}
if (pages.length === 0) {
  console.error(`${source_dir} 里没有${keyword ? `文件名含“${keyword}”的` : ''} Mermaid 页面`);
  process.exit(1);
}
requireAssets(source_dir);
mkdirSync(image_dir, { recursive: true });

let browser;
let page;
try {
  ({ browser, page } = await page_module.launchDiagramPage({ deviceScaleFactor: 2, viewport: { width: 1600, height: 1200 } }));
} catch (error) {
  if (error instanceof page_module.EnvironmentError) {
    console.error(`运行环境有错：${error.message}`);
    process.exit(2);
  }
  throw error;
}

const failure_list = [];
const warning_list = [];
try {
  for (const html_name of pages) {
    const error_text = await page_module.openDiagram(page, source_dir, html_name);
    if (error_text) {
      failure_list.push(`${html_name}：${error_text}`);
      continue;
    }
    const diagram = page.locator('.diagram pre.mermaid > svg');
    if ((await diagram.count()) !== 1) {
      failure_list.push(`${html_name}：.diagram 里要正好有一张 Mermaid 画出的图，现在是 ${await diagram.count()} 张`);
      continue;
    }
    const png_path = join(image_dir, `${basename(html_name, '.html')}.png`);
    await diagram.screenshot({ path: png_path });
    const box = await diagram.boundingBox();
    const width = Math.round(box.width);
    const height = Math.round(box.height);
    console.log(`已截图 ${basename(png_path)}\t${width}×${height}`);
    if (width > MAX_WIDTH) warning_list.push(`${html_name}：宽 ${width}，超过 ${MAX_WIDTH}`);
    if (height > 0 && width / height > MAX_ASPECT) {
      warning_list.push(`${html_name}：宽高比 ${(width / height).toFixed(2)}，大于 ${MAX_ASPECT}`);
    }
  }
} finally {
  await browser.close();
}

if (warning_list.length > 0) {
  console.log(`警告（换方向或拆图）：\n${warning_list.join('\n')}`);
}
if (failure_list.length > 0) {
  console.error(`渲染失败：\n${failure_list.join('\n')}`);
  process.exit(1);
}
console.log(`完成，共 ${pages.length} 张，PNG 在 ${image_dir}`);
