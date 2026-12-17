#!/usr/bin/env node
/**
 * doc-figures 的对照测试：同一批样例定义分别交给旧脚本（ref/ 里投标技术方案与用户手册的版本）和
 * 新脚本（skills/doc-figures/scripts/），比较生成的 HTML、PNG 与压平后的静态 SVG，并跑各脚本的自检；
 * 再查技能目录里不该出现的词。
 *
 * 用法：node tests/doc-figures/run.mjs [--keep] [--png-size-only]
 *   --keep           保留系统临时目录里的输出，便于看图；缺省跑完删掉。
 *   --png-size-only  放宽 PNG 的比较：字节不同时只比尺寸，结果里逐张注明、汇总里写明用了这个开关。缺省要求逐字节相同。
 *
 * 新旧输出除了下面几处有意的改动，必须逐字节相同，PNG 也一样。只有对照图例外：render-figures.mjs --sheet 和
 * check-layers.mjs 拼的 sheet-N.png 只给人一次过目多张图，不是交付物，偶有一级灰度的差别，新旧只比尺寸。
 * 汇总里逐字节比的张数与只比尺寸的对照图张数分开报。
 *   改动 1：浏览器查找只认 FIGURE_PLAYWRIGHT_DIR、FIGURE_BROWSER_CHANNEL；没设变量时自己找系统临时目录下的 figure-playwright，设了就不找
 *   改动 2：层次框图原子框字数缺省 6～10
 *   改动 3：层次框图 --split 给每张图另出单图页面
 *   改动 4：构造型写中文时报错、不生成
 *   改动 5：英文放行词表只留通行缩写，去掉行业词与编程语言名
 *   改动 6：文件头、注释、报错里的路径与技能名
 *   改动 7：层次框图只有一张图时，定义可以不套 diagrams
 *   改动 8：check-layers.mjs 按次序定位各张图，不拿 id 拼选择器，数字开头的图 id 也能截图
 *   改动 9：--split 的单图页面与合并页面是同一个文件时报错，一个文件也不写
 *   改动 10：shot.mjs 的 annotate 等两帧、标注画稳才返回；旧脚本不等，对照时由测试驱动给旧脚本补上同样的等待
 *   改动 11：压平时多图页面不导出：每张图都有单图页面（同名、只放这张图、图 id 与文件名相同）一起压平时打印一行“跳过”，
 *            缺了或对不上就报失败、列出这些图 id；旧脚本只导出第一张、不报。对不上的情形在 tests/doc-output/visio/run_visio.py 里测
 *   改动 12：甘特图的进度数据 month_weeks、weeks_per_month 都不写时按真实公历周次算（一周归它的星期四所在的月），旧脚本按每月 4 周；
 *            打印的时槽数取算出来的数，数据不写 total_slots 时旧脚本打印“undefined”。技能里的甘特图样例因此改成真实周次（第五节）；
 *            新旧对照仍用原样例作输入，它写了 weeks_per_month: 4，两边输出相同
 *   改动 13：shot.mjs 的框和标签都限在视口以内：框越出视口的那一条边收回来，标签挪回视口里；旧脚本只让放在上方的标签不越出顶边。
 *            现有样例的框和标签都在视口里，截图不变（第六节）
 *   改动 14：render-figures.mjs 认以“-”开头的文件名关键字，前面加 -- 也认；参数写错时退出码 2、打印用法，旧脚本抛栈；
 *            --per-sheet 只认 4、5、6，旧脚本 4.5 也放过（第十三节）
 *   改动 15：shot.mjs 的 annotate 多一种标签放法 label_side 'inside'，标签放在框内的一个角，label_corner 选哪个角（缺省左上角），
 *            写错报错；别的放法不变，现有样例的截图不变（第六节）
 *   改动 16：甘特图的进度节点在菱形旁的标签、图例、说明栏三处统一用 display_id（没写时用 id）；旧脚本前两处用 id。新旧逐字节比
 *            的输入去掉 display_id，两边输出相同；样例去掉两个脚本都不读的 end_month 和任务上的 node（第五节）
 *   改动 17：gen-layers.mjs 的 limits 可以写在单张图里，逐项盖过外层的；只影响自检，页面不变（第四节）
 *   改动 18：甘特图脚本不查图里的文字：数据里写了“里程碑”“M1”“旬”“春节”照样出图；--allow-milestones 去掉了，按未知选项处理
 *            （退出码 2、打印用法、不写文件）。旧脚本出现“旬”“春节”报“禁词拦截”、不出图，没加 --allow-milestones 时“里程碑”和
 *            M1～M9 也报。样例里没有这几样，新旧逐字节比的输出不变（第五节）
 *
 * 部署图的运行环境画成 UML 的关键字 «executionEnvironment»；定义里写 executionEnvironment，旧写法 execution environment 照样认（第十节）。
 * 技能里有三个 UML 样例照规定改过内容（见 CHANGED_SAMPLE_MAP），不再与原样例相同，改查它们能生成、自检没有问题；
 * 新旧对比仍用原样例作输入。
 *
 * 用例图、部署图是新图种，旧脚本画不了，不作对照（第十节）：两份重现旧样例的定义（fixtures/）、技能里的两个样例和
 * fixtures/counterexamples/ 里该画出来的反例要能生成、自检没有问题，四张图的尺寸和压平后各种图元的个数是定下的数；
 * 静态 SVG 里逐条线核对两端落在哪个形状的轮廓上、方向、虚实和两端的符号；该拦住的反例和定义写错的各种情形要报错、
 * 不生成，报错的字段和说明是定下的；把画对的 HTML 改坏，自检要报得出。
 * 第十一节是组件图的两个反例（也在 fixtures/counterexamples/）：挤在一起的箭头压平后各归各的线；线和标签不进无关的分组框。
 * 第十二节是上色，也没有旧脚本可对照：十种图（技能里 UML 七种的样例，层次框图的样例与 fixtures/layers-multi.json，组成图、
 * 甘特图的样例）拷进临时目录，放主题文件出一套、不放出一套对照。生成的输出除主题那一行外相同，自检的输出相同，PNG 尺寸相同、
 * 有主题色的像素；静态 SVG 去掉颜色后相同，逐个图元的颜色照 look.md“颜色”（字不变，黑线和实心图形换主题色，名称区填浅色，
 * 填浅色的个数是定下的数）；层次框图的层间说明连同两侧的 ⇧ 在截图和静态 SVG 里都是黑字。主题文件写错的五种情形，四个生成脚本
 * 都报错、写明文件和字段、不生成，退出码与定义有错时相同；把主题文件本身当定义交给四个生成脚本，报“这是主题文件”，同样不生成、
 * 退出码相同；主题色太浅时报“需留意”、分用户给的与自己取的说怎么办、照常生成。
 *
 * 运行要求：Node、本机 Chrome；playwright-core 装在系统临时目录下的 figure-playwright，或用 FIGURE_PLAYWRIGHT_DIR 指明。
 * 旧脚本用各自的环境变量（FIGURE_*、LAYER_*、SHOT_*）找它；新脚本只在装在别处时才给 FIGURE_PLAYWRIGHT_DIR。
 * 退出码：全部通过为 0，有不通过的为 1，缺运行环境为 2。
 */
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import zlib from 'node:zlib';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(HERE, '../..');
const SKILL = path.join(REPO, 'skills/doc-figures');
const NEW = path.join(SKILL, 'scripts');
const ASSETS = path.join(SKILL, 'assets/examples');
const FIXTURES = path.join(HERE, 'fixtures');
const BID = path.join(REPO, 'ref/bid-technical-proposal');
const OLD = {
  figure: path.join(BID, 'scripts/figure'),
  gantt: path.join(BID, 'scripts/schedule/gen_gantt.mjs'),
  export: path.join(BID, 'scripts/visio/export-html-to-svg.mjs'),
  shot: path.join(REPO, 'ref/user-manual/scripts/shot.mjs'),
};
const UML_NAME_LIST = ['activity-version-publish', 'class-version-model', 'component-version-arch', 'sequence-version-publish', 'state-form-version'];
/** 技能里照规定改过内容的 UML 样例，及改了什么 */
const CHANGED_SAMPLE_MAP = {
  'activity-version-publish': '校验框只写“校验字段与长度规则”，提交由设计人员一侧的“[确认发布]”表达',
  'component-version-arch': '“版本登记”“差异对比”两项内容分两行写，标签放在第 3 段',
  'state-form-version': '待审核经选择伪状态引出“[批准]”“[驳回]”',
};
/** 改动 5 从放行词表里移出的词 */
const REMOVED_WORD_LIST = ['DDS', 'IDL', 'ICD', 'GJB438', 'QoS', 'LSB', 'MSB', 'BCD', 'Java', 'C', 'C++'];

const keep = process.argv.includes('--keep');
const png_size_only = process.argv.includes('--png-size-only');

// ---------- 运行环境 ----------

const DEFAULT_PW_LIST = [path.join(os.tmpdir(), 'figure-playwright'), '/tmp/figure-playwright'];
const pw_dir = process.env.FIGURE_PLAYWRIGHT_DIR || DEFAULT_PW_LIST.find((dir) => fs.existsSync(dir));
if (!pw_dir || !fs.existsSync(pw_dir)) {
  console.error('找不到 playwright-core。在系统临时目录装一份：');
  console.error(`  npm install playwright-core --prefix ${DEFAULT_PW_LIST[0]} --cache ${DEFAULT_PW_LIST[0]}/npm-cache`);
  process.exit(2);
}
const pw_is_default = DEFAULT_PW_LIST.includes(path.resolve(pw_dir));
const channel = process.env.FIGURE_BROWSER_CHANNEL;
const BASE_ENV = Object.fromEntries(
  Object.entries(process.env).filter(([key]) => !/^(FIGURE|LAYER|SHOT)_(PLAYWRIGHT_DIR|BROWSER_CHANNEL)$/.test(key)),
);
const OLD_ENV = {
  ...BASE_ENV,
  FIGURE_PLAYWRIGHT_DIR: pw_dir,
  LAYER_PLAYWRIGHT_DIR: pw_dir,
  SHOT_PLAYWRIGHT_DIR: pw_dir,
  ...(channel ? { FIGURE_BROWSER_CHANNEL: channel, LAYER_BROWSER_CHANNEL: channel, SHOT_BROWSER_CHANNEL: channel } : {}),
};
const NEW_ENV = {
  ...BASE_ENV,
  ...(pw_is_default ? {} : { FIGURE_PLAYWRIGHT_DIR: pw_dir }),
  ...(channel ? { FIGURE_BROWSER_CHANNEL: channel } : {}),
};

const WORK = fs.mkdtempSync(path.join(os.tmpdir(), 'doc-figures-test-'));
const OLD_ROOT = path.join(WORK, 'old');
const NEW_ROOT = path.join(WORK, 'new');
const IN_ROOT = path.join(WORK, 'in');
const CWD = path.join(WORK, 'cwd');
for (const dir of [OLD_ROOT, NEW_ROOT, IN_ROOT, CWD]) fs.mkdirSync(dir, { recursive: true });

// ---------- 小工具 ----------

const result_list = [];
const diff_list = [];
const png_stat = { bytes: 0, differ: 0, sheet: 0 };

/**
 * 记一项检查。
 * @param {string} name 检查项
 * @param {boolean} ok 是否通过
 * @param {string} [note] 说明
 * @returns {boolean} 是否通过
 */
function check(name, ok, note = '') {
  result_list.push({ name, ok, note });
  console.log(`${ok ? '通过  ' : '不通过'}  ${name}${note ? `：${note}` : ''}`);
  return ok;
}

/**
 * 记一处新旧输出的差别，以及它出自哪一处改动。
 * @param {number} change 改动编号
 * @param {string} what 差别
 * @returns {void}
 */
function expectDiff(change, what) {
  diff_list.push({ change, what });
}

/**
 * 用当前的 Node 跑一个脚本。
 * @param {string} script 脚本路径
 * @param {string[]} args 参数
 * @param {object} env 环境变量
 * @returns {{ status: number, stdout: string, stderr: string }} 结果
 */
function run(script, args, env) {
  const result = spawnSync(process.execPath, [script, ...args], { cwd: CWD, env, encoding: 'utf8', timeout: 300000, maxBuffer: 64 * 1024 * 1024 });
  return { status: result.status, stdout: result.stdout || '', stderr: (result.stderr || '') + (result.error ? String(result.error) : '') };
}

/**
 * 把输出里的新旧目录换成同一个记号，便于逐字比较。
 * @param {string} text 输出
 * @returns {string} 换过的输出
 */
function norm(text) {
  return text.split(OLD_ROOT).join('<目录>').split(NEW_ROOT).join('<目录>');
}

/**
 * 新旧两次运行的退出码与输出是否相同。
 * @param {object} a 一次运行
 * @param {object} b 另一次运行
 * @returns {boolean} 是否相同
 */
function sameRun(a, b) {
  return a.status === b.status && norm(a.stdout) === norm(b.stdout) && norm(a.stderr) === norm(b.stderr);
}

/**
 * 输出的最后一行，用作说明。
 * @param {object} result 一次运行
 * @returns {string} 最后一行
 */
function lastLine(result) {
  const line_list = `${result.stdout}\n${result.stderr}`.split('\n').map((line) => line.trim()).filter(Boolean);
  return line_list.at(-1) || '';
}

/**
 * 两个文件是否逐字节相同。
 * @param {string} a 文件
 * @param {string} b 文件
 * @returns {boolean} 是否相同
 */
function sameFile(a, b) {
  return fs.existsSync(a) && fs.existsSync(b) && fs.readFileSync(a).equals(fs.readFileSync(b));
}

/**
 * PNG 的宽高。
 * @param {string} file PNG 文件
 * @returns {[number, number]} 宽与高
 */
function pngSize(file) {
  const buffer = fs.readFileSync(file);
  return [buffer.readUInt32BE(16), buffer.readUInt32BE(20)];
}

/**
 * 比较两张 PNG：要求逐字节相同。加了 --png-size-only 时，字节不同的退回只比尺寸，并注明。
 * @param {string} name 检查项
 * @param {string} a PNG
 * @param {string} b PNG
 * @returns {boolean} 是否通过
 */
function comparePng(name, a, b) {
  if (!fs.existsSync(a) || !fs.existsSync(b)) return check(name, false, '缺 PNG');
  if (sameFile(a, b)) {
    png_stat.bytes += 1;
    return check(name, true, 'PNG 逐字节相同');
  }
  png_stat.differ += 1;
  const [size_a, size_b] = [pngSize(a), pngSize(b)];
  const size_note = `${size_a.join('×')} 与 ${size_b.join('×')}`;
  if (!png_size_only) return check(name, false, `PNG 字节不同（${size_note}）`);
  return check(name, size_a.join() === size_b.join(), `PNG 字节不同，按 --png-size-only 只比了尺寸：${size_note}`);
}

/** 对照图的文件名：render-figures.mjs --sheet 与 check-layers.mjs 拼的 sheet-N.png */
const SHEET_NAME = /^sheet-\d+\.png$/;

/**
 * 比较两张对照图：只比尺寸。对照图只给人一次过目多张图，不是交付物，偶有一级灰度的差别。
 * @param {string} name 检查项
 * @param {string} a PNG
 * @param {string} b PNG
 * @returns {boolean} 是否通过
 */
function compareSheet(name, a, b) {
  if (!fs.existsSync(a) || !fs.existsSync(b)) return check(name, false, '缺 PNG');
  png_stat.sheet += 1;
  const [size_a, size_b] = [pngSize(a), pngSize(b)];
  return check(name, size_a.join() === size_b.join(), `${size_a.join('×')} 与 ${size_b.join('×')}`);
}

/**
 * 解出 PNG 的像素。只认截图脚本出的那种：8 位、RGB 或 RGBA、不隔行。
 * @param {string} file PNG 文件
 * @returns {{ channels: number, pixels: Buffer }} 每像素的通道数与逐行排列的像素
 */
function decodePng(file) {
  const buffer = fs.readFileSync(file);
  const idat_list = [];
  let [width, height, depth, color, interlace] = [0, 0, 0, 0, 0];
  for (let offset = 8; offset < buffer.length; ) {
    const length = buffer.readUInt32BE(offset);
    const type = buffer.toString('ascii', offset + 4, offset + 8);
    const data = buffer.subarray(offset + 8, offset + 8 + length);
    if (type === 'IHDR') [width, height, depth, color, interlace] = [data.readUInt32BE(0), data.readUInt32BE(4), data[8], data[9], data[12]];
    else if (type === 'IDAT') idat_list.push(data);
    else if (type === 'IEND') break;
    offset += 12 + length;
  }
  if (depth !== 8 || ![2, 6].includes(color) || interlace !== 0) throw new Error(`${file}：不支持的 PNG（位深 ${depth}，颜色类型 ${color}，隔行 ${interlace}）`);
  const channels = color === 6 ? 4 : 3;
  const stride = width * channels;
  const raw = zlib.inflateSync(Buffer.concat(idat_list));
  const pixels = Buffer.alloc(stride * height);
  for (let y = 0; y < height; y += 1) {
    const filter = raw[y * (stride + 1)];
    const line = raw.subarray(y * (stride + 1) + 1, (y + 1) * (stride + 1));
    const row = pixels.subarray(y * stride, (y + 1) * stride);
    const prev = y ? pixels.subarray((y - 1) * stride, y * stride) : null;
    for (let x = 0; x < stride; x += 1) {
      const left = x >= channels ? row[x - channels] : 0;
      const up = prev ? prev[x] : 0;
      const up_left = prev && x >= channels ? prev[x - channels] : 0;
      let predictor = 0;
      if (filter === 1) predictor = left;
      else if (filter === 2) predictor = up;
      else if (filter === 3) predictor = (left + up) >> 1;
      else if (filter === 4) {
        const p = left + up - up_left;
        const [pa, pb, pc] = [Math.abs(p - left), Math.abs(p - up), Math.abs(p - up_left)];
        predictor = pa <= pb && pa <= pc ? left : pb <= pc ? up : up_left;
      }
      row[x] = (line[x] + predictor) & 255;
    }
  }
  return { channels, pixels };
}

/**
 * 数 PNG 里标注红（#E02424 一类）的像素。
 * @param {string} file PNG 文件
 * @returns {number} 红色像素数；文件不在时为 -1
 */
function redPixelCount(file) {
  if (!fs.existsSync(file)) return -1;
  const { channels, pixels } = decodePng(file);
  let count = 0;
  for (let index = 0; index < pixels.length; index += channels) {
    if (pixels[index] >= 180 && pixels[index + 1] <= 100 && pixels[index + 2] <= 100) count += 1;
  }
  return count;
}

/**
 * 比较两个目录里某种扩展名的全部文件。
 * @param {string} label 检查项前缀
 * @param {string} dir_a 目录
 * @param {string} dir_b 目录
 * @param {string} ext 扩展名
 * @returns {void}
 */
function compareDir(label, dir_a, dir_b, ext) {
  const listOf = (dir) => (fs.existsSync(dir) ? fs.readdirSync(dir).filter((name) => name.endsWith(ext)).sort() : []);
  const [list_a, list_b] = [listOf(dir_a), listOf(dir_b)];
  check(`${label}：文件清单相同`, list_a.length > 0 && list_a.join() === list_b.join(), `${list_a.length} 个`);
  for (const name of list_a) {
    const [file_a, file_b] = [path.join(dir_a, name), path.join(dir_b, name)];
    if (ext === '.png' && SHEET_NAME.test(name)) compareSheet(`${label}：${name}（对照图只比尺寸）`, file_a, file_b);
    else if (ext === '.png') comparePng(`${label}：${name}`, file_a, file_b);
    else check(`${label}：${name} 逐字节相同`, sameFile(file_a, file_b));
  }
}

/**
 * 取页面里各张层次框图的那一节，按图 id 索引。
 * @param {string} html 页面
 * @returns {Map<string, string>} 图 id 到那一节的 HTML
 */
function sectionMap(html) {
  const map = new Map();
  for (const section of html.match(/<section>[\s\S]*?<\/section>/g) || []) {
    const id = section.match(/class="diagram" id="([^"]+)"/)?.[1];
    if (id) map.set(id, section);
  }
  return map;
}

/**
 * 列出目录下的全部文件（递归）。
 * @param {string} dir 目录
 * @returns {string[]} 文件路径
 */
function walk(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) return walk(full);
    return [full];
  });
}

/**
 * 数静态 SVG 页面里的图元：椭圆、方框（其中虚线的）、折线（其中虚线的）、圆柱、文字。
 * @param {string} page 静态 SVG 页面
 * @returns {object} 各种图元的个数
 */
function svgCount(page) {
  const svg = page.slice(page.indexOf('<svg'));
  const tagsOf = (name) => svg.match(new RegExp(`<${name}\\s[^>]*>`, 'g')) || [];
  const [rect_list, polyline_list] = [tagsOf('rect'), tagsOf('polyline')];
  return {
    ellipse: tagsOf('ellipse').length,
    rect: rect_list.length,
    rect_dashed: rect_list.filter((tag) => tag.includes('stroke-dasharray')).length,
    polyline: polyline_list.length,
    polyline_dashed: polyline_list.filter((tag) => tag.includes('stroke-dasharray')).length,
    cylinder: (svg.match(/data-shape="cylinder"/g) || []).length,
    text: tagsOf('text').length,
  };
}

/**
 * 读静态 SVG 页面里的图元：方框、椭圆、圆柱、折线（各点、虚实、两端的符号）、文字（各行的字、坐标、字号、粗细）。
 * @param {string} page 静态 SVG 页面
 * @returns {object} 各种图元
 */
function svgParts(page) {
  const svg = page.slice(page.indexOf('<svg'));
  const valueOf = (tag, name) => tag.match(new RegExp(`\\s${name}="([^"]*)"`))?.[1];
  const numberOf = (tag, name) => Number(valueOf(tag, name));
  const markerOf = (tag, name) => valueOf(tag, name)?.match(/#([\w-]+)/)?.[1] || 'none';
  return {
    rect_list: (svg.match(/<rect\s[^>]*>/g) || []).map((tag) => {
      const [x, y] = [numberOf(tag, 'x'), numberOf(tag, 'y')];
      return { x1: x, y1: y, x2: x + numberOf(tag, 'width'), y2: y + numberOf(tag, 'height'), filled: valueOf(tag, 'fill') !== 'none', dashed: tag.includes('stroke-dasharray') };
    }),
    ellipse_list: (svg.match(/<ellipse\s[^>]*>/g) || []).map((tag) => ({ cx: numberOf(tag, 'cx'), cy: numberOf(tag, 'cy'), rx: numberOf(tag, 'rx'), ry: numberOf(tag, 'ry') })),
    cylinder_list: (svg.match(/<g data-shape="cylinder"[^>]*>/g) || []).map((tag) => {
      const [x, y, w, h, cap] = ['data-x', 'data-y', 'data-w', 'data-h', 'data-cap-h'].map((name) => numberOf(tag, name));
      return { x1: x, y1: y, x2: x + w, y2: y + h, cap };
    }),
    polyline_list: (svg.match(/<polyline\s[^>]*>/g) || []).map((tag) => ({
      point_list: valueOf(tag, 'points').trim().split(/\s+/).map((pair) => pair.split(',').map(Number)),
      dashed: tag.includes('stroke-dasharray'),
      start: markerOf(tag, 'marker-start'),
      end: markerOf(tag, 'marker-end'),
    })),
    text_list: (svg.match(/<text\s[^>]*>[\s\S]*?<\/text>/g) || []).map((tag) => {
      const span_list = [...tag.matchAll(/<tspan(\s[^>]*)>([^<]*)<\/tspan>/g)].map(([, attr, text]) => ({
        x: numberOf(attr, 'x'), y: numberOf(attr, 'y'), size: numberOf(attr, 'font-size'), bold: attr.includes('font-weight="bold"'), text,
      }));
      return { x: span_list[0]?.x, y: span_list[0]?.y, span_list, text: span_list.map((span) => span.text).join('') };
    }),
  };
}

/** 人形（与 grid-figures.mjs 一致）：宽 34、高 66，连线停在人形外侧 6 像素处，从下方来的线停在名字下面 */
const ACTOR = { half_w: 17, height: 66, gap: 6 };

/**
 * 定义里每个节点在静态 SVG 里的形状：按节点的字（去掉前面的构造型）找到文字；用例取圈住它的椭圆，参与者取它正上方的人形，
 * 数据存储取圈住它的圆柱，其余节点取圈住它的方框。
 * @param {object} definition 定义
 * @param {object} parts 静态 SVG 的图元
 * @returns {Map<string, object>} 节点 id 到形状（kind 为 ellipse、actor、cylinder、box）
 */
function svgNodes(definition, parts) {
  const map = new Map();
  const areaOf = (box) => (box.x2 - box.x1) * (box.y2 - box.y1);
  for (const node of definition.nodes) {
    const kind = node.kind || (definition.type === 'usecase' ? 'usecase' : 'component');
    const text = node.text.replace(/\n/g, '');
    const label = parts.text_list.find((item) => item.text.replace(/^«[^»]*»/, '') === text);
    if (!label) continue;
    const [x, y] = [label.x, label.y];
    const within = (box) => x > box.x1 && x < box.x2 && y > box.y1 && y < box.y2;
    if (kind === 'actor') {
      const head = parts.ellipse_list.filter((item) => item.rx === item.ry && Math.abs(item.cx - x) < 1 && item.cy < y).sort((a, b) => b.cy - a.cy)[0];
      if (head) map.set(node.id, { kind: 'actor', cx: head.cx, top: head.cy - head.ry, bottom: label.span_list.at(-1).y });
    } else if (kind === 'usecase') {
      const ellipse = parts.ellipse_list.filter((item) => ((x - item.cx) / item.rx) ** 2 + ((y - item.cy) / item.ry) ** 2 < 1).sort((a, b) => a.rx * a.ry - b.rx * b.ry)[0];
      if (ellipse) map.set(node.id, { kind: 'ellipse', ...ellipse });
    } else if (kind === 'database') {
      const cylinder = parts.cylinder_list.filter(within).sort((a, b) => areaOf(a) - areaOf(b))[0];
      if (cylinder) map.set(node.id, { kind: 'cylinder', ...cylinder });
    } else {
      const box = parts.rect_list.filter((item) => item.filled && within(item)).sort((a, b) => areaOf(a) - areaOf(b))[0];
      if (box) map.set(node.id, { kind: 'box', ...box });
    }
  }
  return map;
}

/**
 * 沿进线方向，线端离形状的轮廓还差多远：正数是没碰到，负数是穿进去；偏到形状以外（沿线碰不到它）时为 null。
 * 参与者一端停在人形外侧 6 像素的边上，从下方来的停在名字下面。
 * @param {object} shape 形状（svgNodes 的一项）
 * @param {number[]} point 线端
 * @param {number[]} before 线端前面的那个折点
 * @returns {number|null} 像素
 */
function contourGap(shape, point, before) {
  const horizontal = Math.abs(point[0] - before[0]) >= Math.abs(point[1] - before[1]);
  const sign = horizontal ? Math.sign(point[0] - before[0]) : Math.sign(point[1] - before[1]);
  const [along, across] = horizontal ? point : [point[1], point[0]];
  let low;
  let high;
  if (shape.kind === 'ellipse') {
    const [center, half, center_across, half_across] = horizontal ? [shape.cx, shape.rx, shape.cy, shape.ry] : [shape.cy, shape.ry, shape.cx, shape.rx];
    const ratio = (across - center_across) / half_across;
    if (Math.abs(ratio) >= 1) return null;
    const reach = half * Math.sqrt(1 - ratio * ratio);
    [low, high] = [center - reach, center + reach];
  } else if (shape.kind === 'actor') {
    if (horizontal) {
      if (across < shape.top || across > shape.top + ACTOR.height) return null;
      [low, high] = [shape.cx - ACTOR.half_w - ACTOR.gap, shape.cx + ACTOR.half_w + ACTOR.gap];
    } else {
      if (Math.abs(across - shape.cx) > ACTOR.half_w) return null;
      if (sign < 0) {
        // 从下方来：停在名字最后一行的基线往下 8 像素以内
        if (along > shape.bottom + 8) return along - shape.bottom - 8;
        return along < shape.bottom - 1 ? along - shape.bottom + 1 : 0;
      }
      [low, high] = [shape.top - ACTOR.gap, shape.top + ACTOR.height];
    }
  } else if (shape.kind === 'cylinder') {
    const radius = shape.cap / 2;
    if (horizontal) {
      if (across < shape.y1 + radius || across > shape.y2 - radius) return null;
      [low, high] = [shape.x1, shape.x2];
    } else {
      const ratio = (across - (shape.x1 + shape.x2) / 2) / ((shape.x2 - shape.x1) / 2);
      if (Math.abs(ratio) >= 1) return null;
      const bulge = radius * Math.sqrt(1 - ratio * ratio);
      [low, high] = [shape.y1 + radius - bulge, shape.y2 - radius + bulge];
    }
  } else {
    const [from, to] = horizontal ? [shape.y1, shape.y2] : [shape.x1, shape.x2];
    if (across < from || across > to) return null;
    [low, high] = horizontal ? [shape.x1, shape.x2] : [shape.y1, shape.y2];
  }
  return sign > 0 ? low - along : along - high;
}

/**
 * 定义里一条线该是虚线还是实线、两端是什么符号（静态 SVG 的 marker 名，没有为 none），照 usecase.md、deployment.md 与 component.md。
 * @param {object} definition 定义
 * @param {object} edge 连线
 * @returns {{ dashed: boolean, start: string, end: string }} 线型与两端
 */
function expectedEnds(definition, edge) {
  if (definition.type === 'usecase') {
    const rel = edge.rel || 'association';
    const end = { association: 'none', include: 'open-arrow', extend: 'open-arrow', generalization: 'hollow-triangle' }[rel];
    return { dashed: rel === 'include' || rel === 'extend', start: 'none', end };
  }
  const dashed = edge.line === 'dashed';
  const head = dashed ? 'open-arrow' : 'filled-triangle';
  const arrow = edge.arrow || (definition.type === 'deployment' ? 'none' : 'end');
  return { dashed, start: ['start', 'both'].includes(arrow) ? head : 'none', end: ['end', 'both'].includes(arrow) ? head : 'none' };
}

/**
 * 逐条核对静态 SVG 里的线：两端各落在哪个形状的轮廓上（差 1.5 像素以内）、方向、虚实、两端的符号，都与定义对照。
 * oriented 为 true 时（用例图、部署图）线要从 from 画到 to；为 false 时（组件图）方向不论，符号要在定义说的那一端。
 * 人形的几笔不算线；多出来的线（如没认成箭头的散笔）也报。
 * @param {object} definition 定义
 * @param {string} page 静态 SVG 页面
 * @param {boolean} oriented 线是否按 from → to 画
 * @returns {{ problem_list: string[], count: number }} 对不上的地方与核对过的线数
 */
function edgeProblems(definition, page, oriented) {
  const parts = svgParts(page);
  const node_map = svgNodes(definition, parts);
  const problem_list = definition.nodes.filter((node) => !node_map.has(node.id)).map((node) => `找不到节点“${node.id}”的形状`);
  const actor_list = [...node_map.values()].filter((shape) => shape.kind === 'actor');
  const inFigure = ([x, y]) => actor_list.some((shape) => Math.abs(x - shape.cx) <= ACTOR.half_w + 0.5 && y >= shape.top - 0.5 && y <= shape.top + ACTOR.height + 0.5);
  const touch = (point, before) => {
    let best = null;
    for (const [id, shape] of node_map) {
      const gap = contourGap(shape, point, before);
      if (gap !== null && (!best || Math.abs(gap) < Math.abs(best.gap))) best = { id, gap };
    }
    return best;
  };
  const found_list = parts.polyline_list
    .filter((line) => !line.point_list.every(inFigure))
    .map((line) => ({ line, start: touch(line.point_list[0], line.point_list[1]), end: touch(line.point_list.at(-1), line.point_list.at(-2)) }));
  const used = new Set();
  let count = 0;
  definition.edges.forEach((edge, index) => {
    const name = `edges[${index}]（${edge.from} → ${edge.to}）`;
    const expect = expectedEnds(definition, edge);
    const free = found_list.filter((item) => !used.has(item));
    let match = free.find((item) => item.start?.id === edge.from && item.end?.id === edge.to);
    let flipped = false;
    if (!match) {
      match = free.find((item) => item.start?.id === edge.to && item.end?.id === edge.from);
      flipped = Boolean(match);
    }
    if (!match) {
      problem_list.push(`${name}：找不到两端分别落在这两个节点上的线`);
      return;
    }
    used.add(match);
    count += 1;
    if (flipped && oriented) problem_list.push(`${name}：线是从 ${edge.to} 画到 ${edge.from} 的，方向反了`);
    const [start, end] = flipped ? [match.end, match.start] : [match.start, match.end];
    const [start_marker, end_marker] = flipped ? [match.line.end, match.line.start] : [match.line.start, match.line.end];
    for (const [what, gap] of [['起点', start.gap], ['终点', end.gap]]) {
      if (gap > 1.5) problem_list.push(`${name}：${what}离轮廓还有 ${gap.toFixed(1)} 像素`);
      if (gap < -1.5) problem_list.push(`${name}：${what}穿进形状 ${(-gap).toFixed(1)} 像素`);
    }
    if (match.line.dashed !== expect.dashed) problem_list.push(`${name}：应为${expect.dashed ? '虚线' : '实线'}`);
    if (start_marker !== expect.start || end_marker !== expect.end) problem_list.push(`${name}：两端的符号是 ${start_marker}、${end_marker}，应为 ${expect.start}、${expect.end}`);
  });
  const extra_list = found_list.filter((item) => !used.has(item));
  if (extra_list.length) problem_list.push(`多出 ${extra_list.length} 条线：${extra_list.map((item) => item.line.point_list.map((point) => point.join(',')).join(' ')).join('；')}`);
  return { problem_list, count };
}

/**
 * 静态 SVG 里一条折线有没有哪一段进了方框的内部（框线本身不算）。
 * @param {number[][]} point_list 折线的点
 * @param {object} box 方框
 * @returns {boolean} 是否进了
 */
function polylineEnters(point_list, box) {
  const [x1, y1, x2, y2] = [box.x1 + 1.5, box.y1 + 1.5, box.x2 - 1.5, box.y2 - 1.5];
  return point_list.slice(1).some(([bx, by], index) => {
    const [ax, ay] = point_list[index];
    return Math.max(ax, bx) > x1 && Math.min(ax, bx) < x2 && Math.max(ay, by) > y1 && Math.min(ay, by) < y2;
  });
}

/**
 * 静态 SVG 里一段文字大致占的矩形：字号乘字数（英文字母算半个）作宽，基线往上一个字号、往下 4 像素作高。
 * @param {object} text 文字（svgParts 的一项）
 * @param {string} anchor 对齐：middle 或 start
 * @returns {object} 矩形
 */
function textBox(text, anchor = 'middle') {
  const width = Math.max(...text.span_list.map((span) => [...span.text].reduce((sum, char) => sum + (/[\x20-\x7e]/.test(char) ? 0.55 : 1), 0) * span.size));
  const x1 = anchor === 'middle' ? text.x - width / 2 : text.x;
  return { x1, y1: text.span_list[0].y - text.span_list[0].size, x2: x1 + width, y2: text.span_list.at(-1).y + 4 };
}

// ---------- 一、UML 五种图：生成、截图自检、压平 ----------

console.log('\n一、UML 五种图');
// 技能里的样例：没改过的与原样例相同；五个都要能生成、没有“需留意”、自检没有问题
for (const name of UML_NAME_LIST.filter((item) => !CHANGED_SAMPLE_MAP[item])) {
  check(`样例 ${name}.json 与原样例相同`, sameFile(path.join(ASSETS, `${name}.json`), path.join(BID, 'assets/examples', `${name}.json`)));
}
{
  const in_dir = path.join(IN_ROOT, 'uml-asset');
  const out_dir = path.join(NEW_ROOT, 'uml-asset');
  fs.mkdirSync(in_dir, { recursive: true });
  for (const name of UML_NAME_LIST) fs.copyFileSync(path.join(ASSETS, `${name}.json`), path.join(in_dir, `${name}.json`));
  const gen = run(path.join(NEW, 'gen-figure.mjs'), [in_dir, out_dir], NEW_ENV);
  const render = run(path.join(NEW, 'render-figures.mjs'), [out_dir], NEW_ENV);
  // gen-figure 先打印“名称：种类……”一行，它的“需留意”缩进列在下面
  const notice_map = new Map();
  let current = '';
  for (const line of gen.stdout.split('\n')) {
    const name = line.match(/^([\w-]+)：/)?.[1];
    if (name) current = name;
    else if (/^\s+需留意/.test(line)) notice_map.set(current, (notice_map.get(current) || 0) + 1);
  }
  for (const name of UML_NAME_LIST) {
    const notice_count = notice_map.get(name) || 0;
    const render_ok = render.stdout.split('\n').some((line) => line.startsWith(`${name}.html：`) && line.endsWith('没有问题'));
    const changed = CHANGED_SAMPLE_MAP[name] ? `（照规定改过：${CHANGED_SAMPLE_MAP[name]}）` : '';
    check(`样例 ${name}.json 能生成、自检没有问题${changed}`, gen.status === 0 && notice_count === 0 && render_ok, `需留意 ${notice_count} 处`);
  }
}
const uml_set_list = [
  { key: 'uml-bid', src: path.join(BID, 'assets/examples'), must_pass: true },
  { key: 'uml-sub', src: path.join(REPO, 'ref/subsystem-design/assets/examples'), must_pass: false },
];
for (const set of uml_set_list) {
  const in_dir = path.join(IN_ROOT, set.key);
  fs.mkdirSync(in_dir, { recursive: true });
  for (const name of UML_NAME_LIST) fs.copyFileSync(path.join(set.src, `${name}.json`), path.join(in_dir, `${name}.json`));
  const [out_old, out_new] = [path.join(OLD_ROOT, set.key), path.join(NEW_ROOT, set.key)];

  const gen_old = run(path.join(OLD.figure, 'gen-figure.mjs'), [in_dir, out_old], OLD_ENV);
  const gen_new = run(path.join(NEW, 'gen-figure.mjs'), [in_dir, out_new], NEW_ENV);
  check(`${set.key} gen-figure：退出码与输出相同`, sameRun(gen_old, gen_new), `退出码 ${gen_new.status}`);
  if (set.must_pass) check(`${set.key} gen-figure：定义检查没有错误`, gen_new.status === 0, lastLine(gen_new));
  else if (gen_new.status !== 0) {
    const error_line = `${gen_new.stdout}\n${gen_new.stderr}`.split('\n').find((line) => line.includes('错误：')) || '';
    console.log(`        说明：${set.key} 里有定义被拒，新旧相同：${error_line.trim()}`);
  }
  compareDir(`${set.key} HTML`, out_old, out_new, '.html');

  const [sheet_old, sheet_new] = [path.join(OLD_ROOT, `${set.key}-sheet`), path.join(NEW_ROOT, `${set.key}-sheet`)];
  const render_old = run(path.join(OLD.figure, 'render-figures.mjs'), [out_old, '--sheet', sheet_old], OLD_ENV);
  const render_new = run(path.join(NEW, 'render-figures.mjs'), [out_new, '--sheet', sheet_new], NEW_ENV);
  check(`${set.key} render-figures：退出码与自检输出相同`, sameRun(render_old, render_new), lastLine(render_new));
  if (set.must_pass) check(`${set.key} render-figures：自检没有问题`, render_new.status === 0, lastLine(render_new));
  compareDir(`${set.key} PNG`, out_old, out_new, '.png');
  compareDir(`${set.key} 对照图`, sheet_old, sheet_new, '.png');

  const [svg_old, svg_new] = [path.join(OLD_ROOT, `${set.key}-svg`), path.join(NEW_ROOT, `${set.key}-svg`)];
  const export_old = run(OLD.export, [out_old, svg_old], OLD_ENV);
  const export_new = run(path.join(NEW, 'export-html-to-svg.mjs'), [out_new, svg_new], NEW_ENV);
  check(`${set.key} 压平：退出码与输出相同`, sameRun(export_old, export_new) && export_new.status === 0, lastLine(export_new));
  compareDir(`${set.key} 静态 SVG`, svg_old, svg_new, '.html');
}

// ---------- 二、改动 4：构造型写中文 ----------

console.log('\n二、改动 4：构造型写中文');
{
  const in_dir = path.join(FIXTURES, 'stereotype-cn');
  const [out_old, out_new] = [path.join(OLD_ROOT, 'stereotype-cn'), path.join(NEW_ROOT, 'stereotype-cn')];
  const gen_old = run(path.join(OLD.figure, 'gen-figure.mjs'), [in_dir, out_old], OLD_ENV);
  const gen_new = run(path.join(NEW, 'gen-figure.mjs'), [in_dir, out_new], NEW_ENV);
  const html_count = (dir) => (fs.existsSync(dir) ? fs.readdirSync(dir).filter((name) => name.endsWith('.html')).length : 0);
  check('旧脚本照常生成三张图', gen_old.status === 0 && html_count(out_old) === 3, `退出码 ${gen_old.status}`);
  const error_count = (`${gen_new.stdout}${gen_new.stderr}`.match(/构造型“[^”]+”是中文/g) || []).length;
  const ok = check('新脚本逐个报出、不生成', gen_new.status === 1 && html_count(out_new) === 0 && error_count === 5, `退出码 ${gen_new.status}，报出 ${error_count} 处（节点、分组、参与者、类）`);
  if (ok) expectDiff(4, '中文构造型的组件节点、组件分组、时序参与者、类：旧脚本生成，新脚本报错、退出码 1');
}

// ---------- 三、改动 5：英文放行词表 ----------

console.log('\n三、改动 5：英文放行词表');
{
  const in_dir = path.join(FIXTURES, 'allow-list');
  const [out_old, out_new] = [path.join(OLD_ROOT, 'allow-list'), path.join(NEW_ROOT, 'allow-list')];
  const gen_old = run(path.join(OLD.figure, 'gen-figure.mjs'), [in_dir, out_old], OLD_ENV);
  const gen_new = run(path.join(NEW, 'gen-figure.mjs'), [in_dir, out_new], NEW_ENV);
  check('生成：退出码与输出相同', sameRun(gen_old, gen_new), `退出码 ${gen_new.status}`);
  compareDir('allow-list HTML', out_old, out_new, '.html');
  const render_old = run(path.join(OLD.figure, 'render-figures.mjs'), [out_old], OLD_ENV);
  const render_new = run(path.join(NEW, 'render-figures.mjs'), [out_new], NEW_ENV);
  const word_line = render_new.stdout.split('\n').find((line) => line.includes('不在放行清单里的英文')) || '';
  const word_list = (word_line.match(/英文：(.+)（/)?.[1] || '').split('、').filter(Boolean);
  check('旧词表放行这些词', !render_old.stdout.includes('不在放行清单里的英文'), lastLine(render_old));
  const ok = check(
    '新词表报出移出的词，CRC 照常放行',
    render_new.status === 1 && [...word_list].sort().join() === [...REMOVED_WORD_LIST].sort().join(),
    word_list.join('、'),
  );
  if (ok) expectDiff(5, `render-figures 对 ${REMOVED_WORD_LIST.join('、')} 报“不在放行清单里的英文”，退出码 1`);
  const render_allow = run(path.join(NEW, 'render-figures.mjs'), [out_new, '--allow', REMOVED_WORD_LIST.join(',')], NEW_ENV);
  check('新脚本加 --allow 后与旧脚本相同', sameRun(render_old, render_allow), lastLine(render_allow));
  compareDir('allow-list PNG', out_old, out_new, '.png');
}

// ---------- 四、层次框图：生成、单图页面、出图检查、压平 ----------

console.log('\n四、层次框图');
{
  const rules_text = fs.readFileSync(path.join(REPO, 'ref/layer-diagram/references/rules.md'), 'utf8');
  const rules_example = JSON.parse(rules_text.match(/## 6 定义的写法[\s\S]*?```json\n([\s\S]*?)\n```/)[1]);
  const rules_path = path.join(IN_ROOT, 'layers-rules.json');
  fs.writeFileSync(rules_path, JSON.stringify({ title: '层次框图规则里的例子', diagrams: [rules_example] }, null, 2));

  // 样例与新规则里的定义例子是同一张图
  const new_rules_text = fs.readFileSync(path.join(SKILL, 'references/layers/rules.md'), 'utf8');
  const new_rules_example = JSON.parse(new_rules_text.match(/## 6 定义的写法[\s\S]*?```json\n([\s\S]*?)\n```/)[1]);
  const asset = JSON.parse(fs.readFileSync(path.join(ASSETS, 'layers-example.json'), 'utf8'));
  check('样例 layers-example.json 就是规则第 6 节的定义例子', JSON.stringify(asset.diagrams) === JSON.stringify([new_rules_example]));

  // short_list：5 个字、应当报“框名字数不在 6～10 之间”的框名；各定义里 6 个字的框名一个也不该报
  const case_list = [
    { key: 'layers-rules', file: rules_path, short_list: [] },
    { key: 'layers-asset', file: path.join(ASSETS, 'layers-example.json'), short_list: [] },
    { key: 'layers-multi', file: path.join(FIXTURES, 'layers-multi.json'), short_list: ['指标库维护'] },
  ];
  /**
   * 定义里全部原子框的名字（含侧栏），字数照 gen-layers 的数法：去掉空格后的字符数。
   * @param {object} definition 层次框图定义
   * @returns {Array<{ name: string, length: number }>} 框名与字数
   */
  const atomsOf = (definition) => {
    const layer_list = definition.diagrams.flatMap((diagram) => [...diagram.layers, ...(diagram.side?.layers || [])]);
    return layer_list.flatMap((layer) => (layer.zones || []).flatMap((zone) => zone.atoms)).map((name) => ({ name, length: [...name.replace(/\s/g, '')].length }));
  };
  for (const { key, file, short_list } of case_list) {
    const definition = JSON.parse(fs.readFileSync(file, 'utf8'));
    const id_list = definition.diagrams.map((diagram, index) => diagram.id || `diagram-${index + 1}`);
    const [dir_old, dir_new] = [path.join(OLD_ROOT, key), path.join(NEW_ROOT, key)];
    fs.mkdirSync(dir_old, { recursive: true });
    fs.mkdirSync(dir_new, { recursive: true });
    const [page_old, page_new, page_plain] = [path.join(dir_old, 'page.html'), path.join(dir_new, 'page.html'), path.join(dir_new, 'page-plain.html')];
    const split_dir = path.join(dir_new, 'split');

    const gen_old = run(path.join(OLD.figure, 'gen-layers.mjs'), [file, page_old], OLD_ENV);
    const gen_new = run(path.join(NEW, 'gen-layers.mjs'), [file, page_new, '--split', split_dir], NEW_ENV);
    const gen_plain = run(path.join(NEW, 'gen-layers.mjs'), [file, page_plain], NEW_ENV);
    check(`${key} 合并页面与旧脚本逐字节相同`, gen_new.status === 0 && sameFile(page_old, page_new), `退出码 ${gen_new.status}`);
    check(`${key} 不加 --split 的用法照旧`, gen_plain.status === 0 && sameFile(page_old, page_plain));

    // 自检输出：去掉单图页面那几行（改动 3）与字数提示（改动 2）后与旧脚本相同
    const old_line_list = norm(gen_old.stdout).trim().split('\n');
    const new_line_list = norm(gen_new.stdout).trim().split('\n');
    const split_line_list = new_line_list.filter((line) => line.startsWith('已生成单图页面'));
    const length_line_list = new_line_list.filter((line) => line.includes('框名字数不在 6～10 之间'));
    const strip = (line_list) => line_list.filter((line) => !line.startsWith('已生成单图页面') && !line.includes('框名字数不在') && !line.startsWith('自检：'));
    check(`${key} 自检输出除改动 2、3 外与旧脚本相同`, strip(old_line_list).join('\n') === strip(new_line_list).join('\n') && split_line_list.length === id_list.length);
    if (split_line_list.length) expectDiff(3, `${key}：gen-layers 多打印 ${split_line_list.length} 行“已生成单图页面”`);
    {
      const reported_list = length_line_list.flatMap((line) => line.split('：').at(-1).trim().split('、'));
      const six_list = atomsOf(definition).filter(({ length }) => length === 6).map(({ name }) => name);
      const old_has = old_line_list.some((line) => line.includes('框名字数不在'));
      check(
        `${key} 字数提示只报 5 个字的框名，6 个字的不报，旧脚本不报`,
        reported_list.join('、') === short_list.join('、') && !six_list.some((name) => reported_list.includes(name)) && !old_has,
        `报了：${reported_list.join('、') || '没有'}；定义里 6 个字的框名 ${six_list.length} 个`,
      );
      if (length_line_list.length) expectDiff(2, `${key}：新脚本多一行“${length_line_list[0].trim()}”，末行的需留意计数随之加 1`);
    }

    // 单图页面：每张图一个文件，其中那一节与合并页面里的相同，没有导航
    const combined = sectionMap(fs.readFileSync(page_new, 'utf8'));
    for (const id of id_list) {
      const split_path = path.join(split_dir, `${id}.html`);
      const split_html = fs.existsSync(split_path) ? fs.readFileSync(split_path, 'utf8') : '';
      const split_sections = sectionMap(split_html);
      check(
        `${key} 单图页面 ${id}.html 只含这张图、与合并页面里的一节相同`,
        split_sections.size === 1 && split_sections.get(id) === combined.get(id) && !split_html.includes('<nav>'),
      );
    }

    // 出图检查：新旧对比，单图页面各查一次
    const [check_old, check_new] = [path.join(dir_old, 'check'), path.join(dir_new, 'check')];
    const layer_old = run(path.join(OLD.figure, 'check-layers.mjs'), [page_old, check_old], OLD_ENV);
    const layer_new = run(path.join(NEW, 'check-layers.mjs'), [page_new, check_new], NEW_ENV);
    check(`${key} check-layers：退出码与输出相同`, sameRun(layer_old, layer_new), lastLine(layer_new));
    check(`${key} check-layers：出图检查没有问题`, layer_new.status === 0, lastLine(layer_new));
    compareDir(`${key} 出图检查 PNG`, check_old, check_new, '.png');
    // 图在两个页面里的纵向位置不同，小数像素的取整可能让截图的高差 1 个 CSS 像素（2 倍图上 2 个像素）
    for (const id of id_list) {
      const split_check = path.join(dir_new, `check-split-${id}`);
      const split_run = run(path.join(NEW, 'check-layers.mjs'), [path.join(split_dir, `${id}.html`), split_check], NEW_ENV);
      const png = path.join(split_check, `${id}.png`);
      const [split_size, combined_size] = [fs.existsSync(png) ? pngSize(png) : [0, 0], pngSize(path.join(check_new, `${id}.png`))];
      const close = split_size[0] === combined_size[0] && Math.abs(split_size[1] - combined_size[1]) <= 2;
      check(
        `${key} 单图页面 ${id}.html 出图检查没有问题，${id}.png 与合并页面截的同宽、高差不过 1 个 CSS 像素`,
        split_run.status === 0 && close,
        `${split_size.join('×')} 与 ${combined_size.join('×')}`,
      );
    }

    // 压平：合并页面新旧对比（多图的合并页面见改动 11）；单图页面各压一次
    const [svg_old, svg_new, svg_split] = [path.join(dir_old, 'svg'), path.join(dir_new, 'svg'), path.join(dir_new, 'svg-split')];
    const export_old = run(OLD.export, [page_old, svg_old], OLD_ENV);
    const export_new = run(path.join(NEW, 'export-html-to-svg.mjs'), [page_new, svg_new], NEW_ENV);
    const shape_of = (text, name) => text.split('\n').find((line) => line.startsWith(name))?.replace(/^\S+ /, '') || '';
    if (id_list.length === 1) {
      check(`${key} 压平合并页面：退出码与输出相同`, sameRun(export_old, export_new) && export_new.status === 0, lastLine(export_new));
      compareDir(`${key} 静态 SVG`, svg_old, svg_new, '.html');
    } else {
      // 改动 11：单独压平多图页面报失败；与全部单图页面一起压平时跳过它；缺一张单图页面时报出缺的那张
      const lone_ok = check(
        `${key} 单独压平多图页面：报失败、列出缺单图页面的图 id、退出码 1、不写文件`,
        export_new.status === 1 && export_new.stderr.includes(`失败 page.html: 多图页面，缺这些图的单图页面：${id_list.join('、')}。`)
          && !fs.existsSync(path.join(svg_new, 'page.html')),
        export_new.stderr.trim().split('\n')[0],
      );
      if (lone_ok) expectDiff(11, `${key}：单独压平多图页面，旧脚本只导出第一张图（${shape_of(export_old.stdout, 'page.html')}）、退出码 ${export_old.status}；新脚本报失败、退出码 1`);
      const [together_dir, svg_together, part_dir, svg_part] = ['together', 'svg-together', 'part', 'svg-part'].map((name) => path.join(dir_new, name));
      for (const dir of [together_dir, part_dir]) {
        fs.mkdirSync(dir, { recursive: true });
        fs.copyFileSync(page_new, path.join(dir, 'page.html'));
      }
      for (const id of id_list) fs.copyFileSync(path.join(split_dir, `${id}.html`), path.join(together_dir, `${id}.html`));
      fs.copyFileSync(path.join(split_dir, `${id_list[0]}.html`), path.join(part_dir, `${id_list[0]}.html`));
      const together = run(path.join(NEW, 'export-html-to-svg.mjs'), [together_dir, svg_together], NEW_ENV);
      const skip_line_list = together.stdout.split('\n').filter((line) => line.startsWith('跳过 '));
      const together_ok = check(
        `${key} 多图页面与它的全部单图页面一起压平：只为多图页面打一行“跳过”，各单图页面都导出，退出码 0`,
        together.status === 0 && skip_line_list.length === 1 && skip_line_list[0].startsWith('跳过 page.html: 多图页面')
          && !fs.existsSync(path.join(svg_together, 'page.html')) && id_list.every((id) => fs.existsSync(path.join(svg_together, `${id}.html`))),
        skip_line_list[0] || lastLine(together),
      );
      if (together_ok) expectDiff(11, `${key}：多图页面与单图页面一起压平，新脚本多一行“${skip_line_list[0]}”，末行加“跳过 1 个多图页面”`);
      const part = run(path.join(NEW, 'export-html-to-svg.mjs'), [part_dir, svg_part], NEW_ENV);
      check(
        `${key} 缺一张单图页面时报失败，只列缺的那张，有的那张照常导出，退出码 1`,
        part.status === 1 && part.stderr.includes(`缺这些图的单图页面：${id_list.slice(1).join('、')}。`)
          && fs.existsSync(path.join(svg_part, `${id_list[0]}.html`)) && !fs.existsSync(path.join(svg_part, 'page.html')),
        part.stderr.trim().split('\n')[0],
      );
    }
    const export_split = run(path.join(NEW, 'export-html-to-svg.mjs'), [split_dir, svg_split], NEW_ENV);
    const first_shape = shape_of(export_old.stdout, 'page.html');
    const split_ok = id_list.every((id) => fs.existsSync(path.join(svg_split, `${id}.html`)) && shape_of(export_split.stdout, `${id}.html`).startsWith('[layer-diagram]'));
    check(
      `${key} 压平单图页面：每张图都压平了，第一张的尺寸与图元数同合并页面`,
      export_split.status === 0 && split_ok && shape_of(export_split.stdout, `${id_list[0]}.html`) === first_shape,
      first_shape,
    );
  }
  // 单图页面以图 id 作文件名：id 重复时停下
  const dup_path = path.join(IN_ROOT, 'layers-dup.json');
  const dup_definition = JSON.parse(fs.readFileSync(path.join(FIXTURES, 'layers-multi.json'), 'utf8'));
  dup_definition.diagrams[1].id = dup_definition.diagrams[0].id;
  fs.writeFileSync(dup_path, JSON.stringify(dup_definition));
  const dup_run = run(path.join(NEW, 'gen-layers.mjs'), [dup_path, path.join(NEW_ROOT, 'dup.html'), '--split', path.join(NEW_ROOT, 'dup-split')], NEW_ENV);
  check('--split 遇到重复的图 id 时报错停下', dup_run.status === 2 && dup_run.stderr.includes('图的 id 重复'), dup_run.stderr.trim());

  // 改动 7：只有一张图时不套 diagrams，与套了的输出相同；两样都没有时报错
  {
    const bare = JSON.parse(fs.readFileSync(path.join(ASSETS, 'layers-example.json'), 'utf8')).diagrams[0];
    const bare_path = path.join(IN_ROOT, 'layers-bare.json');
    const wrapped_path = path.join(IN_ROOT, 'layers-wrapped.json');
    fs.writeFileSync(bare_path, JSON.stringify(bare, null, 2));
    fs.writeFileSync(wrapped_path, JSON.stringify({ title: bare.title, diagrams: [bare] }, null, 2));
    const [bare_page, wrapped_page, old_page] = [path.join(NEW_ROOT, 'bare', 'page.html'), path.join(NEW_ROOT, 'wrapped', 'page.html'), path.join(OLD_ROOT, 'bare', 'page.html')];
    const bare_run = run(path.join(NEW, 'gen-layers.mjs'), [bare_path, bare_page], NEW_ENV);
    const wrapped_run = run(path.join(NEW, 'gen-layers.mjs'), [wrapped_path, wrapped_page], NEW_ENV);
    const same_output = bare_run.stdout.split(bare_page).join('<页面>') === wrapped_run.stdout.split(wrapped_page).join('<页面>');
    const ok = check(
      '只有一张图、不套 diagrams 的定义能生成，页面和输出与套了 diagrams 的相同',
      bare_run.status === 0 && sameFile(bare_page, wrapped_page) && same_output,
      `退出码 ${bare_run.status}`,
    );
    const old_run = run(path.join(OLD.figure, 'gen-layers.mjs'), [bare_path, old_page], OLD_ENV);
    const old_error = `${old_run.stderr}`.split('\n').find((line) => /Error/.test(line))?.trim() || lastLine(old_run);
    if (ok) expectDiff(7, `不套 diagrams 的单图定义：旧脚本退出码 ${old_run.status}（${old_error}），新脚本当作一张图生成`);

    const neither_path = path.join(IN_ROOT, 'layers-neither.json');
    fs.writeFileSync(neither_path, JSON.stringify({ title: '既没有 diagrams 也没有 layers' }));
    const neither_page = path.join(NEW_ROOT, 'neither', 'page.html');
    const neither_run = run(path.join(NEW, 'gen-layers.mjs'), [neither_path, neither_page], NEW_ENV);
    check(
      '顶层既没有 diagrams 也没有 layers 时报一行中文错误、退出码 2、不写文件',
      neither_run.status === 2 && neither_run.stderr.trim().split('\n').length === 1 && neither_run.stderr.includes('顶层要有 diagrams') && !fs.existsSync(neither_page),
      neither_run.stderr.trim(),
    );
  }

  // 改动 8：数字开头的图 id（如 3-7）照常截图
  {
    const definition = JSON.parse(fs.readFileSync(path.join(ASSETS, 'layers-example.json'), 'utf8'));
    definition.diagrams[0].id = '3-7';
    const digit_path = path.join(IN_ROOT, 'layers-digit.json');
    fs.writeFileSync(digit_path, JSON.stringify(definition, null, 2));
    const [dir_old, dir_new] = [path.join(OLD_ROOT, 'digit'), path.join(NEW_ROOT, 'digit')];
    const gen_old = run(path.join(OLD.figure, 'gen-layers.mjs'), [digit_path, path.join(dir_old, 'page.html')], OLD_ENV);
    const gen_new = run(path.join(NEW, 'gen-layers.mjs'), [digit_path, path.join(dir_new, 'page.html'), '--split', path.join(dir_new, 'split')], NEW_ENV);
    const check_old = run(path.join(OLD.figure, 'check-layers.mjs'), [path.join(dir_old, 'page.html'), path.join(dir_old, 'check')], OLD_ENV);
    const check_new = run(path.join(NEW, 'check-layers.mjs'), [path.join(dir_new, 'page.html'), path.join(dir_new, 'check')], NEW_ENV);
    const check_split = run(path.join(NEW, 'check-layers.mjs'), [path.join(dir_new, 'split', '3-7.html'), path.join(dir_new, 'check-split')], NEW_ENV);
    const ok = check(
      '图 id 为 3-7 时，check-layers.mjs 在合并页面和单图页面上都截出 3-7.png、没有问题',
      gen_old.status === 0 && gen_new.status === 0 && check_new.status === 0 && check_split.status === 0
        && fs.existsSync(path.join(dir_new, 'check', '3-7.png')) && fs.existsSync(path.join(dir_new, 'check-split', '3-7.png')),
      `${lastLine(check_new)}；${lastLine(check_split)}`,
    );
    const old_error = check_old.stderr.split('\n').find((line) => /Error/.test(line))?.trim() || lastLine(check_old);
    if (ok) expectDiff(8, `图 id 3-7：旧 check-layers.mjs 退出码 ${check_old.status}（${old_error}），新脚本截出 3-7.png`);
  }

  // 改动 9：合并页面与某张图的单图页面是同一个文件时报错，一个文件也不写
  {
    const clash_dir = path.join(NEW_ROOT, 'clash');
    const clash_run = run(path.join(NEW, 'gen-layers.mjs'), [path.join(FIXTURES, 'layers-multi.json'), path.join(clash_dir, 'tool-a.html'), '--split', clash_dir], NEW_ENV);
    const written = fs.existsSync(clash_dir) ? fs.readdirSync(clash_dir) : [];
    const ok = check(
      '合并页面写成 <--split 目录>/<图 id>.html 时报错、退出码 2、一个文件也不写',
      clash_run.status === 2 && clash_run.stderr.includes('同一个文件') && written.length === 0,
      clash_run.stderr.trim(),
    );
    if (ok) expectDiff(9, '--split 时合并页面与某张图的单图页面同路径：报错、退出码 2，不写任何文件');
  }

  // 改动 17：limits 可以写在单张图里，逐项盖过外层的，只管这一张。tool-a 17 个框、tool-b 19 个框，各 3 层；
  // tool-b 有一个 5 个字的框名“指标库维护”
  {
    const base = JSON.parse(fs.readFileSync(path.join(FIXTURES, 'layers-multi.json'), 'utf8'));
    const variant_list = [
      {
        name: '只在外层写 limits（atoms 18～22）：两张图都照它，17 个框的 tool-a 报',
        patch: (d) => { d.limits = { atoms: [18, 22] }; },
        expect: { 数据整理工具: ['原子框数 17，约定 18～22'], 指标分析工具: ['框名字数不在 6～10 之间：指标库维护'] },
      },
      {
        name: 'tool-a 自己写 atoms 10～17、name_length 5～10：tool-a 不报；tool-b 仍照外层和缺省，字数照报',
        patch: (d) => { d.limits = { atoms: [18, 22] }; d.diagrams[0].limits = { atoms: [10, 17], name_length: [5, 10] }; },
        expect: { 数据整理工具: [], 指标分析工具: ['框名字数不在 6～10 之间：指标库维护'] },
      },
      {
        name: 'tool-b 自己只写 layers 4～4：只这一项盖过，原子框数仍照外层的 18～22（19 个不报），tool-a 照外层报',
        patch: (d) => { d.limits = { atoms: [18, 22] }; d.diagrams[1].limits = { layers: [4, 4] }; },
        expect: { 数据整理工具: ['原子框数 17，约定 18～22'], 指标分析工具: ['层数 3，约定 4～4', '框名字数不在 6～10 之间：指标库维护'] },
      },
    ];
    const plain_page = path.join(NEW_ROOT, 'limits', 'plain.html');
    run(path.join(NEW, 'gen-layers.mjs'), [path.join(FIXTURES, 'layers-multi.json'), plain_page], NEW_ENV);
    variant_list.forEach((item, index) => {
      const definition = JSON.parse(JSON.stringify(base));
      item.patch(definition);
      const file = path.join(IN_ROOT, `layers-limits-${index}.json`);
      fs.writeFileSync(file, JSON.stringify(definition, null, 2));
      const page = path.join(NEW_ROOT, 'limits', `page-${index}.html`);
      const result = run(path.join(NEW, 'gen-layers.mjs'), [file, page], NEW_ENV);
      // 每张图那一行下面紧跟的“需留意”
      const notice = {};
      let current = null;
      for (const line of result.stdout.split('\n')) {
        const head = line.match(/^(\S+)：\d+ 层/);
        if (head) [current, notice[head[1]]] = [head[1], []];
        else if (current && line.startsWith('  需留意：')) notice[current].push(line.replace('  需留意：', ''));
        else current = null;
      }
      check(
        `层次框图的 limits（改动 17）：${item.name}；页面与不写 limits 的相同`,
        result.status === 0 && JSON.stringify(notice) === JSON.stringify(item.expect) && sameFile(page, plain_page),
        JSON.stringify(notice),
      );
    });
    expectDiff(17, 'gen-layers.mjs 的 limits 可以写在单张图里，逐项盖过外层的、只管这一张；旧脚本只认外层的 limits，几张图共用一个范围。limits 只影响自检，页面不变');
  }
}

// ---------- 五、组成图与甘特图：生成（含自检与截图）、压平 ----------

console.log('\n五、组成图与甘特图');
{
  const composition_ref = path.join(BID, 'assets/examples/composition-example.json');
  const composition_asset = path.join(ASSETS, 'composition-example.json');
  check(
    '样例 composition-example.json 只把“密级访问控制”换成“角色访问控制”',
    fs.readFileSync(composition_asset, 'utf8') === fs.readFileSync(composition_ref, 'utf8').replace('"密级访问控制"', '"角色访问控制"'),
  );
  const schedule_ref = path.join(BID, 'assets/examples/schedule-example.json');
  const schedule_asset = path.join(ASSETS, 'schedule-example.json');
  {
    // 改动 12：技能里的样例照真实公历周次排。2026 年 9 月起六个月各有 4、5、4、5、4、4 个星期四，共 26 周
    // 改动 16：样例去掉了出图和投标的进度检查都不读的 end_month 和任务上的 node
    const [asset, ref] = [schedule_asset, schedule_ref].map((file) => JSON.parse(fs.readFileSync(file, 'utf8')));
    const SLOT_KEY_LIST = ['slot', 'start_slot', 'end_slot', 'time_range', 'weeks_per_month', 'total_slots', 'end_month', 'node'];
    const strip = (data) => JSON.stringify(data, (key, value) => (SLOT_KEY_LIST.includes(key) ? undefined : value));
    const unread_list = ['end_month' in asset ? 'end_month' : '', ...asset.phases.flatMap((phase) => phase.tasks).filter((task) => 'node' in task).map((task) => `任务 ${task.wbs} 的 node`)].filter(Boolean);
    check('样例 schedule-example.json 不写两个脚本都不读的字段（end_month、任务上的 node）（改动 16）', !unread_list.length, unread_list.join('、'));
    const week_list = [4, 5, 4, 5, 4, 4];
    const slotWeek = (slot) => {
      let month_index = 0;
      let rest = slot;
      while (rest >= week_list[month_index]) rest -= week_list[month_index++];
      const zero = 8 + month_index;
      return { year: 2026 + Math.floor(zero / 12), month: (zero % 12) + 1, week: rest + 1 };
    };
    const timeRange = (start, end) => {
      const [a, b] = [slotWeek(start), slotWeek(end)];
      if (start === end) return `${a.year} 年 ${a.month} 月第 ${a.week} 周`;
      return `${a.year} 年 ${a.month} 月第 ${a.week} 周—${a.year === b.year ? '' : `${b.year} 年 `}${b.month} 月第 ${b.week} 周`;
    };
    const task_list = asset.phases.flatMap((phase) => phase.tasks);
    const bad_list = [...asset.phases, ...task_list]
      .filter((item) => item.end_slot >= 26 || item.time_range !== timeRange(item.start_slot, item.end_slot))
      .map((item) => item.wbs || item.id);
    for (const node of asset.nodes) {
      const task = task_list.find((item) => item.wbs === node.task_wbs);
      const at = task && slotWeek(node.slot);
      if (!task || node.slot !== task.end_slot || node.month !== `${at.year} 年 ${at.month} 月`) bad_list.push(node.id);
    }
    check(
      '样例 schedule-example.json 照真实公历周次排（改动 12）：不写 weeks_per_month、total_slots，时槽和起止时间按各月 4、5、4、5、4、4 周重排，进度节点在任务末端，别的字段与原样例相同（end_month、任务上的 node 见改动 16）',
      !('weeks_per_month' in asset) && !('total_slots' in asset) && strip(asset) === strip(ref) && bad_list.length === 0,
      bad_list.length ? `对不上：${bad_list.join('、')}` : '',
    );
  }

  // 改动 16：进度节点在菱形旁的标签、图例、说明栏三处统一用 display_id（没写时用 id）；旧脚本前两处用 id（“节点1”）、说明栏用
  // display_id（“节点 1”）。新旧逐字节比的输入去掉 display_id，三处在两个脚本里都是 id，输出照样逐字节相同；写法统一另查
  const schedule_same = path.join(IN_ROOT, 'schedule-no-display-id.json');
  {
    const data = JSON.parse(fs.readFileSync(schedule_ref, 'utf8'));
    for (const node of data.nodes) delete node.display_id;
    fs.writeFileSync(schedule_same, JSON.stringify(data, null, 2));
  }
  const case_list = [
    { key: 'composition', old_script: path.join(OLD.figure, 'gen-composition.mjs'), new_script: path.join(NEW, 'gen-composition.mjs'), input: composition_ref, asset: composition_asset },
    { key: 'gantt', old_script: OLD.gantt, new_script: path.join(NEW, 'gen_gantt.mjs'), input: schedule_same, asset: schedule_asset },
  ];
  for (const item of case_list) {
    const [dir_old, dir_new] = [path.join(OLD_ROOT, item.key), path.join(NEW_ROOT, item.key)];
    const html_name = `${item.key}.html`;
    const gen_old = run(item.old_script, [item.input, path.join(dir_old, html_name), '--png', path.join(dir_old, `${item.key}.png`)], OLD_ENV);
    const gen_new = run(item.new_script, [item.input, path.join(dir_new, html_name), '--png', path.join(dir_new, `${item.key}.png`)], NEW_ENV);
    check(`${item.key} 生成与自检：退出码与输出相同`, sameRun(gen_old, gen_new), lastLine(gen_new));
    check(`${item.key} 自检没有告警`, gen_new.status === 0, `退出码 ${gen_new.status}`);
    check(`${item.key} HTML 逐字节相同`, sameFile(path.join(dir_old, html_name), path.join(dir_new, html_name)));
    comparePng(`${item.key} PNG`, path.join(dir_old, `${item.key}.png`), path.join(dir_new, `${item.key}.png`));
    const [svg_old, svg_new] = [path.join(dir_old, 'svg'), path.join(dir_new, 'svg')];
    const export_old = run(OLD.export, [path.join(dir_old, html_name), svg_old], OLD_ENV);
    const export_new = run(path.join(NEW, 'export-html-to-svg.mjs'), [path.join(dir_new, html_name), svg_new], NEW_ENV);
    check(`${item.key} 压平：退出码与输出相同`, sameRun(export_old, export_new) && export_new.status === 0, lastLine(export_new));
    compareDir(`${item.key} 静态 SVG`, svg_old, svg_new, '.html');
    const asset_run = run(item.new_script, [item.asset, path.join(dir_new, 'asset', html_name)], NEW_ENV);
    check(`${item.key} 用技能里的样例出图，自检没有告警`, asset_run.status === 0 && fs.existsSync(path.join(dir_new, 'asset', `${item.key}.png`)), lastLine(asset_run));
  }

  // 改动 16：原样例写了 display_id（“节点 1”）和不同的 id（“节点1”）。新脚本三处都写 display_id；旧脚本菱形旁的标签、图例写 id
  {
    const ref_data = JSON.parse(fs.readFileSync(schedule_ref, 'utf8'));
    const [display_list, id_list] = [ref_data.nodes.map((node) => node.display_id), ref_data.nodes.map((node) => node.id)];
    const [html_old, html_new] = [[OLD.gantt, OLD_ROOT, OLD_ENV], [path.join(NEW, 'gen_gantt.mjs'), NEW_ROOT, NEW_ENV]].map(([script, root, env]) => {
      const file = path.join(root, 'gantt-label', 'gantt.html');
      run(script, [schedule_ref, file, '--no-png'], env);
      return fs.existsSync(file) ? fs.readFileSync(file, 'utf8') : '';
    });
    // 三处：菱形旁的标签“节点 1(10月)”、图例“（节点 1～节点 3）”、说明栏“节点 1（2026 年 10 月）：”
    const places = (html, name_list) => ({
      pill: name_list.every((name) => html.includes(`>${name}(`)),
      legend: html.includes(`（${name_list[0]}～${name_list.at(-1)}）`),
      panel: name_list.every((name) => html.includes(`>${name}（`)),
    });
    const [new_display, new_id, old_display, old_id] = [places(html_new, display_list), places(html_new, id_list), places(html_old, display_list), places(html_old, id_list)];
    const ok = check(
      '甘特图的进度节点三处写法统一（改动 16）：菱形旁的标签、图例、说明栏都写 display_id，不再写 id',
      Object.values(new_display).every(Boolean) && !Object.values(new_id).some(Boolean),
      `新：display_id ${JSON.stringify(new_display)}，id ${JSON.stringify(new_id)}`,
    );
    if (ok && old_id.pill && old_id.legend && old_display.panel) {
      expectDiff(16, `甘特图的进度节点在菱形旁的标签、图例、说明栏三处统一用 display_id（没写时用 id），旧脚本前两处用 id（“${id_list[0]}”）、说明栏用 display_id（“${display_list[0]}”）；样例去掉两个脚本都不读的 end_month 和任务上的 node。新旧逐字节比的输入去掉了 display_id，输出照样相同`);
    }
  }

  // 改动 12：每月几周。两个字段都不写时按真实公历周次算（2026 年 53 周、2027 年 52 周）；写了 month_weeks、weeks_per_month 照写的；
  // total_slots 与真实周次对不上时报错、不出图
  const week_dir = path.join(NEW_ROOT, 'gantt-weeks');
  fs.mkdirSync(week_dir, { recursive: true });
  const base = JSON.parse(fs.readFileSync(schedule_asset, 'utf8'));
  const week_case_list = [
    { name: '样例原样（2026 年 9 月起六个月）', patch: {}, status: 0, slots: 26, text: ['2026 年（共 18 周）', '>2027 年<'] },
    { name: '2026 年全年', patch: { start_month: '2026-01', total_months: 12 }, status: 0, slots: 53, text: ['2026 年实施周期（按真实公历划分，全年 53 周）'] },
    { name: '2027 年全年', patch: { start_month: '2027-01', total_months: 12 }, status: 0, slots: 52, text: ['2027 年实施周期（按真实公历划分，全年 52 周）'] },
    { name: '写了 month_weeks', patch: { month_weeks: [5, 5, 5, 5, 5, 5] }, status: 0, slots: 30, text: ['2026 年（每月 5 周）'] },
    { name: '写了 weeks_per_month', patch: { weeks_per_month: 5 }, status: 0, slots: 30, text: ['2026 年（每月 5 周）'] },
    { name: 'total_slots 与真实周次对不上', patch: { total_slots: 24 }, status: 1, error: 'total_slots(24) 与按真实公历周次算出的周数(26，各月 4、5、4、5、4、4 周) 不一致' },
  ];
  week_case_list.forEach((item, index) => {
    const data_file = path.join(week_dir, `weeks-${index}.json`);
    const html_file = path.join(week_dir, `weeks-${index}.html`);
    fs.writeFileSync(data_file, JSON.stringify({ ...base, ...item.patch }, null, 2));
    const result = run(path.join(NEW, 'gen_gantt.mjs'), [data_file, html_file, '--no-png'], NEW_ENV);
    let ok = result.status === item.status;
    if (item.error) {
      ok = ok && result.stderr.includes(item.error) && !fs.existsSync(html_file);
    } else {
      const html = fs.existsSync(html_file) ? fs.readFileSync(html_file, 'utf8') : '';
      ok = ok && result.stdout.includes(` / ${item.slots} 时槽 / `) && item.text.every((text) => html.includes(text));
    }
    check(`甘特图每月几周（改动 12）：${item.name}${item.error ? '，报错、不出图' : `，${item.slots} 个时槽`}`, ok, lastLine(result));
  });
  expectDiff(12, '甘特图的进度数据两个字段都不写时按真实公历周次画（旧脚本每月 4 周），表头写“共 N 周”或“按真实公历划分，全年 N 周”；技能里的样例改成真实周次');

  // 改动 18：甘特图脚本不查图里的文字。以新旧逐字节比的那份数据为底，四样写法各改进一份：新脚本照样出图，图里有这几个字
  // （底稿的图里没有）；旧脚本报“禁词拦截”、不写 HTML。--allow-milestones 去掉了，新脚本按未知选项处理，旧脚本认它
  {
    const dir_in = path.join(IN_ROOT, 'gantt-words');
    const [dir_old, dir_new] = [path.join(OLD_ROOT, 'gantt-words'), path.join(NEW_ROOT, 'gantt-words')];
    for (const dir of [dir_in, dir_old, dir_new]) fs.mkdirSync(dir, { recursive: true });
    const base = JSON.parse(fs.readFileSync(schedule_same, 'utf8'));
    const base_file = path.join(NEW_ROOT, 'gantt', 'gantt.html');
    const base_html = fs.existsSync(base_file) ? fs.readFileSync(base_file, 'utf8') : '';
    const word_case_list = [
      { word: '里程碑', where: 'node_label（进度节点的称呼）', edit: (data) => { data.node_label = '里程碑'; } },
      { word: 'M1', where: 'display_id（进度节点的名称）', edit: (data) => { data.nodes[0].display_id = 'M1'; } },
      { word: '旬', where: '任务名', edit: (data) => { data.phases[0].tasks[0].name = '9 月上旬启动调研与接口边界确认'; } },
      { word: '春节', where: '节点要求', edit: (data) => { data.nodes[1].title = '春节前完成功能开发与联调'; } },
    ];
    const writeCase = (name, edit_list) => {
      const data = JSON.parse(JSON.stringify(base));
      for (const edit of edit_list) edit(data);
      const file = path.join(dir_in, `${name}.json`);
      fs.writeFileSync(file, JSON.stringify(data, null, 2));
      return file;
    };
    const old_note_list = [];
    word_case_list.forEach((item, index) => {
      const file = writeCase(`word-${index}`, [item.edit]);
      const [html_old, html_new] = [path.join(dir_old, `word-${index}.html`), path.join(dir_new, `word-${index}.html`)];
      const gen_new = run(path.join(NEW, 'gen_gantt.mjs'), [file, html_new, '--no-png'], NEW_ENV);
      const html = fs.existsSync(html_new) ? fs.readFileSync(html_new, 'utf8') : '';
      check(
        `甘特图不查用词（改动 18）：${item.where}写“${item.word}”，照样出图，图里有这几个字`,
        gen_new.status === 0 && Boolean(base_html) && !base_html.includes(item.word) && html.includes(item.word),
        lastLine(gen_new),
      );
      const gen_old = run(OLD.gantt, [file, html_old, '--no-png'], OLD_ENV);
      if (gen_old.status !== 1 || !gen_old.stderr.includes('禁词拦截') || fs.existsSync(html_old)) old_note_list.push(`${item.word}：退出码 ${gen_old.status}，${lastLine(gen_old)}`);
    });
    // 四样写在一份数据里，连同截图走一遍
    const all_file = writeCase('word-all', word_case_list.map((item) => item.edit));
    const all_html = path.join(dir_new, 'word-all.html');
    const all_run = run(path.join(NEW, 'gen_gantt.mjs'), [all_file, all_html], NEW_ENV);
    const all_text = fs.existsSync(all_html) ? fs.readFileSync(all_html, 'utf8') : '';
    check(
      '甘特图不查用词（改动 18）：四样写在一份数据里，出 HTML 和 PNG，自检没有告警',
      all_run.status === 0 && fs.existsSync(path.join(dir_new, 'word-all.png')) && word_case_list.every((item) => all_text.includes(item.word)),
      lastLine(all_run),
    );
    // --allow-milestones：新脚本按未知选项处理；旧脚本认它，放行“里程碑”
    const flag_file = path.join(dir_in, 'word-0.json');
    const [flag_old, flag_new] = [path.join(dir_old, 'flag.html'), path.join(dir_new, 'flag.html')];
    const new_flag = run(path.join(NEW, 'gen_gantt.mjs'), [flag_file, flag_new, '--no-png', '--allow-milestones'], NEW_ENV);
    check(
      '甘特图带 --allow-milestones（改动 18）：按未知选项处理，退出码 2，打印用法，不写文件',
      new_flag.status === 2 && new_flag.stderr.includes('未知选项：--allow-milestones') && new_flag.stderr.includes('用法：') && !fs.existsSync(flag_new),
      `退出码 ${new_flag.status}；${lastLine(new_flag)}`,
    );
    const old_flag = run(OLD.gantt, [flag_file, flag_old, '--no-png', '--allow-milestones'], OLD_ENV);
    if (old_flag.status !== 0 || !fs.existsSync(flag_old)) old_note_list.push(`带 --allow-milestones：退出码 ${old_flag.status}，${lastLine(old_flag)}`);
    const old_ok = check('旧脚本：四样各报“禁词拦截”、不写 HTML；带 --allow-milestones 时放行“里程碑”', !old_note_list.length, old_note_list.join('；'));
    if (old_ok) {
      expectDiff(18, '甘特图脚本不查图里的文字：数据里写了“里程碑”“M1”“旬”“春节”照样出图；旧脚本出现“旬”“春节”报“禁词拦截”、不写 HTML，没加 --allow-milestones 时“里程碑”和 M1～M9 也报。--allow-milestones 去掉了：新脚本按未知选项处理，退出码 2、打印用法、不写文件；旧脚本认它，放行“里程碑”');
    }
  }
}

// ---------- 六、截图标注 ----------

console.log('\n六、截图标注');
{
  const page = path.join(ASSETS, 'shot-example.html');
  const driver = path.join(FIXTURES, 'shot-driver.mjs');
  const [png_old, png_new] = [path.join(OLD_ROOT, 'shot', 'shot.png'), path.join(NEW_ROOT, 'shot', 'shot.png')];
  // 改动 10：旧脚本的 annotate 不等标注画稳，由驱动补上两帧等待（--settle）；新脚本照使用者的写法跑，不加
  const shot_old = run(driver, [OLD.shot, page, png_old, '--settle'], OLD_ENV);
  const shot_new = run(driver, [path.join(NEW, 'shot.mjs'), page, png_new], NEW_ENV);
  check('shot.mjs 新旧都截得出', shot_old.status === 0 && shot_new.status === 0, `${lastLine(shot_old)}；${lastLine(shot_new)}`);
  if (comparePng('shot.mjs 标注截图（旧脚本由驱动补等两帧）', png_old, png_new)) {
    expectDiff(10, 'shot.mjs 的 annotate 等两帧、标注画稳才返回；旧脚本不等，偶尔截到没画稳的一帧（红框圆角几个像素的抗锯齿不同）。对照时驱动给旧脚本补上同样的等待，新旧逐字节相同');
  }
  // 标注真的画上了：同一块区域不标注时截一张，标注截图里有标注红、与它不同，不标注的没有
  const png_plain = path.join(NEW_ROOT, 'shot', 'plain.png');
  const shot_plain = run(driver, [path.join(NEW, 'shot.mjs'), page, png_plain, '--plain'], NEW_ENV);
  const [red_new, red_plain] = [redPixelCount(png_new), redPixelCount(png_plain)];
  check(
    'shot.mjs 标注截图里有标注：红色像素多于 0，与不标注的截图不同；不标注的截图没有红色像素',
    shot_plain.status === 0 && red_new > 0 && red_plain === 0 && !sameFile(png_new, png_plain),
    `红色像素：标注的 ${red_new}，不标注的 ${red_plain}`,
  );
  const example_png = path.join(NEW_ROOT, 'shot', 'example.png');
  const example_run = run(path.join(ASSETS, 'shot-example.mjs'), [example_png], NEW_ENV);
  check('样例 shot-example.mjs 跑得通', example_run.status === 0 && fs.existsSync(example_png), lastLine(example_run));
  comparePng('样例截图与对照截图相同', example_png, png_new);

  // 改动 13：贴着视口边的框，框越出视口的边收回来，标签挪回视口里。上面的样例截图新旧逐字节相同，说明本来在视口里的都不动
  const edge_driver = path.join(FIXTURES, 'shot-edge-driver.mjs');
  const edge_png = path.join(NEW_ROOT, 'shot', 'edge.png');
  const edgeOf = (result) => {
    try {
      return JSON.parse(result.stdout.trim().split('\n').at(-1));
    } catch {
      return null;
    }
  };
  const edge_new_run = run(edge_driver, [path.join(NEW, 'shot.mjs'), edge_png], NEW_ENV);
  const edge_old_run = run(edge_driver, [OLD.shot], OLD_ENV);
  const [edge_new, edge_old] = [edgeOf(edge_new_run), edgeOf(edge_old_run)];
  const edge_note = edge_new && edge_old ? `新的 ${edge_new.frame_list.length} 个框、${edge_new.label_list.length} 个标签，旧的 ${edge_old.frame_list.length} 个框、${edge_old.label_list.length} 个标签` : `${lastLine(edge_new_run)}；${lastLine(edge_old_run)}`;
  if (check('贴边的框：新旧脚本都标得出、量得出框和标签', Boolean(edge_new && edge_old), edge_note)) {
    const { width, height } = edge_new;
    const near = (a, b) => Math.abs(a - b) < 0.5;
    const frameOf = (data, label) => data.frame_list.find((item) => item.label === label);
    const labelOf = (data, text) => data.label_list.find((item) => item.text === text);
    // 框：框线宽 2、一半在 rect 外面，rect 的四条边离视口的边至少 1 像素，框线才整条看得见
    const bad_frame_list = edge_new.frame_list.filter((item) => item.x < 0.5 || item.y < 0.5 || item.right > width - 0.5 || item.bottom > height - 0.5);
    check(
      `贴边的框：${edge_new.frame_list.length} 个框的框线都整条在视口 ${width}×${height} 里`,
      edge_new.frame_list.length === 8 && !bad_frame_list.length,
      bad_frame_list.map((item) => `${item.label}（${item.x}～${item.right}，${item.y}～${item.bottom}）`).join('、') || '都在',
    );
    // 越出视口的那一条边收回来（左上收到 1，右下收到视口宽高减 1），别的边照旧：目标加 4 像素的留白
    const frame_expect_list = [
      ['菜单区', '贴左边：左边收到 1，另三条边照旧', { x: 1, y: 296, right: 184, bottom: 424 }],
      ['右侧', '贴右边：右边收到视口宽减 1，另三条边照旧', { x: 1336, y: 296, right: width - 1, bottom: 334 }],
      ['底边', '贴下边：下边收到视口高减 1，另三条边照旧', { x: 596, y: 856, right: 804, bottom: height - 1 }],
      ['顶边', '贴上边：上边收到 1，另三条边照旧', { x: 896, y: 1, right: 1004, bottom: 14 }],
      ['中间', '不贴边：四条边照旧', { x: 596, y: 396, right: 704, bottom: 434 }],
    ];
    for (const [label, what, want] of frame_expect_list) {
      const item = frameOf(edge_new, label);
      const ok = Boolean(item) && Object.entries(want).every(([key, value]) => near(item[key], value));
      check(`贴边的框：${what}`, ok, item ? `框 ${item.x}～${item.right}，${item.y}～${item.bottom}` : '没有这个框');
    }
    // 标签：照收回来的框放，越出视口的再挪回来
    const outside_list = edge_new.label_list.filter((item) => item.x < -0.5 || item.right > width + 0.5 || item.bottom > height + 0.5 || item.attr_y < 14);
    check(
      `贴边的框：${edge_new.label_list.length} 个标签都在视口 ${width}×${height} 里（越出顶边的照放在上方的标签，基线不高于 14）`,
      edge_new.label_list.length === 8 && !outside_list.length,
      outside_list.map((item) => `${item.text}（${item.side}）`).join('、') || '都在',
    );
    const expect_list = [
      ['菜单区', '贴左边、标签在下方：与收回来的框左边对齐，竖直不动', (item) => near(item.x, 1) && item.attr_y === 440],
      ['左上', '贴左边、标签在上方：与收回来的框左边对齐，竖直不动', (item) => near(item.x, 1) && item.attr_y === 490],
      ['左侧', '贴左边、标签在左侧：挪到左边 0', (item) => near(item.x, 0) && item.attr_y === 620],
      ['右侧', '贴右边、标签在右侧：挪到右边', (item) => near(item.right, width) && item.attr_y === 320],
      ['右上方的长标签', '贴右边、标签在上方、比框宽：挪到右边', (item) => near(item.right, width) && item.attr_y === 390],
      ['底边', '贴下边、标签在下方：往上挪到底边', (item) => near(item.bottom, height) && item.attr_x === 596],
      ['顶边', '贴上边、标签在左侧：基线挪到 14', (item) => item.attr_y === 14 && item.attr_x === 890],
      ['中间', '不贴边：位置照旧（框左边、框上方 6 像素）', (item) => item.attr_x === 596 && item.attr_y === 390],
    ];
    for (const [text, what, ok] of expect_list) {
      const item = labelOf(edge_new, text);
      check(`贴边的框：${what}`, Boolean(item) && ok(item), item ? `外框 ${item.x}～${item.right}，${item.y}～${item.bottom}；基线 ${item.attr_y}` : '没有这个标签');
    }
    // 同一组框交给旧脚本：框和标签都越出视口，说明这组框能把问题查出来
    const [old_frame, old_menu, old_bottom] = [frameOf(edge_old, '菜单区'), labelOf(edge_old, '菜单区'), labelOf(edge_old, '底边')];
    check('贴边的框：旧脚本的框和标签越出视口（菜单区的框和标签越出左边，底边的标签越出底边）',
      Boolean(old_frame && old_menu && old_bottom) && old_frame.x < 0 && old_menu.x < -0.5 && old_bottom.bottom > height + 0.5,
      old_frame && old_menu && old_bottom ? `菜单区框左边 ${old_frame.x}、标签左边 ${old_menu.x}，底边标签下沿 ${old_bottom.bottom}` : '没有量到');
    check('贴边的框：截得出整个视口', fs.existsSync(edge_png) && pngSize(edge_png).join('×') === `${width * 2}×${height * 2}`, fs.existsSync(edge_png) ? pngSize(edge_png).join('×') : '没有截图');
    expectDiff(13, 'shot.mjs 的框和标签都限在视口以内：框越出视口的那一条边收回来，框线整条看得见；标签照收回来的框放，左右越出的横着挪，越出顶边的基线挪到 14（与放在上方的标签相同），越出底边的往上挪。旧脚本只让放在上方的标签不越出顶边。现有样例的框和标签都在视口里，截图逐字节不变');
  }

  // 改动 15：label_side 'inside' 把标签放进框内，不写 label_corner 时在左上角。顶栏、左侧导航、工作区首尾相接、占满视口，padding 0；
  // 上面的样例截图、贴边的框照旧（新旧逐字节相同、位置是定下的数），说明别的放法不动
  const inside_png = path.join(NEW_ROOT, 'shot', 'inside.png');
  const inside_run = run(path.join(FIXTURES, 'shot-inside-driver.mjs'), [path.join(NEW, 'shot.mjs'), inside_png], NEW_ENV);
  const inside = edgeOf(inside_run);
  const inside_ok = check('框内的标签：标得出、量得出三个框和三个标签', Boolean(inside) && inside.frame_list.length === 3 && inside.label_list.length === 3, inside ? `${inside.frame_list.length} 个框、${inside.label_list.length} 个标签` : lastLine(inside_run));
  if (inside_ok) {
    // 框线宽 2、一半在 rect 里面：标签的外框在框线以内（离 rect 至少 1 像素），x 离框的左边 6，基线离框的上边 18
    const bad_list = inside.label_list.filter((label, index) => {
      const frame = inside.frame_list[index];
      return !(label.x >= frame.x + 1 && label.right <= frame.right - 1 && label.y >= frame.y + 1 && label.bottom <= frame.bottom - 1
        && Math.abs(label.attr_x - (frame.x + 6)) < 0.5 && Math.abs(label.attr_y - (frame.y + 18)) < 0.5);
    });
    check(
      '框内的标签：每个标签都在自己的框线以内，左边离框 6 像素、基线离框的上边 18 像素，不压到相邻的区域',
      !bad_list.length,
      bad_list.map((label) => `${label.text}（${label.x}～${label.right}，${label.y}～${label.bottom}）`).join('、') || inside.label_list.map((label) => `${label.text} ${label.attr_x},${label.attr_y}`).join('；'),
    );
    check('框内的标签：截得出整个视口', fs.existsSync(inside_png) && pngSize(inside_png).join('×') === `${inside.width * 2}×${inside.height * 2}`, fs.existsSync(inside_png) ? pngSize(inside_png).join('×') : '没有截图');
  }

  // 改动 15 续：label_corner 选框内的哪个角。四块互不相接的区域各写一个角，第五块不写（与左上角相同）；
  // 靠左的 x 离框的左边 6、text-anchor 是 start，靠右的 x 离框的右边 6、text-anchor 是 end；
  // 靠上的基线离框的上边 18，靠下的基线离框的下边 8。写错的角报错
  const corner_png = path.join(NEW_ROOT, 'shot', 'inside-corners.png');
  const corner_run = run(path.join(FIXTURES, 'shot-inside-driver.mjs'), [path.join(NEW, 'shot.mjs'), corner_png, '--corners'], NEW_ENV);
  const corner = edgeOf(corner_run);
  const corner_ok = check('框内标签的四个角：标得出、量得出五个框和五个标签', Boolean(corner) && corner.frame_list.length === 5 && corner.label_list.length === 5, corner ? `${corner.frame_list.length} 个框、${corner.label_list.length} 个标签` : lastLine(corner_run));
  if (corner_ok) {
    const near = (a, b) => Math.abs(a - b) < 0.5;
    const place_list = corner.label_list.map((label, index) => {
      const frame = corner.frame_list[index];
      const [vertical, horizontal] = (label.corner || 'top-left').split('-');
      const inside_frame = label.x >= frame.x + 1 && label.right <= frame.right - 1 && label.y >= frame.y + 1 && label.bottom <= frame.bottom - 1;
      const across = horizontal === 'right' ? label.anchor === 'end' && near(label.attr_x, frame.right - 6) : label.anchor === 'start' && near(label.attr_x, frame.x + 6);
      const down = vertical === 'bottom' ? near(label.attr_y, frame.bottom - 8) : near(label.attr_y, frame.y + 18);
      return { label, ok: inside_frame && across && down };
    });
    const bad_list = place_list.filter(({ ok }) => !ok).map(({ label }) => `${label.text}（${label.corner || '不写'}：${label.anchor} ${label.attr_x},${label.attr_y}，外框 ${label.x}～${label.right}，${label.y}～${label.bottom}）`);
    check('框内标签的四个角：左上、右上、左下、右下各在自己的角上，都在框线以内；不写 label_corner 的与左上角相同', !bad_list.length, bad_list.join('、') || '都对');
    check(
      '框内标签的四个角：写错的 label_corner 报错，写明能取的四个值',
      typeof corner.bad_corner === 'string' && corner.bad_corner.includes('label_corner 只能是 top-left、top-right、bottom-left、bottom-right'),
      String(corner.bad_corner),
    );
    if (bad_list.length === 0) {
      expectDiff(15, 'shot.mjs 的 annotate 多一种标签放法 label_side \'inside\'：标签放在框内的一个角，由 label_corner 选（top-left 缺省、top-right、bottom-left、bottom-right），区域互相贴着、贴着视口的边时用；旧脚本没有这一种（当作放在上方）。别的放法不变，现有样例的截图逐字节相同');
    }
  }
}

// ---------- 七、改动 1：浏览器的查找 ----------

console.log('\n七、改动 1：浏览器的查找');
if (fs.existsSync('/tmp/figure-playwright') && !DEFAULT_PW_LIST[0].startsWith('/tmp/')) {
  console.log('        跳过：/tmp/figure-playwright 存在，造不出找不到的情形');
} else {
  const empty_tmp = path.join(WORK, 'empty-tmp');
  const lost_dir = path.join(WORK, 'lost');
  fs.mkdirSync(empty_tmp, { recursive: true });
  // 系统临时目录换成空目录，只留旧的环境变量：新脚本应当找不到，报错里只提 FIGURE_PLAYWRIGHT_DIR
  const LOST_ENV = { ...BASE_ENV, TMPDIR: empty_tmp, LAYER_PLAYWRIGHT_DIR: pw_dir, SHOT_PLAYWRIGHT_DIR: pw_dir };
  const FOUND_ENV = { ...BASE_ENV, TMPDIR: empty_tmp, FIGURE_PLAYWRIGHT_DIR: pw_dir, ...(channel ? { FIGURE_BROWSER_CHANNEL: channel } : {}) };
  const layer_page = path.join(NEW_ROOT, 'layers-asset', 'page.html');
  const case_list = [
    { name: 'render-figures.mjs', script: path.join(NEW, 'render-figures.mjs'), args: [path.join(NEW_ROOT, 'uml-bid')] },
    { name: 'check-layers.mjs', script: path.join(NEW, 'check-layers.mjs'), args: [layer_page, path.join(lost_dir, 'check')] },
    { name: 'gen-composition.mjs', script: path.join(NEW, 'gen-composition.mjs'), args: [path.join(ASSETS, 'composition-example.json'), path.join(lost_dir, 'c.html')] },
    { name: 'gen_gantt.mjs', script: path.join(NEW, 'gen_gantt.mjs'), args: [path.join(ASSETS, 'schedule-example.json'), path.join(lost_dir, 'g.html')] },
    { name: 'export-html-to-svg.mjs', script: path.join(NEW, 'export-html-to-svg.mjs'), args: [layer_page, path.join(lost_dir, 'svg')] },
    { name: 'shot.mjs', script: path.join(FIXTURES, 'shot-driver.mjs'), args: [path.join(NEW, 'shot.mjs'), path.join(ASSETS, 'shot-example.html'), path.join(lost_dir, 'shot.png')] },
  ];
  for (const item of case_list) {
    const lost = run(item.script, item.args, LOST_ENV);
    const text = lost.stdout + lost.stderr;
    check(
      `${item.name}：只设旧变量时找不到，报错只提 FIGURE_PLAYWRIGHT_DIR 并给出安装命令`,
      lost.status !== 0 && text.includes('FIGURE_PLAYWRIGHT_DIR') && text.includes('npm install playwright-core') && !/LAYER_|SHOT_/.test(text),
      `退出码 ${lost.status}`,
    );
  }
  for (const item of case_list.filter(({ name }) => ['check-layers.mjs', 'shot.mjs'].includes(name))) {
    const args = item.args.map((arg) => arg.replace(lost_dir, path.join(lost_dir, 'found')));
    const found = run(item.script, args, FOUND_ENV);
    check(`${item.name}：设了 FIGURE_PLAYWRIGHT_DIR 就找得到`, found.status === 0, lastLine(found));
  }
  if (pw_is_default) check('新脚本没设任何环境变量也找得到（第一至六节都这样跑）', true);
  expectDiff(1, 'check-layers.mjs 找不到 Playwright 时退出码由 1（未捕获的异常）改为 2，报错改为统一的说明；LAYER_*、SHOT_* 不再起作用');

  // 设了 FIGURE_PLAYWRIGHT_DIR 却指错时，不退回系统临时目录去找。系统临时目录换成一个装着 figure-playwright 的目录，
  // 先确认不设变量时找得到它，再把变量指向一个空目录，应当找不到
  const fake_tmp = path.join(WORK, 'fake-tmp');
  const bogus_dir = path.join(WORK, 'bogus-playwright');
  fs.mkdirSync(fake_tmp, { recursive: true });
  fs.mkdirSync(bogus_dir, { recursive: true });
  fs.symlinkSync(path.resolve(pw_dir), path.join(fake_tmp, 'figure-playwright'), 'dir');
  const channel_env = channel ? { FIGURE_BROWSER_CHANNEL: channel } : {};
  const check_layers = path.join(NEW, 'check-layers.mjs');
  const unset_run = run(check_layers, [layer_page, path.join(lost_dir, 'tmp-unset')], { ...BASE_ENV, TMPDIR: fake_tmp, ...channel_env });
  const wrong_run = run(check_layers, [layer_page, path.join(lost_dir, 'tmp-wrong')], { ...BASE_ENV, TMPDIR: fake_tmp, FIGURE_PLAYWRIGHT_DIR: bogus_dir, ...channel_env });
  const wrong_text = wrong_run.stdout + wrong_run.stderr;
  check('没设 FIGURE_PLAYWRIGHT_DIR 时找得到系统临时目录下的 figure-playwright', unset_run.status === 0, lastLine(unset_run));
  const ok = check(
    'FIGURE_PLAYWRIGHT_DIR 指向没装的目录时不找系统临时目录：报错、退出码 2，说明设了变量就不找',
    wrong_run.status === 2 && wrong_text.includes(bogus_dir) && wrong_text.includes('设了 FIGURE_PLAYWRIGHT_DIR 时不找系统临时目录'),
    `退出码 ${wrong_run.status}`,
  );
  if (ok) expectDiff(1, 'FIGURE_PLAYWRIGHT_DIR 设了却指错时报错，不退回系统临时目录去找（与旧的 gen-composition.mjs、gen_gantt.mjs 一样）');
}

// ---------- 八、技能目录里的文字 ----------

console.log('\n八、技能目录里的文字');
{
  const text_list = walk(SKILL)
    .filter((file) => /\.(md|mjs|json|html)$/.test(file))
    .map((file) => ({ file: path.relative(REPO, file), text: fs.readFileSync(file, 'utf8') }));
  const hitsOf = (pattern, filter = () => true) => text_list.filter(({ file, text }) => filter(file) && pattern.test(text)).map(({ file }) => file);
  const docOnly = (file) => file.endsWith('SKILL.md') || file.includes('/references/');
  let hit_list = hitsOf(/工作台/);
  check('没有“工作台”', !hit_list.length, hit_list.join('、'));
  hit_list = hitsOf(/(LAYER|SHOT)_(PLAYWRIGHT|BROWSER)/);
  check('没有旧的环境变量 LAYER_PLAYWRIGHT_DIR、LAYER_BROWSER_CHANNEL、SHOT_PLAYWRIGHT_DIR、SHOT_BROWSER_CHANNEL', !hit_list.length, hit_list.join('、'));
  hit_list = hitsOf(/subsystem-design|bid-technical-proposal|user-manual\/|software-project-docs/);
  check('没有旧技能名和旧路径', !hit_list.length, hit_list.join('、'));
  // 压平脚本把层次框图的导出模式记作 'layer-diagram'，这是模式名，只打印在控制台
  const layer_name_list = text_list.flatMap(({ file, text }) => (text.match(/[^\n]*layer-diagram[^\n]*/g) || []).filter((line) => !/'layer-diagram'/.test(line)).map(() => file));
  check('“layer-diagram”只作压平脚本里的模式名', !layer_name_list.length, layer_name_list.join('、'));
  hit_list = hitsOf(/mermaid/i, docOnly);
  check('SKILL.md 与 references 里没有 Mermaid', !hit_list.length, hit_list.join('、'));
  hit_list = hitsOf(/(^|[^a-z])ref\//, docOnly);
  check('SKILL.md 与 references 里没有 ref/', !hit_list.length, hit_list.join('、'));
  expectDiff(6, '脚本的文件头、注释与报错里的路径、技能名改成 doc-figures 里的位置（不影响输出）');
}

// ---------- 九、规定文件里的定义例子 ----------

console.log('\n九、规定文件里的定义例子');
{
  const doc_dir = path.join(IN_ROOT, 'doc-examples');
  const uml_dir = path.join(doc_dir, 'uml');
  fs.mkdirSync(uml_dir, { recursive: true });
  const composition_list = [];
  for (const file of walk(path.join(SKILL, 'references')).filter((name) => name.endsWith('.md'))) {
    const block_list = [...fs.readFileSync(file, 'utf8').matchAll(/```json\n([\s\S]*?)\n```/g)].map((match) => match[1]);
    block_list.forEach((block, index) => {
      const name = `${path.basename(file, '.md')}-${index + 1}.json`;
      let definition;
      try {
        definition = JSON.parse(block);
      } catch (error) {
        check(`${path.relative(SKILL, file)} 第 ${index + 1} 段 JSON 能解析`, false, error.message);
        return;
      }
      if (definition.type) fs.writeFileSync(path.join(uml_dir, name), block);
      else if (definition.root) composition_list.push({ name, block });
    });
  }
  const out_dir = path.join(NEW_ROOT, 'doc-examples');
  const gen = run(path.join(NEW, 'gen-figure.mjs'), [uml_dir, out_dir], NEW_ENV);
  check('UML 定义例子都能生成', gen.status === 0, `${fs.readdirSync(uml_dir).length} 个，${lastLine(gen)}`);
  const render = run(path.join(NEW, 'render-figures.mjs'), [out_dir], NEW_ENV);
  check('UML 定义例子自检没有问题', render.status === 0, lastLine(render));
  for (const { name, block } of composition_list) {
    const json_path = path.join(doc_dir, name);
    fs.writeFileSync(json_path, block);
    const composition_run = run(path.join(NEW, 'gen-composition.mjs'), [json_path, path.join(out_dir, name.replace(/\.json$/, '.html'))], NEW_ENV);
    check(`组成图定义例子 ${name} 能生成、自检没有告警`, composition_run.status === 0, lastLine(composition_run));
  }
}

// ---------- 十、用例图与部署图：没有旧脚本可对照，查固定的结果 ----------

console.log('\n十、用例图与部署图');
const COUNTER = path.join(FIXTURES, 'counterexamples');
{
  // 两份重现旧样例的定义与技能里的两个样例：生成的尺寸，压平后各种图元的个数（人形是头部椭圆加三条折线）
  const figure_list = [
    { name: 'usecase-old-sample', file: path.join(FIXTURES, 'usecase-old-sample.json'), size: '871×966', count: { ellipse: 13, rect: 1, rect_dashed: 0, polyline: 25, polyline_dashed: 4, cylinder: 0, text: 18 } },
    { name: 'usecase-form-version', file: path.join(ASSETS, 'usecase-form-version.json'), size: '715×670', count: { ellipse: 11, rect: 1, rect_dashed: 0, polyline: 22, polyline_dashed: 2, cylinder: 0, text: 14 } },
    { name: 'deployment-old-sample', file: path.join(FIXTURES, 'deployment-old-sample.json'), size: '602×704', count: { ellipse: 0, rect: 13, rect_dashed: 0, polyline: 9, polyline_dashed: 1, cylinder: 2, text: 21 } },
    { name: 'deployment-form-version', file: path.join(ASSETS, 'deployment-form-version.json'), size: '675×372', count: { ellipse: 0, rect: 9, rect_dashed: 1, polyline: 4, polyline_dashed: 2, cylinder: 1, text: 14 } },
  ];
  // 审计报告里改对以后该画出来的反例，及另加的几张：参与者在用例正上方、参与者之间的泛化、圆柱带说明
  const drawn_list = ['u-fan-4', 'd-receiver', 'd-through-5', 'u-top-auto', 'u-actor-gen', 'd-full'];
  const in_dir = path.join(IN_ROOT, 'new-kinds');
  const [out_dir, svg_dir] = [path.join(NEW_ROOT, 'new-kinds'), path.join(NEW_ROOT, 'new-kinds-svg')];
  fs.mkdirSync(in_dir, { recursive: true });
  for (const item of figure_list) fs.copyFileSync(item.file, path.join(in_dir, `${item.name}.json`));
  for (const name of drawn_list) fs.copyFileSync(path.join(COUNTER, `${name}.json`), path.join(in_dir, `${name}.json`));
  const definition_map = new Map(fs.readdirSync(in_dir).map((file) => [file.replace(/\.json$/, ''), JSON.parse(fs.readFileSync(path.join(in_dir, file), 'utf8'))]));
  const gen = run(path.join(NEW, 'gen-figure.mjs'), [in_dir, out_dir], NEW_ENV);
  // 旧部署图的设备名里有 Linux、x86_64，连线上有 DDS，照规定用 --allow 追加
  const render = run(path.join(NEW, 'render-figures.mjs'), [out_dir, '--allow', 'Linux,x86_64,DDS'], NEW_ENV);
  const flat = run(path.join(NEW, 'export-html-to-svg.mjs'), [out_dir, svg_dir], NEW_ENV);
  const total = definition_map.size;
  check(`${total} 张图都生成了，没有“需留意”`, gen.status === 0 && !gen.stdout.includes('需留意'), lastLine(gen));
  check(`${total} 张图自检没有问题（线端落在轮廓上、箭头不互相压住、线和标签不进无关的框）`, render.status === 0, lastLine(render));
  check(`${total} 张图都压平了`, flat.status === 0, lastLine(flat));
  const pageOf = (name) => (fs.existsSync(path.join(svg_dir, `${name}.html`)) ? fs.readFileSync(path.join(svg_dir, `${name}.html`), 'utf8') : '');
  for (const item of figure_list) {
    const size = gen.stdout.match(new RegExp(`^${item.name}：\\w+，(\\d+×\\d+)`, 'm'))?.[1];
    check(`${item.name} 生成的尺寸是 ${item.size}`, size === item.size, size || '没有生成');
    const count = pageOf(item.name) ? svgCount(pageOf(item.name)) : null;
    const note = count ? Object.entries(count).map(([key, value]) => `${key} ${value}${value === item.count[key] ? '' : `（应为 ${item.count[key]}）`}`).join('，') : '没有压平';
    check(`${item.name} 压平后的图元个数`, Boolean(count) && JSON.stringify(count) === JSON.stringify(item.count), note);
  }

  // 逐条线核对静态 SVG：两端落在所连形状的轮廓上，从 from 画到 to，虚实与两端的符号照定义
  for (const [name, definition] of definition_map) {
    const page = pageOf(name);
    const { problem_list, count } = page ? edgeProblems(definition, page, true) : { problem_list: ['没有压平'], count: 0 };
    check(`${name} 逐条线：两端的形状、方向、虚实、符号与定义一致`, !problem_list.length && count === definition.edges.length, problem_list.join('；') || `${count} 条`);
  }

  // 同一侧的箭头按箭头的宽度隔开：四条开口箭头进归档主机的左边，相邻两条至少隔 11 像素
  {
    const tip_list = svgParts(pageOf('d-receiver')).polyline_list.filter((line) => line.end === 'open-arrow').map((line) => line.point_list.at(-1));
    const y_list = tip_list.map((point) => point[1]).sort((a, b) => a - b);
    const gap_list = y_list.slice(1).map((y, index) => y - y_list[index]);
    check('d-receiver：四个开口箭头都在归档主机的左边，相邻两个至少隔 11 像素', tip_list.length === 4 && new Set(tip_list.map((point) => point[0])).size === 1 && Math.min(...gap_list) >= 11, `间距 ${gap_list.join('、')}`);
  }

  // 部署图的线不进无关的框：入口主机到出口主机的线和它的标签都在监控服务器的框外
  {
    const parts = svgParts(pageOf('d-through-5'));
    const title = parts.text_list.find((text) => text.text === '«device»监控服务器');
    const frame = title && parts.rect_list.find((rect) => !rect.filled && title.x > rect.x1 && title.x < rect.x2 && title.y > rect.y1 && title.y < rect.y1 + 40);
    const line = parts.polyline_list.find((item) => item.end === 'filled-triangle' && item.point_list[0][0] < (frame?.x1 ?? 0));
    const label = parts.text_list.find((text) => text.text === '请求');
    const label_box = label && textBox(label);
    const label_out = Boolean(label_box && frame) && (label_box.x2 <= frame.x1 || label_box.x1 >= frame.x2 || label_box.y2 <= frame.y1 || label_box.y1 >= frame.y2);
    check('d-through-5：“请求”线绕开监控服务器的框，标签也在框外', Boolean(frame && line) && !polylineEnters(line.point_list, frame) && label_out, frame && line ? line.point_list.map((point) => point.join(',')).join(' ') : '找不到框或线');
  }

  // 参与者之间的泛化绕开系统边界
  {
    const parts = svgParts(pageOf('u-actor-gen'));
    const boundary = parts.rect_list.find((rect) => !rect.filled);
    const line = parts.polyline_list.find((item) => item.end === 'hollow-triangle');
    check('u-actor-gen：两个参与者之间的泛化不进系统边界', Boolean(boundary && line) && !polylineEnters(line.point_list, boundary), line ? line.point_list.map((point) => point.join(',')).join(' ') : '找不到泛化线');
  }

  // 系统边界的名称在框内上方居中，没有线从名称上穿过
  for (const [name, definition] of definition_map) {
    if (definition.type !== 'usecase') continue;
    const parts = svgParts(pageOf(name));
    const boundary = parts.rect_list.find((rect) => !rect.filled);
    const title = parts.text_list.find((text) => text.text === definition.boundary);
    const box = title && textBox(title);
    const crossed = box ? parts.polyline_list.filter((line) => polylineEnters(line.point_list, { x1: box.x1 - 1.5, y1: box.y1 - 1.5, x2: box.x2 + 1.5, y2: box.y2 + 1.5 })) : [];
    const centered = Boolean(boundary && title) && Math.abs(title.x - (boundary.x1 + boundary.x2) / 2) <= 0.5 && title.y > boundary.y1 && title.y < boundary.y1 + 30;
    check(`${name}：系统边界的名称在框内上方居中，没有线从名称上穿过`, centered && !crossed.length, title ? `名称 x ${title.x}，框 ${boundary?.x1}～${boundary?.x2}${crossed.length ? `，穿过的线 ${crossed.length} 条` : ''}` : '找不到名称');
  }

  // 部署图的圆柱：第二行起的说明比名称小一号（HTML 与静态 SVG）
  {
    const html = fs.readFileSync(path.join(out_dir, 'd-full.html'), 'utf8');
    const cylinder = html.match(/<div class="node cyl" data-id="db"[^>]*>([\s\S]*?)<\/div><div class="cap"/)?.[1] || '';
    const class_list = [...cylinder.matchAll(/class="tl ([^"]+)">([^<]*)</g)].map(([, name, text]) => `${text}：${name}`);
    const span_list = svgParts(pageOf('d-full')).text_list.find((text) => text.text === '借阅记录历史数据')?.span_list || [];
    const ok = class_list.join('；') === '借阅记录：t15 b；历史数据：t14' && span_list.map((span) => `${span.size}${span.bold ? 'b' : ''}`).join() === '15b,14';
    check('d-full：圆柱的名称 15 号粗体，说明 14 号常规字', ok, `HTML ${class_list.join('；')}，静态 SVG ${span_list.map((span) => `${span.text} ${span.size}`).join('；')}`);
  }

  // 该拦住的：审计报告的反例与参与者构造型拼错，报错的字段和说明
  const blocked_list = [
    { name: 'include-four', expect: ['“common”的左边（left）接了 4 条线：edges[1]（a0 → common）、edges[2]（a1 → common）、edges[3]（a2 → common）、edges[4]（a3 → common）', '带箭头的线相邻两条至少要隔 11 像素，这一侧排不下：把其中几条的 to_side 改成 "top" 或 "bottom"'] },
    { name: 'generalize-five', expect: ['“common”的左边（left）接了 5 条线：edges[1]（a0 → common）、edges[2]（a1 → common）、edges[3]（a2 → common）、edges[4]（a3 → common）、edges[5]（a4 → common）', '至少要隔 16 像素，这一侧排不下：把其中几条的 to_side 改成 "top" 或 "bottom"'] },
    { name: 'u-top-normal', expect: ['edges[0]（a → b）的 from_side 为 right、to_side 为 top，只能从上边穿过系统边界“借阅系统”的名称：名称固定居中，改用别的侧'] },
    { name: 'd-group-in-env', expect: ['错误：groups[1].members：“env”（groups[1].stereotype 为 execution environment）里放了运行节点“srv”（groups[0].stereotype 为 device）：两个运行节点相套时只能是设备（device）里放执行环境（executionEnvironment）'] },
    { name: 'd-host-in-env', expect: ['错误：groups[0].members：“vm”（groups[0].stereotype 为 execution environment）里放了运行节点“srv”（nodes[0].stereotype 为 device）'] },
    { name: 'd-cycle', expect: ['错误：groups[0].members：分组互相包含，成了环：“env”包含“srv”，“srv”包含“env”'] },
    { name: 'actor-stereo', expect: ['错误：nodes[0].stereotype：取值 "sysetm" 不对（可选：system、device）'] },
  ];
  for (const item of blocked_list) {
    const case_out = path.join(NEW_ROOT, 'counterexamples', item.name);
    const result = run(path.join(NEW, 'gen-figure.mjs'), [path.join(COUNTER, `${item.name}.json`), case_out], NEW_ENV);
    const output = `${result.stdout}\n${result.stderr}`;
    const missing = item.expect.filter((text) => !output.includes(text));
    const line = output.split('\n').find((text) => text.includes('错误：') || text.includes('排版失败'))?.trim() || lastLine(result);
    check(`${item.name}：报错，不生成`, result.status === 1 && !fs.existsSync(path.join(case_out, `${item.name}.html`)) && !missing.length, missing.length ? `少了：${missing.join('；')}` : line);
  }

  // 两个框互为成员：报出环，不卡住，目录里别的定义照常生成
  {
    const cycle_dir = path.join(IN_ROOT, 'cycle');
    const cycle_out = path.join(NEW_ROOT, 'cycle');
    fs.mkdirSync(cycle_dir, { recursive: true });
    for (const name of ['d-cycle', 'd-full']) fs.copyFileSync(path.join(COUNTER, `${name}.json`), path.join(cycle_dir, `${name}.json`));
    const started = Date.now();
    const result = spawnSync(process.execPath, [path.join(NEW, 'gen-figure.mjs'), cycle_dir, cycle_out], { cwd: CWD, env: NEW_ENV, encoding: 'utf8', timeout: 20000 });
    const seconds = (Date.now() - started) / 1000;
    const made = (name) => fs.existsSync(path.join(cycle_out, `${name}.html`));
    check('d-cycle 与别的定义放在一个目录：报出环、不卡住，别的定义照常生成', result.status === 1 && !made('d-cycle') && made('d-full') && seconds < 10 && (result.stdout || '').includes('成了环'), `退出码 ${result.status}，${seconds.toFixed(1)} 秒`);
  }

  // 自检要报的：把画对的 HTML 改坏，逐项报得出
  {
    const bad_dir = path.join(NEW_ROOT, 'self-check-bad');
    fs.mkdirSync(bad_dir, { recursive: true });
    const htmlOf = (name) => fs.readFileSync(path.join(out_dir, `${name}.html`), 'utf8');
    // 找不到要改的地方时返回空串，这一项记为不通过
    const replaceOnce = (text, from, to) => (text.includes(from) ? text.replace(from, to) : '');
    // u-fan-4 的第一条线是一段横线：从人形右侧停线处画到用例椭圆的左边
    const fan = htmlOf('u-fan-4');
    const first = fan.match(/<div class="ln" data-edge="e0" data-from="u"[^>]*style="left:([\d.]+)px;top:([\d.]+)px;width:([\d.]+)px;height:1px">/);
    const [left, width] = first ? [Number(first[1]), Number(first[3])] : [0, 0];
    const widthStyle = (x, w) => `style="left:${x}px;top:${first?.[2]}px;width:${w}px;height:1px"`;
    const receiver = htmlOf('d-receiver');
    const raised = receiver.replace(/(data-edge="e1"[^>]*|data-head-of="e1:end"[^>]*)top:135\.5px/g, '$1top:128.5px');
    const bad_list = [
      { name: 'short', title: '线端没碰到用例的椭圆', expect: '连线没碰到节点：u → a0 的终点离', html: first ? replaceOnce(fan, widthStyle(left, width), widthStyle(left, Number((width - 4).toFixed(2)))) : '' },
      { name: 'into', title: '线端穿进用例的椭圆', expect: '连线穿进节点：u → a0 的终点进了', html: first ? replaceOnce(fan, widthStyle(left, width), widthStyle(left, Number((width + 6).toFixed(2)))) : '' },
      { name: 'actor', title: '线端越过人形外侧的留白', expect: '连线穿进节点：u → a0 的起点进了', html: first ? replaceOnce(fan, widthStyle(left, width), widthStyle(left - 4, Number((width + 4).toFixed(2)))) : '' },
      // d-receiver 第二条线连同箭头上移 7 像素，与第一条的箭头叠在一起
      { name: 'heads', title: '不同线的箭头互相压住', expect: '箭头互相压住：b → a 与 c → a', html: raised === receiver ? '' : raised },
      // d-through-5：“请求”线下边那一段挪进监控服务器的框；标签挪进框里
      { name: 'frame-line', title: '线进了无关的框', expect: '连线进了无关的框：n1 → n3 进了框“«device»监控服务器”', html: replaceOnce(htmlOf('d-through-5'), 'style="left:69.5px;top:487.5px;width:321px', 'style="left:69.5px;top:300.5px;width:321px') },
      { name: 'frame-label', title: '标签进了无关的框', expect: '（n1 → n3）进了框“«device»监控服务器”', html: replaceOnce(htmlOf('d-through-5'), 'data-label-of="e0" style="left:119px;top:466px', 'data-label-of="e0" style="left:180px;top:300px') },
    ];
    for (const item of bad_list) if (item.html) fs.writeFileSync(path.join(bad_dir, `bad-${item.name}.html`), item.html);
    const bad_render = run(path.join(NEW, 'render-figures.mjs'), [bad_dir], NEW_ENV);
    const problemsOf = (name) => {
      const block = bad_render.stdout.split(/\n(?=\S)/).find((text) => text.startsWith(`bad-${name}.html：`)) || '';
      return block.split('\n').filter((line) => line.includes('问题：')).map((line) => line.replace(/^\s*问题：/, ''));
    };
    for (const item of bad_list) {
      const problem_list = problemsOf(item.name);
      const hit = problem_list.find((text) => text.includes(item.expect));
      check(`自检报得出：${item.title}`, Boolean(item.html) && bad_render.status === 1 && Boolean(hit), item.html ? hit || problem_list.join('；') || '没报' : 'HTML 里找不到要改的地方');
    }
  }

  // 定义检查：从两个样例各改出一处错，都要报错、不生成；用例名过长只报“需留意”
  const [usecase, deployment] = ['usecase-form-version', 'deployment-form-version'].map((name) => fs.readFileSync(path.join(ASSETS, `${name}.json`), 'utf8'));
  const nodeOf = (definition, id) => definition.nodes.find((node) => node.id === id);
  const groupOf = (definition, id) => definition.groups.find((group) => group.id === id);
  const nest_text = '两个运行节点相套时只能是设备（device）里放执行环境（executionEnvironment）';
  const case_list = [
    { name: 'usecase-13', base: usecase, expect: '用例 13 个，超过 12 个', change: (d) => [1, 2, 3, 4, 5, 6].forEach((n) => d.nodes.push({ id: `more_${n}`, text: `用例${n}`, row: 5 + n, col: 2 })) },
    { name: 'usecase-no-boundary', base: usecase, expect: '缺少“boundary”', change: (d) => delete d.boundary },
    { name: 'usecase-actor-inside', base: usecase, expect: '“fill_sys”在系统边界的范围里', change: (d) => (nodeOf(d, 'fill_sys').col = 3) },
    { name: 'usecase-association', base: usecase, expect: '这里两端都是用例', change: (d) => d.edges.push({ from: 'uc_create', to: 'uc_edit' }) },
    { name: 'usecase-include-actor', base: usecase, expect: 'include 只用在用例之间', change: (d) => d.edges.push({ from: 'designer', to: 'uc_check', rel: 'include' }) },
    { name: 'usecase-generalization', base: usecase, expect: '泛化只用在参与者之间或用例之间', change: (d) => d.edges.push({ from: 'uc_query', to: 'user', rel: 'generalization' }) },
    { name: 'usecase-label', base: usecase, expect: '没有“label”这个字段', change: (d) => (d.edges[0].label = '使用') },
    { name: 'deployment-edge-frame', base: deployment, expect: '“app_host”是框', change: (d) => d.edges.push({ from: 'page', to: 'app_host' }) },
    { name: 'deployment-outside', base: deployment, expect: '“log”不在运行节点里', change: (d) => d.nodes.push({ id: 'log', text: '日志服务', row: 3, col: 1 }) },
    // plugin 用旧写法 execution environment：照样认作执行环境，报错里照定义的原文写
    { name: 'deployment-env-in-env', base: deployment, expect: `groups[1].members：“browser”（groups[1].stereotype 为 executionEnvironment）里放了运行节点“plugin”（groups[5].stereotype 为 execution environment）：${nest_text}`, change: (d) => {
      d.groups.push({ id: 'plugin', stereotype: 'execution environment', title: '插件环境', members: ['page'] });
      groupOf(d, 'browser').members = ['plugin'];
    } },
    { name: 'deployment-node-in-env', base: deployment, expect: `groups[1].members：“browser”（groups[1].stereotype 为 executionEnvironment）里放了运行节点“tool”（nodes[5].stereotype 为 executionEnvironment）：${nest_text}`, change: (d) => {
      d.nodes.push({ id: 'tool', kind: 'node', stereotype: 'executionEnvironment', text: '插件', row: 2, col: 1 });
      groupOf(d, 'browser').members.push('tool');
    } },
    { name: 'deployment-device-in-device', base: deployment, expect: `groups[0].members：“pc”（groups[0].stereotype 为 device）里放了运行节点“card”（nodes[5].stereotype 为 device）：${nest_text}`, change: (d) => {
      d.nodes.push({ id: 'card', kind: 'node', stereotype: 'device', text: '加密卡', row: 2, col: 1 });
      groupOf(d, 'pc').members.push('card');
    } },
    { name: 'deployment-external-inner', base: deployment, expect: '外部边界放在最外层', change: (d) => d.groups.push({ id: 'room', stereotype: 'device', title: '机房', members: ['fill_sys'] }) },
    { name: 'deployment-external-stereotype', base: deployment, expect: '外部边界不写构造型', change: (d) => (groupOf(d, 'fill_sys').stereotype = 'device') },
    { name: 'deployment-component-in-external', base: deployment, expect: '“fill_svc”直接放在外部边界里', change: (d) => {
      d.nodes.push({ id: 'fill_svc', text: '填报服务', row: 3, col: 3 });
      groupOf(d, 'fill_sys').members.push('fill_svc');
    } },
    { name: 'deployment-stereotype', base: deployment, expect: '取值 "server" 不对（可选：device、executionEnvironment）', change: (d) => (groupOf(d, 'pc').stereotype = 'server') },
    { name: 'deployment-node-stereotype', base: deployment, expect: '缺少“stereotype”（可选：device、executionEnvironment）', change: (d) => delete nodeOf(d, 'fill_host').stereotype },
    { name: 'deployment-env-node-in-device', base: deployment, allowed: true, change: (d) => {
      d.nodes.push({ id: 'vm', kind: 'node', stereotype: 'execution environment', text: '虚拟机', row: 2, col: 1 });
      groupOf(d, 'pc').members.push('vm');
    } },
    { name: 'usecase-long-name', base: usecase, warn: true, expect: '“新建一张空白的表单模板”超过 9 个字', change: (d) => (nodeOf(d, 'uc_create').text = '新建一张空白的表单模板') },
  ];
  const case_dir = path.join(IN_ROOT, 'new-kind-cases');
  fs.mkdirSync(case_dir, { recursive: true });
  for (const item of case_list) {
    const definition = JSON.parse(item.base);
    item.change(definition);
    const file = path.join(case_dir, `${item.name}.json`);
    fs.writeFileSync(file, JSON.stringify(definition, null, 2));
    const case_out = path.join(NEW_ROOT, 'new-kind-cases', item.name);
    const result = run(path.join(NEW, 'gen-figure.mjs'), [file, case_out], NEW_ENV);
    const output = `${result.stdout}\n${result.stderr}`;
    const html_made = fs.existsSync(path.join(case_out, `${item.name}.html`));
    const line = (item.expect && output.split('\n').find((text) => text.includes(item.expect))?.trim()) || lastLine(result);
    if (item.allowed) check(`${item.name}：设备里放执行环境的 node，照常生成`, result.status === 0 && html_made, line);
    else if (item.warn) check(`${item.name}：报“需留意”，照常生成`, result.status === 0 && html_made && output.includes(item.expect), line);
    else check(`${item.name}：报错，不生成`, result.status === 1 && !html_made && output.includes(item.expect), line);
  }

  // 运行环境的构造型画成 UML 的关键字 «executionEnvironment»。样例写 executionEnvironment；把它换成旧写法 execution environment，
  // 照样生成，页面逐字节相同
  {
    const form_list = [['new-form', deployment], ['old-form', deployment.replaceAll('"executionEnvironment"', '"execution environment"')]];
    const html_list = form_list.map(([dir, text]) => {
      const file = path.join(IN_ROOT, dir, 'deployment-form-version.json');
      fs.mkdirSync(path.dirname(file), { recursive: true });
      fs.writeFileSync(file, text);
      const result = run(path.join(NEW, 'gen-figure.mjs'), [file, path.join(NEW_ROOT, dir)], NEW_ENV);
      const html_file = path.join(NEW_ROOT, dir, 'deployment-form-version.html');
      return result.status === 0 && fs.existsSync(html_file) ? fs.readFileSync(html_file, 'utf8') : '';
    });
    check(
      '部署图的执行环境画成 «executionEnvironment»；定义里写旧写法 execution environment 的照样生成，页面相同',
      form_list[1][1].includes('"execution environment"') && Boolean(html_list[0]) && html_list[0] === html_list[1]
        && html_list[0].includes('«executionEnvironment»') && !html_list[0].includes('«execution environment»'),
      html_list.map((html) => (html ? `${html.length} 字` : '没有生成')).join('，'),
    );
  }
}

// ---------- 十一、组件图的两个反例：挤在一起的箭头、线穿过无关的分组框 ----------

console.log('\n十一、组件图的两个反例');
{
  const in_dir = path.join(IN_ROOT, 'component-cases');
  const [out_dir, svg_dir] = [path.join(NEW_ROOT, 'component-cases'), path.join(NEW_ROOT, 'component-cases-svg')];
  fs.mkdirSync(in_dir, { recursive: true });
  for (const name of ['component-four-dashed', 'component-wall']) fs.copyFileSync(path.join(COUNTER, `${name}.json`), path.join(in_dir, `${name}.json`));
  const gen = run(path.join(NEW, 'gen-figure.mjs'), [in_dir, out_dir], NEW_ENV);
  const flat = run(path.join(NEW, 'export-html-to-svg.mjs'), [out_dir, svg_dir], NEW_ENV);
  check('两张组件图都生成、压平了', gen.status === 0 && flat.status === 0, lastLine(flat));
  const pageOf = (name) => (fs.existsSync(path.join(svg_dir, `${name}.html`)) ? fs.readFileSync(path.join(svg_dir, `${name}.html`), 'utf8') : '');

  // 四条带开口箭头的虚线进同一个框的同一侧，箭头相距不到一个箭头宽：压平按每个箭头自己的几笔认，不按远近凑
  const definition = JSON.parse(fs.readFileSync(path.join(in_dir, 'component-four-dashed.json'), 'utf8'));
  const { problem_list, count } = edgeProblems(definition, pageOf('component-four-dashed'), false);
  const polyline_count = svgParts(pageOf('component-four-dashed')).polyline_list.length;
  check('component-four-dashed 逐条线：四条虚线各在“归档服务”一端有一个开口箭头，没有散笔', !problem_list.length && count === 4 && polyline_count === 4, problem_list.join('；') || `${count} 条线，折线 ${polyline_count} 条`);

  // 组件图的分组框：线和标签不进与两端都无关的框
  const parts = svgParts(pageOf('component-wall'));
  const title = parts.text_list.find((text) => text.text === '审批分系统');
  const frame = title && parts.rect_list.find((rect) => !rect.filled && title.x > rect.x1 && title.x < rect.x2 && title.y > rect.y1 && title.y < rect.y1 + 30);
  const line = parts.polyline_list.find((item) => item.end === 'filled-triangle' || item.start === 'filled-triangle');
  const label = parts.text_list.find((text) => text.text === '归档请求');
  const label_box = label && textBox(label);
  const label_out = Boolean(label_box && frame) && (label_box.x2 <= frame.x1 || label_box.x1 >= frame.x2 || label_box.y2 <= frame.y1 || label_box.y1 >= frame.y2);
  check('component-wall：“归档请求”线绕开审批分系统的框，标签也在框外', Boolean(frame && line) && !polylineEnters(line.point_list, frame) && label_out, line ? line.point_list.map((point) => point.join(',')).join(' ') : '找不到线');
}

// ---------- 十二、上色：定义目录里的主题文件 ----------

console.log('\n十二、上色');
{
  const THEME = '#1F4E79';
  // 浅色：主题色占 15%、白占 85%，各分量四舍五入
  const TINT = '#DDE4EB';
  const [theme_lc, tint_lc] = [THEME.toLowerCase(), TINT.toLowerCase()];
  const UML_KIND_LIST = ['activity-version-publish', 'class-version-model', 'component-version-arch', 'sequence-version-publish', 'state-form-version', 'usecase-form-version', 'deployment-form-version'];
  const LAYER_ID_LIST = ['tool-3-7', 'tool-a', 'tool-b'];
  // 压平后填浅色的图元个数：时序图的参与者框（圆柱是一个组和顶盖），层次框图的层名框（tool-a 三层，单个侧栏框不填；
  // tool-b 三层加侧栏里的一层），组成图的根框和模块框，甘特图的非关键任务条（含图例）；别的图没有
  const TINT_COUNT = { 'sequence-version-publish': 5, 'tool-3-7': 4, 'tool-a': 3, 'tool-b': 4, 'composition-example': 4, 'schedule-example': 2 };

  /**
   * 十种图出一套：定义拷进 <in>/theme/<套>/ 的四个目录，color 不空时每个目录放一份主题文件；出页面、PNG，跑自检，压平。
   * @param {string} variant 套名
   * @param {string} color 主题色，空串为黑白
   * @returns {object} 各目录与各次运行
   */
  const makeSet = (variant, color) => {
    const in_dir = path.join(IN_ROOT, 'theme', variant);
    const out_dir = path.join(NEW_ROOT, 'theme', variant);
    const def_dir = Object.fromEntries(['uml', 'layers', 'composition', 'gantt'].map((name) => [name, path.join(in_dir, name)]));
    const [uml_dir, layer_dir, split_dir, other_dir, svg_dir] = ['uml', 'layers', 'layers/split', 'other', 'svg'].map((name) => path.join(out_dir, name));
    for (const dir of Object.values(def_dir)) fs.mkdirSync(dir, { recursive: true });
    for (const name of UML_KIND_LIST) fs.copyFileSync(path.join(ASSETS, `${name}.json`), path.join(def_dir.uml, `${name}.json`));
    fs.copyFileSync(path.join(ASSETS, 'layers-example.json'), path.join(def_dir.layers, 'layers-example.json'));
    fs.copyFileSync(path.join(FIXTURES, 'layers-multi.json'), path.join(def_dir.layers, 'layers-multi.json'));
    fs.copyFileSync(path.join(ASSETS, 'composition-example.json'), path.join(def_dir.composition, 'composition-example.json'));
    fs.copyFileSync(path.join(ASSETS, 'schedule-example.json'), path.join(def_dir.gantt, 'schedule-example.json'));
    if (color) for (const dir of Object.values(def_dir)) fs.writeFileSync(path.join(dir, 'figure-theme.json'), `{ "color": "${color}" }\n`);
    const gen_list = [
      { key: 'gen-figure', dir: def_dir.uml, result: run(path.join(NEW, 'gen-figure.mjs'), [def_dir.uml, uml_dir], NEW_ENV) },
      ...['layers-example', 'layers-multi'].map((name) => ({
        key: `gen-layers ${name}`, dir: def_dir.layers,
        result: run(path.join(NEW, 'gen-layers.mjs'), [path.join(def_dir.layers, `${name}.json`), path.join(layer_dir, `${name}.html`), '--split', split_dir], NEW_ENV),
      })),
      { key: 'gen-composition', dir: def_dir.composition, result: run(path.join(NEW, 'gen-composition.mjs'), [path.join(def_dir.composition, 'composition-example.json'), path.join(other_dir, 'composition-example.html')], NEW_ENV) },
      { key: 'gen_gantt', dir: def_dir.gantt, result: run(path.join(NEW, 'gen_gantt.mjs'), [path.join(def_dir.gantt, 'schedule-example.json'), path.join(other_dir, 'schedule-example.html')], NEW_ENV) },
    ];
    const check_list = [
      { key: 'render-figures', result: run(path.join(NEW, 'render-figures.mjs'), [uml_dir], NEW_ENV) },
      ...['layers-example', 'layers-multi'].map((name) => ({
        key: `check-layers ${name}`, result: run(path.join(NEW, 'check-layers.mjs'), [path.join(layer_dir, `${name}.html`), path.join(layer_dir, 'check')], NEW_ENV),
      })),
    ];
    const export_list = [uml_dir, split_dir, other_dir].map((dir) => run(path.join(NEW, 'export-html-to-svg.mjs'), [dir, svg_dir], NEW_ENV));
    const png_list = [
      ...UML_KIND_LIST.map((name) => path.join(uml_dir, `${name}.png`)),
      ...LAYER_ID_LIST.map((id) => path.join(layer_dir, 'check', `${id}.png`)),
      ...['composition-example', 'schedule-example'].map((name) => path.join(other_dir, `${name}.png`)),
    ];
    return { def_dir, uml_dir, svg_dir, gen_list, check_list, export_list, png_list };
  };
  const bw = makeSet('bw', '');
  const blue = makeSet('blue', THEME);
  // 两套的目录只差套名；比输出时换成同一个记号，并去掉主题那一行
  const plain = (text) => text.split(path.join(IN_ROOT, 'theme', 'bw')).join('<套>').split(path.join(IN_ROOT, 'theme', 'blue')).join('<套>')
    .split(path.join(NEW_ROOT, 'theme', 'bw')).join('<套>').split(path.join(NEW_ROOT, 'theme', 'blue')).join('<套>')
    .split('\n').filter((line) => !line.startsWith('主题色 ')).join('\n');

  // 生成：上色的每次都打印主题那一行，写明主题色、浅色和主题文件；黑白的不打印；别的输出（尺寸、自检、需留意）与黑白版相同
  bw.gen_list.forEach((bw_gen, index) => {
    const blue_gen = blue.gen_list[index];
    const theme_line = `主题色 ${THEME}（浅色 ${TINT}），出自 ${path.join(blue_gen.dir, 'figure-theme.json')}`;
    const printed = blue_gen.result.stdout.split('\n').includes(theme_line);
    check(
      `上色 ${blue_gen.key}：生成了，打印主题那一行；黑白版不打印这一行`,
      blue_gen.result.status === 0 && printed && bw_gen.result.status === 0 && !bw_gen.result.stdout.includes('主题色'),
      printed ? lastLine(blue_gen.result) : `没有这一行：${theme_line}`,
    );
    check(
      `上色 ${blue_gen.key}：除主题那一行外，输出（尺寸、自检、需留意）与黑白版相同`,
      plain(blue_gen.result.stdout) === plain(bw_gen.result.stdout) && plain(blue_gen.result.stderr) === plain(bw_gen.result.stderr),
    );
  });
  {
    const made_list = fs.readdirSync(blue.uml_dir).filter((name) => name.endsWith('.html')).sort();
    check(
      '上色 gen-figure 给目录：主题文件不当定义，只出 7 张图',
      made_list.join() === UML_KIND_LIST.map((name) => `${name}.html`).sort().join() && !blue.gen_list[0].result.stdout.includes('figure-theme：'),
      `${made_list.length} 张`,
    );
  }

  // 自检：上色前后报的相同，都没有问题
  bw.check_list.forEach((bw_check, index) => {
    const blue_check = blue.check_list[index];
    check(
      `上色 ${blue_check.key}：自检没有问题，输出与黑白版相同`,
      blue_check.result.status === 0 && plain(blue_check.result.stdout) === plain(bw_check.result.stdout),
      lastLine(blue_check.result),
    );
  });

  // PNG：尺寸与黑白版相同；上色的有主题色的像素，黑白的没有
  /**
   * 数 PNG 里一块范围内的像素：接近主题色的，接近黑色的（三个分量都低于 100）。
   * @param {string} file PNG
   * @param {number[]} [box] 范围 [x1, y1, x2, y2]，单位是 PNG 的像素；不给时数整张
   * @returns {{ theme: number, dark: number }} 个数；文件不在时都是 -1
   */
  const pixelCount = (file, box) => {
    if (!fs.existsSync(file)) return { theme: -1, dark: -1 };
    const { channels, pixels } = decodePng(file);
    const [width, height] = pngSize(file);
    const [x1, y1, x2, y2] = box || [0, 0, width, height];
    let [theme, dark] = [0, 0];
    for (let y = Math.max(0, y1); y < Math.min(height, y2); y += 1) {
      for (let x = Math.max(0, x1); x < Math.min(width, x2); x += 1) {
        const index = (y * width + x) * channels;
        const [red, green, blue_value] = [pixels[index], pixels[index + 1], pixels[index + 2]];
        if (Math.abs(red - 0x1f) <= 24 && Math.abs(green - 0x4e) <= 24 && Math.abs(blue_value - 0x79) <= 24) theme += 1;
        else if (red < 100 && green < 100 && blue_value < 100) dark += 1;
      }
    }
    return { theme, dark };
  };
  bw.png_list.forEach((bw_png, index) => {
    const blue_png = blue.png_list[index];
    const name = path.basename(blue_png);
    const both = fs.existsSync(bw_png) && fs.existsSync(blue_png);
    const [bw_size, blue_size] = both ? [pngSize(bw_png).join('×'), pngSize(blue_png).join('×')] : ['', ''];
    const [bw_count, blue_count] = both ? [pixelCount(bw_png).theme, pixelCount(blue_png).theme] : [-1, -1];
    check(
      `上色 ${name}：尺寸与黑白版相同，有主题色的像素，黑白版没有`,
      both && bw_size === blue_size && blue_count > 0 && bw_count === 0,
      both ? `${blue_size}，主题色像素 ${blue_count}（黑白版 ${bw_count}）` : '缺 PNG',
    );
  });

  // 压平：逐个图元对照两版的颜色
  check('上色 压平：两套都压平了', [...bw.export_list, ...blue.export_list].every((result) => result.status === 0), blue.export_list.map(lastLine).join('；'));
  const DARK_SET = new Set(['#000000', '#111111', '#222222']);
  /**
   * 同一张图黑白版与上色版的静态 SVG，逐个图元对照填色和线色：
   * 字不变；原来是黑色、近黑（#111111、#222222）的线和实心图形换成主题色；甘特图浅灰的非关键任务条（#d8d8d8）填浅色；
   * 原来填白或不填的框可以填浅色（名称区，个数另核）；别的颜色不变。<defs> 里给浏览器预览的箭头：图里有挂箭头的线时
   * 黑色换成主题色，没有时不变。去掉全部颜色以后两版逐字相同。
   * @param {string} bw_page 黑白版
   * @param {string} blue_page 上色版
   * @returns {{ problem_list: string[], tint_count: number }} 对不上的地方，填浅色的图元个数
   */
  const colorProblems = (bw_page, blue_page) => {
    const strip = (page) => page.replace(/#[0-9a-fA-F]{6}\b/g, '#').replace(/="none"/g, '="#"');
    const problem_list = strip(bw_page) === strip(blue_page) ? [] : ['去掉颜色以后两版不同'];
    const tagsOf = (page) => page.slice(page.indexOf('<svg')).match(/<defs>|<\/defs>|<[a-z]+\s[^>]*>/g) || [];
    const colorsOf = (tag) => new Map([...tag.matchAll(/\s(fill|stroke)="([^"]*)"/g)].map(([, key, value]) => [key, value.toLowerCase()]));
    const has_marker = /marker-(start|end)="url\(#/.test(bw_page);
    const blue_tags = tagsOf(blue_page);
    let [in_defs, tint_count] = [false, 0];
    tagsOf(bw_page).forEach((bw_tag, index) => {
      if (bw_tag === '<defs>' || bw_tag === '</defs>') {
        in_defs = bw_tag === '<defs>';
        return;
      }
      const name = bw_tag.match(/^<([a-z]+)/)[1];
      const blue_colors = colorsOf(blue_tags[index] || '');
      for (const [key, before] of colorsOf(bw_tag)) {
        const after = blue_colors.get(key);
        let expect = before;
        if (in_defs) expect = has_marker && before === '#000000' ? theme_lc : before;
        else if (name === 'text' || name === 'tspan') expect = before;
        else if (DARK_SET.has(before)) expect = theme_lc;
        else if (key === 'fill' && (before === '#d8d8d8' || ((before === '#ffffff' || before === 'none') && after === tint_lc))) expect = tint_lc;
        if (!in_defs && key === 'fill' && after === tint_lc) tint_count += 1;
        if (after !== expect && problem_list.length < 5) problem_list.push(`第 ${index + 1} 个 <${name}> 的 ${key}：${before} 变成 ${after}，应为 ${expect}`);
      }
    });
    return { problem_list, tint_count };
  };
  const svg_name_list = [...UML_KIND_LIST, ...LAYER_ID_LIST, 'composition-example', 'schedule-example'];
  for (const name of svg_name_list) {
    const [bw_file, blue_file] = [path.join(bw.svg_dir, `${name}.html`), path.join(blue.svg_dir, `${name}.html`)];
    if (!fs.existsSync(bw_file) || !fs.existsSync(blue_file)) {
      check(`上色 ${name} 静态 SVG：线、框是主题色，名称区填浅色，字是黑的`, false, '没有压平');
      continue;
    }
    const { problem_list, tint_count } = colorProblems(fs.readFileSync(bw_file, 'utf8'), fs.readFileSync(blue_file, 'utf8'));
    const expect_tint = TINT_COUNT[name] || 0;
    check(
      `上色 ${name} 静态 SVG：线、框是主题色，名称区填浅色，字是黑的，只换了颜色`,
      !problem_list.length && tint_count === expect_tint,
      problem_list.join('；') || `填浅色的图元 ${tint_count} 个${tint_count === expect_tint ? '' : `，应为 ${expect_tint} 个`}`,
    );
  }

  // 层次框图的层间说明连同两侧的 ⇧ 是一行字，上色后仍是黑色（look.md“颜色”）：tool-a 的“数据处理支撑”这一行，
  // 页面截图里没有主题色、有黑字，静态 SVG 里这一行的字是黑色
  {
    const SUPPORT_TEXT = '⇧数据处理支撑⇧';
    const page_file = path.join(blue.svg_dir, 'tool-a.html');
    const page = fs.existsSync(page_file) ? fs.readFileSync(page_file, 'utf8') : '';
    const support_tag = (page.match(/<text\s[^>]*>[\s\S]*?<\/text>/g) || []).find((tag) => tag.includes(SUPPORT_TEXT)) || '';
    const fill_list = [...support_tag.matchAll(/\sfill="([^"]*)"/g)].map(([, value]) => value.toLowerCase());
    const span = page ? svgParts(page).text_list.find((text) => text.text === SUPPORT_TEXT)?.span_list[0] : null;
    // 截图是 2 倍像素，原点与静态 SVG 相同；数这一行字左右各 100、上 18、下 6 个 CSS 像素以内（两层的框线在这以外）
    const png = blue.png_list.find((file) => path.basename(file) === 'tool-a.png');
    const count = span ? pixelCount(png, [span.x - 100, span.y - 18, span.x + 100, span.y + 6].map((value) => Math.round(value * 2))) : { theme: -1, dark: -1 };
    check(
      `上色 tool-a：层间说明连同两侧的 ⇧ 仍是黑字（截图里这一行没有主题色，静态 SVG 里这一行是黑色）`,
      fill_list.length > 0 && fill_list.every((value) => value === '#000000') && count.theme === 0 && count.dark > 0,
      support_tag ? `静态 SVG 字色 ${[...new Set(fill_list)].join('、')}；截图这一行主题色像素 ${count.theme}，黑色像素 ${count.dark}` : '静态 SVG 里找不到这一行',
    );
  }

  // 主题文件写错：报错写明文件和字段，一张图也不生成，退出码与定义有错时相同
  const bad_theme_list = [
    { name: '不是合法的 JSON', text: '{ "color": "#1F4E79"', expect: 'JSON 写法有误' },
    { name: '不是对象', text: '["#1F4E79"]', expect: '应为一个对象' },
    { name: '多写了字段', text: '{ "color": "#1F4E79", "tint": "#DDE4EB" }', expect: 'tint：没有这个字段' },
    { name: '缺 color', text: '{}', expect: 'color：缺少' },
    { name: '色值不对', text: '{ "color": "#1F4E7" }', expect: 'color：取值 "#1F4E7" 不对' },
  ];
  const generator_list = [
    { key: 'gen-figure', script: 'gen-figure.mjs', source: path.join(ASSETS, 'state-form-version.json'), bad: '{ "type": "nosuch" }', args: (file, out) => [file, out] },
    { key: 'gen-layers', script: 'gen-layers.mjs', source: path.join(ASSETS, 'layers-example.json'), bad: '{ "title": "x" }', args: (file, out) => [file, path.join(out, 'page.html')] },
    { key: 'gen-composition', script: 'gen-composition.mjs', source: path.join(ASSETS, 'composition-example.json'), bad: '{ "title": "x" }', args: (file, out) => [file, path.join(out, 'page.html'), '--no-png'] },
    { key: 'gen_gantt', script: 'gen_gantt.mjs', source: path.join(ASSETS, 'schedule-example.json'), bad: '{ "start_month": "2026-13" }', args: (file, out) => [file, path.join(out, 'page.html'), '--no-png'] },
  ];
  const madeIn = (dir) => fs.existsSync(dir) && fs.readdirSync(dir).some((name) => /\.(html|png)$/.test(name));
  for (const generator of generator_list) {
    const case_root = path.join(IN_ROOT, 'theme-bad', generator.key);
    const out_root = path.join(NEW_ROOT, 'theme-bad', generator.key);
    // 定义有错时的退出码
    fs.mkdirSync(path.join(case_root, 'definition'), { recursive: true });
    fs.writeFileSync(path.join(case_root, 'definition', 'bad.json'), generator.bad);
    const definition_run = run(path.join(NEW, generator.script), generator.args(path.join(case_root, 'definition', 'bad.json'), path.join(out_root, 'definition')), NEW_ENV);
    bad_theme_list.forEach((item, index) => {
      const dir = path.join(case_root, `theme-${index + 1}`);
      fs.mkdirSync(dir, { recursive: true });
      const file = path.join(dir, path.basename(generator.source));
      fs.copyFileSync(generator.source, file);
      const theme_file = path.join(dir, 'figure-theme.json');
      fs.writeFileSync(theme_file, item.text);
      const out = path.join(out_root, `theme-${index + 1}`);
      const result = run(path.join(NEW, generator.script), generator.args(file, out), NEW_ENV);
      const output = `${result.stdout}\n${result.stderr}`;
      const line = output.split('\n').find((text) => text.includes(item.expect))?.trim() || lastLine(result);
      check(
        `主题文件${item.name}：${generator.key} 报错写明文件和字段，不生成，退出码与定义有错时相同（${definition_run.status}）`,
        result.status !== 0 && result.status === definition_run.status && output.includes(theme_file) && output.includes(item.expect) && !madeIn(out),
        `退出码 ${result.status}；${line}`,
      );
    });
    // 太浅的主题色：报“需留意”，说明用户给的色值照用、告诉用户由用户定，自己取的换深，照常生成
    const light_dir = path.join(case_root, 'light');
    fs.mkdirSync(light_dir, { recursive: true });
    const light_file = path.join(light_dir, path.basename(generator.source));
    fs.copyFileSync(generator.source, light_file);
    fs.writeFileSync(path.join(light_dir, 'figure-theme.json'), '{ "color": "#EEEEEE" }\n');
    const light_out = path.join(out_root, 'light');
    const light = run(path.join(NEW, generator.script), generator.args(light_file, light_out), NEW_ENV);
    const notice = light.stdout.split('\n').find((text) => text.includes('需留意') && text.includes('对比度只有 1.1:1，低于 3:1')
      && text.includes('色值是用户给的：照用，把这一点告诉用户，建议换深一些的颜色，由用户定') && text.includes('是写图时自己取的：换一个'))?.trim();
    check(`主题色太浅（#EEEEEE）：${generator.key} 报“需留意”，分用户给的与自己取的说怎么办，照常生成`, light.status === 0 && Boolean(notice) && madeIn(light_out), notice || lastLine(light));

    // 把主题文件本身当定义交给生成脚本：报“这是主题文件，不是图的定义”，不打印主题那一行，不写文件，退出码与定义有错时相同
    const given_dir = path.join(case_root, 'given');
    fs.mkdirSync(given_dir, { recursive: true });
    const given_file = path.join(given_dir, 'figure-theme.json');
    fs.writeFileSync(given_file, `{ "color": "${THEME}" }\n`);
    const given_out = path.join(out_root, 'given');
    const given = run(path.join(NEW, generator.script), generator.args(given_file, given_out), NEW_ENV);
    const given_output = `${given.stdout}\n${given.stderr}`;
    check(
      `把主题文件当定义交给 ${generator.key}：报“这是主题文件，不是图的定义”，不打印主题那一行，不写文件，退出码与定义有错时相同（${definition_run.status}）`,
      given.status === definition_run.status && given_output.includes('这是主题文件，不是图的定义') && !given_output.includes('主题色') && !fs.existsSync(given_out),
      `退出码 ${given.status}；${given_output.split('\n').find((text) => text.includes('这是主题文件'))?.trim() || lastLine(given)}`,
    );
  }
}

// ---------- 十三、改动 14：render-figures.mjs 的文件名关键字以“-”开头 ----------

console.log('\n十三、改动 14：以“-”开头的文件名关键字');
{
  // 几个写作者共用一个图目录，各拿“-代号-”当关键字只截自己的图
  const dir = path.join(NEW_ROOT, 'keyword');
  fs.mkdirSync(dir, { recursive: true });
  const source = path.join(NEW_ROOT, 'uml-asset');
  const name_map = { 'seq-s1-publish': 'sequence-version-publish', 'flow-s1-publish': 'activity-version-publish', 'state-s2-form': 'state-form-version' };
  for (const [name, from] of Object.entries(name_map)) fs.copyFileSync(path.join(source, `${from}.html`), path.join(dir, `${name}.html`));
  const shotOf = (result) => result.stdout.split('\n').map((line) => line.match(/^([\w-]+)\.html：/)?.[1]).filter(Boolean).sort().join('、');
  const pngOf = () => fs.readdirSync(dir).filter((name) => name.endsWith('.png')).sort().join('、');
  const clean = () => fs.readdirSync(dir).filter((name) => name.endsWith('.png')).forEach((name) => fs.rmSync(path.join(dir, name)));
  const render = path.join(NEW, 'render-figures.mjs');
  const sheet_dir = path.join(NEW_ROOT, 'keyword-sheet');
  const case_list = [
    { name: '关键字直接写在目录后面：render-figures.mjs <目录> -s1-', args: [dir, '-s1-'], status: 0, shot: 'flow-s1-publish、seq-s1-publish' },
    { name: '照旧在关键字前加 --：render-figures.mjs <目录> -- -s1-', args: [dir, '--', '-s1-'], status: 0, shot: 'flow-s1-publish、seq-s1-publish' },
    { name: '关键字后面接选项：-s2- --allow Foo --per-sheet 5 --sheet <目录>', args: [dir, '-s2-', '--allow', 'Foo', '--per-sheet', '5', '--sheet', sheet_dir], status: 0, shot: 'state-s2-form', sheet: true },
    { name: '选项写在前面：--allow=Foo <目录> -s2-', args: ['--allow=Foo', dir, '-s2-'], status: 0, shot: 'state-s2-form' },
  ];
  for (const item of case_list) {
    clean();
    const result = run(render, item.args, NEW_ENV);
    const ok = result.status === item.status && shotOf(result) === item.shot && pngOf() === item.shot.split('、').map((name) => `${name}.png`).join('、')
      && (!item.sheet || fs.existsSync(path.join(sheet_dir, 'sheet-1.png')));
    check(`文件名关键字：${item.name}，只截 ${item.shot}`, ok, `退出码 ${result.status}，截了 ${shotOf(result) || '无'}；${lastLine(result)}`);
  }
  // 参数写错：退出码 2，打印用法，不抛栈
  const bad_arg_list = [
    ['认不出的选项 --nosuch', [dir, '--nosuch']],
    ['--per-sheet 后面没给值', [dir, '--per-sheet']],
    ['--per-sheet 不是整数（4.5）', [dir, '--per-sheet', '4.5', '--sheet', sheet_dir]],
    ['位置参数多了一个', [dir, '-s1-', 'extra']],
  ];
  for (const [name, args] of bad_arg_list) {
    const result = run(render, args, NEW_ENV);
    check(`参数写错（${name}）：退出码 2，打印用法，不抛栈`, result.status === 2 && result.stderr.includes('用法：') && !result.stderr.includes('    at '), `退出码 ${result.status}；${lastLine(result)}`);
  }
  // 旧脚本把“-s1-”当成选项，抛栈退出
  clean();
  const old = run(path.join(OLD.figure, 'render-figures.mjs'), [dir, '-s1-'], OLD_ENV);
  const ok = check('旧脚本不认“-s1-”：退出码不为 0，一张也不截', old.status !== 0 && !pngOf(), `退出码 ${old.status}`);
  if (ok) expectDiff(14, 'render-figures.mjs 认以“-”开头的文件名关键字（只有“--”开头的才是选项），关键字前加 -- 照样认；参数写错时退出码 2、打印用法，旧脚本抛栈、退出码 1；--per-sheet 只认 4、5、6，旧脚本 4.5 也放过');
}

// ---------- 汇总 ----------

const fail_list = result_list.filter(({ ok }) => !ok);
console.log('\n与旧脚本的差别，按改动归类：');
for (const change of [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]) {
  for (const { what } of diff_list.filter((item) => item.change === change)) console.log(`  改动 ${change}：${what}`);
}
console.log(`样例：${Object.keys(CHANGED_SAMPLE_MAP).length} 个 UML 样例照规定改过内容，查的是能生成、自检没有问题：${Object.keys(CHANGED_SAMPLE_MAP).join('、')}`);
console.log(`PNG（逐字节比）：${png_stat.bytes} 张逐字节相同，${png_stat.differ} 张字节不同${png_size_only ? '（用了 --png-size-only，字节不同的只比了尺寸）' : ''}`);
console.log(`对照图 sheet-N.png（只比尺寸，不比字节）：${png_stat.sheet} 张`);
console.log(`共 ${result_list.length} 项，通过 ${result_list.length - fail_list.length} 项，不通过 ${fail_list.length} 项`);
for (const { name, note } of fail_list) console.log(`  不通过：${name}${note ? `：${note}` : ''}`);
if (keep) console.log(`输出留在 ${WORK}`);
else fs.rmSync(WORK, { recursive: true, force: true });
process.exit(fail_list.length ? 1 : 0);
