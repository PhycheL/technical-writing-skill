/**
 * 主题色：用户指明颜色时，在图的定义文件所在的目录里放一份 figure-theme.json，内容只有一项：{ "color": "#1F4E79" }。
 * 四个生成脚本（gen-figure.mjs、gen-layers.mjs、gen-composition.mjs、gen_gantt.mjs）都用本文件在定义所在的目录里找它：
 * 找到就照它上色，找不到就出黑白图（与没有主题这回事时逐字节相同）。上色的规则见 ../../references/look.md“颜色”。
 *
 * 一张图只用主题色、它的浅色、黑、白四种颜色：线和框用主题色，名称区填浅色，其余的框白底，字一律黑色。
 * 浅色是主题色与白按固定比例混出来的，比例见 TINT_SHARE。
 */
import fs from 'node:fs';
import path from 'node:path';

/** 主题文件的文件名 */
export const THEME_FILE = 'figure-theme.json';
/** 浅色里主题色占的比例，其余是白 */
export const TINT_SHARE = 0.15;
/** 主题色与白底的对比度低于它时报“需留意”：线和框在白纸上会很淡 */
export const MIN_CONTRAST = 3;
/** 把主题文件当成图的定义交给生成脚本时报的话 */
export const THEME_FILE_GIVEN = '这是主题文件，不是图的定义（主题文件放在定义旁边，生成脚本自己会找；对目录里的定义逐个调用生成脚本时跳过它）';

const COLOR_PATTERN = /^#[0-9A-Fa-f]{6}$/;

/**
 * 交给生成脚本的定义文件是不是主题文件。
 * @param {string} file 定义文件
 * @returns {boolean} 文件名是 figure-theme.json 时为 true
 */
export function isThemeFile(file) {
  return path.basename(file) === THEME_FILE;
}

/** 主题文件写错了：file 是主题文件的绝对路径，problem_list 是逐条的问题，每条以字段开头 */
export class ThemeError extends Error {
  /**
   * @param {string} file 主题文件
   * @param {string[]} problem_list 问题
   */
  constructor(file, problem_list) {
    super(`主题文件 ${file} 有错：${problem_list.join('；')}`);
    this.file = file;
    this.problem_list = problem_list;
  }
}

/**
 * 十六进制颜色的红、绿、蓝三个分量。
 * @param {string} color 形如 #1F4E79
 * @returns {number[]} 0～255 的三个数
 */
function channelsOf(color) {
  return [1, 3, 5].map((start) => parseInt(color.slice(start, start + 2), 16));
}

/**
 * 主题色与白混出浅色：每个分量取 主题 × TINT_SHARE + 255 × (1 - TINT_SHARE)，四舍五入。
 * @param {string} color 主题色
 * @returns {string} 浅色，大写十六进制
 */
export function tintOf(color) {
  return `#${channelsOf(color)
    .map((value) => Math.round(value * TINT_SHARE + 255 * (1 - TINT_SHARE)).toString(16).padStart(2, '0'))
    .join('')
    .toUpperCase()}`;
}

/**
 * 颜色与白底的对比度（WCAG 的算法，1～21）。
 * @param {string} color 十六进制颜色
 * @returns {number} 对比度
 */
export function contrastWithWhite(color) {
  const [r, g, b] = channelsOf(color).map((value) => {
    const c = value / 255;
    return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  const luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b;
  return 1.05 / (luminance + 0.05);
}

/**
 * 在定义所在的目录里找主题文件并读出来。
 * @param {string} dir 定义文件所在的目录
 * @returns {{ color: string, tint: string, file: string, notice: string } | null} 主题：主题色、浅色、主题文件的绝对路径、
 *   “需留意”的说明（没有时为空串）；目录里没有主题文件时为 null
 * @throws {ThemeError} 主题文件写错时：JSON 写法不对、不是对象、多了字段、缺 color、color 不是 # 加 6 位十六进制数
 */
export function loadTheme(dir) {
  const file = path.resolve(dir, THEME_FILE);
  if (!fs.existsSync(file)) return null;
  let content;
  try {
    content = JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (error) {
    throw new ThemeError(file, [`JSON 写法有误：${error.message}`]);
  }
  if (typeof content !== 'object' || content === null || Array.isArray(content)) {
    throw new ThemeError(file, ['应为一个对象，只写 color，如 { "color": "#1F4E79" }']);
  }
  const problem_list = Object.keys(content)
    .filter((key) => key !== 'color')
    .map((key) => `${key}：没有这个字段，主题文件里只写 color`);
  if (content.color === undefined) problem_list.push('color：缺少，写成 { "color": "#1F4E79" }');
  else if (typeof content.color !== 'string' || !COLOR_PATTERN.test(content.color)) {
    problem_list.push(`color：取值 ${JSON.stringify(content.color)} 不对，要写成 # 加 6 位十六进制数，如 "#1F4E79"`);
  }
  if (problem_list.length) throw new ThemeError(file, problem_list);
  const contrast = contrastWithWhite(content.color);
  const notice = contrast < MIN_CONTRAST
    ? `主题色 ${content.color} 与白底的对比度只有 ${(Math.floor(contrast * 10) / 10).toFixed(1)}:1，低于 ${MIN_CONTRAST}:1，线和框印在白纸上会很淡。`
      + '色值是用户给的：照用，把这一点告诉用户，建议换深一些的颜色，由用户定；是写图时自己取的：换一个与白底对比度不低于 4.5:1 的'
    : '';
  return { color: content.color, tint: tintOf(content.color), file, notice };
}

/**
 * 用了主题时，生成脚本打印的那一行：用了哪个主题色、浅色是什么、出自哪个主题文件。
 * @param {{ color: string, tint: string, file: string }} theme 主题
 * @returns {string} 一行说明
 */
export function themeLine(theme) {
  return `主题色 ${theme.color}（浅色 ${theme.tint}），出自 ${theme.file}`;
}
