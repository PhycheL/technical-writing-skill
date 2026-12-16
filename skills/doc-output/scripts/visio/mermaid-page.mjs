/**
 * 打开 Mermaid 页面并等它渲染完成：列出页面、启动浏览器、打开页面、等渲染标记。
 * 本目录的 export-mermaid-svg.mjs 用它；别的脚本要截 Mermaid 页面的图、查图里的文字时，也从这里引用，不另写一份。
 *
 * Mermaid 页面的写法：.diagram 里一个 pre.mermaid，页面引用同目录 assets/ 下的 mermaid.min.js 和渲染脚本；
 * 渲染脚本渲染完在 body 上写 data-rendered="1"，出错时写 data-rendered="error"，原因写进 data-error。
 *
 * 浏览器由相邻的画图技能（doc-figures）的 scripts/lib/launch-browser.mjs 启动：Playwright 与浏览器的查找、
 * 环境变量 FIGURE_PLAYWRIGHT_DIR 与 FIGURE_BROWSER_CHANNEL 都照它。
 */
import { existsSync, readdirSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

/** 等渲染标记的最长时间（毫秒） */
const RENDER_TIMEOUT = 30000;

/** 缺省的画图技能目录：出稿工具目录旁边的 doc-figures */
export const DEFAULT_FIGURES_DIR = resolve(fileURLToPath(new URL('.', import.meta.url)), '../../../doc-figures');

/** 环境的错：找不到画图技能、Playwright 或浏览器。命令据此以退出码 2 结束。 */
export class EnvironmentError extends Error {}

/**
 * 列出目录下的 Mermaid 页面候选（.html，按名称排序），可按文件名关键字过滤。
 * @param {string} source_dir 页面所在目录
 * @param {string} [filter_keyword] 文件名关键字
 * @returns {string[]} 文件名
 */
export function listDiagramHtml(source_dir, filter_keyword) {
  return readdirSync(source_dir)
    .filter((name) => name.endsWith('.html'))
    .filter((name) => !filter_keyword || name.includes(filter_keyword))
    .sort();
}

/**
 * 启动浏览器并打开一个标签页。
 * @param {object} page_options 传给 browser.newPage 的选项（视口、像素密度）
 * @param {string} [figures_dir] 画图技能的目录，缺省是出稿工具旁边的 doc-figures
 * @returns {Promise<{ browser: object, page: object }>}
 * @throws {EnvironmentError} 找不到画图技能、Playwright 或浏览器
 */
export async function launchDiagramPage(page_options, figures_dir = DEFAULT_FIGURES_DIR) {
  const launcher = join(figures_dir, 'scripts', 'lib', 'launch-browser.mjs');
  if (!existsSync(launcher)) {
    throw new EnvironmentError(`找不到画图技能的浏览器启动脚本：${launcher}\n出稿工具和画图技能（doc-figures）要并排放在同一个目录下。`);
  }
  const { launchBrowser } = await import(pathToFileURL(launcher).href);
  let browser;
  try {
    browser = await launchBrowser();
  } catch (error) {
    throw new EnvironmentError(error.message);
  }
  const page = await browser.newPage(page_options);
  return { browser, page };
}

/**
 * 打开一个 Mermaid 页面并等渲染完成；渲染失败或页面脚本报错时返回错误说明。
 * @param {object} page Playwright 页面
 * @param {string} source_dir 页面所在目录
 * @param {string} html_name 页面文件名
 * @returns {Promise<string>} 空字符串表示成功，否则为错误说明
 */
export async function openDiagram(page, source_dir, html_name) {
  const page_error_list = [];
  const on_error = (error) => page_error_list.push(String(error));
  page.on('pageerror', on_error);
  await page.goto(pathToFileURL(join(source_dir, html_name)).href);
  try {
    await page.waitForFunction(() => document.body.dataset.rendered, null, { timeout: RENDER_TIMEOUT });
  } catch (error) {
    page_error_list.push('等待渲染超时');
  }
  const state = await page.evaluate(() => ({
    rendered: document.body.dataset.rendered,
    error: document.body.dataset.error || '',
  }));
  page.off('pageerror', on_error);
  if (state.rendered !== '1' || page_error_list.length > 0) {
    return state.error || page_error_list.join('; ') || '渲染失败';
  }
  return '';
}
