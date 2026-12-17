/**
 * 活动图、状态图、概念数据关系图、组件图、用例图、部署图：检查定义、量节点、交给网格引擎排版，再画成 HTML。
 *
 * 六种图共用一套写法：nodes 写节点与所在的行列（从 1 起），edges 写连线的两端、标签与线型；
 * 组件图另有 groups（分组框，可套一层），活动图另有 lanes（按列分泳道），
 * 用例图另有 boundary（系统边界的名称，边界圈住全部用例），部署图另有 groups（运行节点的框与外部边界）。
 */
import { checkArray, checkEnum, checkId, checkKeys, checkPositiveInt, checkStereotypeNotChinese, checkString, isPlainObject } from './definition-check.mjs';
import { BLACK_INK, CYLINDER_CAP, HEAD_SIZE, NAME_LINE, NAME_SIZE, TEXT_LINE, TEXT_SIZE, cylinderHtml, escapeHtml, hLine, lineEnd, polyline, px, textLines, vLine } from './html-kit.mjs';
import { layoutGrid } from './grid-engine.mjs';
import { blockWidth, lineCharCount, splitLines, textWidth } from './text-metrics.mjs';

export const GRID_TYPE_LIST = ['activity', 'state', 'class', 'component', 'usecase', 'deployment'];

const SIDE_LIST = ['top', 'right', 'bottom', 'left'];
const OPPOSITE_SIDE = { top: 'bottom', bottom: 'top', left: 'right', right: 'left' };
const LOOP_NEXT_SIDE = { right: 'top', top: 'left', left: 'bottom', bottom: 'right' };
const LOOP_PREV_SIDE = { top: 'right', left: 'top', bottom: 'left', right: 'bottom' };

/** 各种图的节点种类，第一个是缺省值 */
const NODE_KIND_MAP = {
  activity: ['action', 'initial', 'final', 'decision'],
  state: ['state', 'initial', 'final', 'choice'],
  class: ['class'],
  component: ['component', 'actor', 'database', 'external'],
  usecase: ['usecase', 'actor'],
  deployment: ['component', 'artifact', 'database', 'node'],
};

/**
 * 各种图的排版参数：通道缺省宽高、标签放哪一段、是否偏向自上而下、关系图两端留白；
 * 另有两条硬规矩（见 grid-engine.mjs 文件头）：连接点按两端与箭头宽度排、排不下报错（strict_ports），用例图、部署图开；
 * 线和标签不进与两端都无关的框（frame_block），用例图、部署图、组件图开。
 */
const LAYOUT_OPTION_MAP = {
  activity: { gap_x: 36, gap_y: 30, label_rule: 'first', flow: true },
  state: { gap_x: 60, gap_y: 46, label_rule: 'longest' },
  class: { gap_x: 72, gap_y: 56, label_rule: 'longest', stub_gap: 30 },
  component: { gap_x: 48, gap_y: 40, label_rule: 'longest', frame_block: true },
  usecase: { gap_x: 48, gap_y: 30, label_rule: 'longest', strict_ports: true, frame_block: true },
  deployment: { gap_x: 48, gap_y: 40, label_rule: 'longest', strict_ports: true, frame_block: true },
};

/**
 * 两端写明符号的图：每条线的第一段写上两端的节点（data-from、data-to）、两端的符号（data-start、data-end，取静态 SVG 的
 * marker 名，没有符号写 none）和符号尖端的坐标（data-tip-start、data-tip-end）；符号的每一笔带 data-head-of（连线:start 或 :end），
 * 标签带 data-label-of，框的标题带 data-title-of。压平脚本照这些写线端，自检照这些查线端、箭头与框。
 */
const DECLARED_TYPE_SET = new Set(['usecase', 'deployment']);
const MARKER_OF = { filled: 'filled-triangle', open: 'open-arrow', hollow: 'hollow-triangle', 'diamond-filled': 'filled-diamond', 'diamond-hollow': 'hollow-diamond' };

/** 建议上限：一张图的节点数与活动图菱形数（用例图的用例数是硬上限，见 USECASE_LIMIT） */
const NODE_LIMIT_MAP = { activity: 18, state: 14, class: 12, component: 16, deployment: 16 };
const ACTIVITY_DIAMOND_LIMIT = 5;
const MAX_LINE_CHARS = 12;

/** 用例图：一张图的用例数上限（超出报错、拆图），用例名每行的字数 */
const USECASE_LIMIT = 12;
const USECASE_LINE_CHARS = 9;

/** 用例图的关系：线型、两端符号与线上的关键字（三角与箭头在 to 一端） */
const USECASE_RELATION_MAP = {
  association: { dashed: false, head_start: null, head_end: null },
  include: { dashed: true, head_start: null, head_end: 'open', label: '«include»' },
  extend: { dashed: true, head_start: null, head_end: 'open', label: '«extend»' },
  generalization: { dashed: false, head_start: null, head_end: 'hollow' },
};

/** 部署图运行节点的构造型：设备、执行环境（UML 的关键字 executionEnvironment）。旧写法 execution environment 照样认，画出来一样 */
const RUNTIME_STEREOTYPE_LIST = ['device', 'executionEnvironment'];
const RUNTIME_STEREOTYPE_ALIAS = { 'execution environment': 'executionEnvironment' };

/**
 * 运行节点的构造型，旧写法换成 UML 的关键字。
 * @param {string} value 定义里写的构造型
 * @returns {string} 关键字
 */
function runtimeStereotype(value) {
  return Object.hasOwn(RUNTIME_STEREOTYPE_ALIAS, value) ? RUNTIME_STEREOTYPE_ALIAS[value] : value;
}

/**
 * 检查运行节点（框或 kind 为 node 的节点）的构造型：必填，device 或 executionEnvironment，也认旧写法。
 * @param {object} object 运行节点的定义
 * @param {string} path 路径
 * @param {object} issue 问题清单
 * @returns {boolean} 合格时为 true
 */
function checkRuntimeStereotype(object, path, issue) {
  if (Object.hasOwn(RUNTIME_STEREOTYPE_ALIAS, object.stereotype)) return true;
  return checkEnum(object, 'stereotype', path, RUNTIME_STEREOTYPE_LIST, issue, true);
}

/** 用例图参与者的构造型：外部系统、外部设备；人不写 */
const ACTOR_STEREOTYPE_LIST = ['system', 'device'];

/**
 * 参与者的人形（相对人形左上角的像素）：头是圆，脖子到胯是身体，手臂一横，两腿从胯斜下。
 * 人形上下各留出与名字等高的空白，节点框的中心就是人形的中心，连线围着人形排开。
 */
const ACTOR_FIGURE = { width: 34, height: 66, head: 20, arm_y: 29, hip_y: 44, hand_x: 17, foot_x: 14 };
/** 人形与名字的间距、连线端点离人形的距离、人形一侧连接点离两端的距离 */
const ACTOR_TEXT_GAP = 4;
const ACTOR_LINE_GAP = 6;
const ACTOR_PORT_MARGIN = 6;

/** 用例椭圆的最小尺寸与文字四周的留白（文字外接矩形加留白后的四角落在椭圆上） */
const USECASE_MIN_WIDTH = 120;
const USECASE_MIN_HEIGHT = 48;
const USECASE_PAD_X = 8;
const USECASE_PAD_Y = 6;

/** 概念数据关系图的关系：线型与两端符号（菱形在 from 一端，三角与箭头在 to 一端） */
const RELATION_MAP = {
  association: { dashed: false, head_start: null, head_end: null },
  directed: { dashed: false, head_start: null, head_end: 'open' },
  composition: { dashed: false, head_start: 'diamond-filled', head_end: null },
  aggregation: { dashed: false, head_start: 'diamond-hollow', head_end: null },
  generalization: { dashed: false, head_start: null, head_end: 'hollow' },
  dependency: { dashed: true, head_start: null, head_end: 'open' },
};

/**
 * 检查六种网格图的定义。
 * @param {object} definition 定义
 * @param {object} issue 问题清单
 * @returns {void}
 */
export function checkGridFigure(definition, issue) {
  const type = definition.type;
  const top_key_list = [
    'type', 'title', 'nodes', 'edges',
    ...(type === 'component' || type === 'deployment' ? ['groups'] : []),
    ...(type === 'activity' ? ['lanes'] : []),
    ...(type === 'usecase' ? ['boundary'] : []),
  ];
  checkKeys(definition, '', top_key_list, issue);
  if (type === 'usecase') checkString(definition, 'boundary', '', issue, { required: true });
  if (!checkArray(definition, 'nodes', '', issue)) return;
  const edge_list = checkArray(definition, 'edges', '', issue, false) && definition.edges ? definition.edges : [];
  const id_set = new Set();
  const cell_map = new Map();
  definition.nodes.forEach((node, index) => checkNode(type, node, `nodes[${index}]`, id_set, cell_map, issue));
  const node_id_set = new Set(id_set);
  // 部署图的连线写了框的 id 时，报错说明接到框里的节点上
  const frame_id_set = new Set(type === 'deployment' && Array.isArray(definition.groups) ? definition.groups.filter(isPlainObject).map((group) => group.id) : []);
  edge_list.forEach((edge, index) => checkEdge(type, edge, `edges[${index}]`, node_id_set, issue, frame_id_set));
  if (type === 'component' && definition.groups !== undefined && checkArray(definition, 'groups', '', issue, false)) checkGroups(definition, id_set, issue);
  if (type === 'deployment' && (definition.groups === undefined || checkArray(definition, 'groups', '', issue, false))) checkDeploymentGroups(definition, id_set, issue);
  if (type === 'activity' && definition.lanes !== undefined && checkArray(definition, 'lanes', '', issue, false)) checkLanes(definition, issue);
  if (type === 'activity' && !issue.error_list.length) checkActivityDiamonds(definition, issue);
  if (type === 'usecase' && !issue.error_list.length) checkUsecase(definition, issue);
  const node_count = definition.nodes.length;
  if (node_count > NODE_LIMIT_MAP[type]) issue.warn('nodes', `节点 ${node_count} 个，超过建议的 ${NODE_LIMIT_MAP[type]} 个，宜拆图`);
}

/**
 * 检查用例图：用例数不超过上限；参与者都在系统边界外（边界圈住全部用例所占的行列）；
 * 关联连接参与者与用例，包含、扩展只在用例之间，泛化在参与者之间或用例之间；连线不连回自己。
 * @param {object} definition 用例图定义（字段已查过）
 * @param {object} issue 问题清单
 * @returns {void}
 */
function checkUsecase(definition, issue) {
  const kind_map = new Map(definition.nodes.map((node) => [node.id, node.kind || 'usecase']));
  const usecase_list = definition.nodes.filter((node) => kind_map.get(node.id) === 'usecase');
  if (!usecase_list.length) {
    issue.error('nodes', '没有用例：用例图里至少要有一个用例（kind 为 usecase 或不写）');
    return;
  }
  if (usecase_list.length > USECASE_LIMIT) issue.error('nodes', `用例 ${usecase_list.length} 个，超过 ${USECASE_LIMIT} 个：拆成几张图，每张 ${USECASE_LIMIT} 个以内`);
  const range = {
    r1: Math.min(...usecase_list.map((node) => node.row)),
    r2: Math.max(...usecase_list.map((node) => node.row)),
    c1: Math.min(...usecase_list.map((node) => node.col)),
    c2: Math.max(...usecase_list.map((node) => node.col)),
  };
  definition.nodes.forEach((node, index) => {
    if (kind_map.get(node.id) !== 'actor') return;
    if (node.row >= range.r1 && node.row <= range.r2 && node.col >= range.c1 && node.col <= range.c2) {
      issue.error(`nodes[${index}]`, `参与者“${node.id}”在系统边界的范围里（边界圈住全部用例：第 ${range.r1}～${range.r2} 行、第 ${range.c1}～${range.c2} 列）：把它移到这个范围以外的行或列`);
    }
  });
  const name_map = { actor: '参与者', usecase: '用例' };
  (definition.edges || []).forEach((edge, index) => {
    const path = `edges[${index}]`;
    const rel = edge.rel || 'association';
    const [from_kind, to_kind] = [kind_map.get(edge.from), kind_map.get(edge.to)];
    if (edge.from === edge.to) issue.error(path, '连线的两端是同一个节点：用例图里没有连回自己的关系');
    else if (rel === 'association' && from_kind === to_kind) {
      issue.error(path, `关联连接参与者与用例，这里两端都是${name_map[from_kind]}：参与者之间、用例之间的关系写 rel（generalization、include、extend）`);
    } else if ((rel === 'include' || rel === 'extend') && (from_kind !== 'usecase' || to_kind !== 'usecase')) {
      issue.error(path, `${rel} 只用在用例之间：参与者与用例之间是关联，不写 rel`);
    } else if (rel === 'generalization' && from_kind !== to_kind) {
      issue.error(path, '泛化只用在参与者之间或用例之间，from 是子、to 是父');
    }
  });
}

/**
 * 检查活动图菱形（判定/合并节点）结构合理性，拦截冗余合并菱形与 3 个以上菱形连串。
 * 本绘图引擎的活动图不含并发 Fork/Join 栏，多条互斥分支或循环回边直连动作节点或终态均无语义歧义。
 * @param {object} definition 活动图定义
 * @param {object} issue 问题清单
 * @returns {void}
 */
function checkActivityDiamonds(definition, issue) {
  const node_map = new Map(definition.nodes.map((node) => [node.id, node]));
  const in_map = new Map(definition.nodes.map((node) => [node.id, []]));
  const out_map = new Map(definition.nodes.map((node) => [node.id, []]));
  for (const edge of definition.edges || []) {
    if (in_map.has(edge.to)) in_map.get(edge.to).push(edge);
    if (out_map.has(edge.from)) out_map.get(edge.from).push(edge);
  }
  const kindOf = (id) => node_map.get(id)?.kind || 'action';
  const isDiamond = (id) => kindOf(id) === 'decision';
  const isPureMerge = (id) => isDiamond(id) && in_map.get(id).length >= 2 && out_map.get(id).length === 1;

  const diamond_list = definition.nodes.filter((node) => node.kind === 'decision');
  for (const node of diamond_list) {
    const id = node.id;
    const in_count = in_map.get(id).length;
    const out_count = out_map.get(id).length;
    if (in_count <= 1 && out_count <= 1) {
      issue.error(`nodes(${id})`, `菱形“${id}”仅有 ${in_count} 入 ${out_count} 出，既非判定也非汇合，请删除或补全分支`);
      continue;
    }
    if (in_count + out_count > 4) {
      issue.warn(`nodes(${id})`, `菱形“${id}”共接 ${in_count + out_count} 条连线（超过四顶点上限），建议改直连动作框或调整汇合结构`);
    }
    if (!isPureMerge(id)) continue;
    const target_id = out_map.get(id)[0].to;
    const target_kind = kindOf(target_id);
    if (isPureMerge(target_id)) {
      issue.error(`nodes(${id})`, `禁止合并菱形级联（“${id}” → “${target_id}”）：请合并为单个汇合点或直接连入目标动作/终态`);
    } else if (target_kind === 'final') {
      issue.error(`nodes(${id})`, `禁止在终态前设置冗余合并菱形（“${id}” → “${target_id}”）：各分支应直接连入终态或分设独立终态`);
    } else if (target_kind === 'action') {
      if (in_count === 2) {
        issue.error(`nodes(${id})`, `2 条分支或循环回边汇入动作“${target_id}”时禁止前置纯合并菱形“${id}”：请直接从不同侧连入动作节点`);
      } else {
        issue.warn(`nodes(${id})`, `纯合并菱形“${id}”向动作“${target_id}”汇入 ${in_count} 条分支：若动作框可直接接入且走线清晰，建议去掉该合并菱形`);
      }
    } else if (isDiamond(target_id)) {
      const combined_edges = (in_count + in_map.get(target_id).length - 1) + (out_count - 1 + out_map.get(target_id).length);
      if (combined_edges <= 4) {
        issue.error(`nodes(${id})`, `合并菱形“${id}”紧接菱形“${target_id}”且合计仅 ${combined_edges} 条边（≤4）：请按 UML 2.5 合二为一为单个复合菱形`);
      } else {
        issue.warn(`nodes(${id})`, `合并菱形“${id}”紧接菱形“${target_id}”（合计 ${combined_edges} 条边）：建议将循环判定前置或归并分支以减少菱形相邻`);
      }
    }
  }

  const reported_chain = new Set();
  for (const edge1 of definition.edges || []) {
    const u = edge1.from;
    const v = edge1.to;
    if (!isDiamond(u) || !isDiamond(v) || u === v) continue;
    for (const edge2 of out_map.get(v) || []) {
      const w = edge2.to;
      if (!isDiamond(w) || w === u || w === v) continue;
      const key = `${u}->${v}->${w}`;
      if (reported_chain.has(key)) continue;
      reported_chain.add(key);
      issue.error('edges', `禁止 3 个及以上菱形连续串连（“${u}” → “${v}” → “${w}”）：请消除中间合并菱形或归并细碎条件分支`);
    }
  }

  if (diamond_list.length > ACTIVITY_DIAMOND_LIMIT) {
    issue.warn('nodes', `活动图含 ${diamond_list.length} 个菱形，超过建议上限 ${ACTIVITY_DIAMOND_LIMIT} 个：请清理冗余汇合菱形或归并过碎前置判定`);
  }
}

/**
 * 检查一个节点。
 * @param {string} type 图的种类
 * @param {object} node 节点
 * @param {string} path 路径
 * @param {Set<string>} id_set 已用标识
 * @param {Map<string, string>} cell_map 已占的格子
 * @param {object} issue 问题清单
 * @returns {void}
 */
function checkNode(type, node, path, id_set, cell_map, issue) {
  if (!isPlainObject(node)) return issue.error(path, '应为对象');
  const kind_list = NODE_KIND_MAP[type];
  const kind_ok = checkEnum(node, 'kind', path, kind_list, issue);
  checkId(node, path, id_set, issue);
  const row_ok = checkPositiveInt(node, 'row', path, issue);
  const col_ok = checkPositiveInt(node, 'col', path, issue);
  if (row_ok && col_ok) {
    const cell = `${node.row},${node.col}`;
    if (cell_map.has(cell)) issue.error(path, `第 ${node.row} 行第 ${node.col} 列已有节点“${cell_map.get(cell)}”，一格只放一个节点`);
    else cell_map.set(cell, node.id);
  }
  // 种类写错时其余字段无从核对
  if (!kind_ok) return;
  const kind = node.kind || kind_list[0];
  const text_kind = !['initial', 'final', 'decision', 'choice'].includes(kind);
  // 部署图的运行节点只用两种构造型；部件、制品的构造型由脚本按种类加
  const runtime_node = type === 'deployment' && kind === 'node';
  const key_list = ['id', 'kind', 'row', 'col'];
  if (text_kind) key_list.push('text');
  if (kind === 'state') key_list.push('activity');
  if (kind === 'class') key_list.push('attributes', 'stereotype');
  if (type !== 'deployment' && (kind === 'component' || kind === 'external')) key_list.push('stereotype');
  if ((type === 'usecase' && kind === 'actor') || runtime_node) key_list.push('stereotype');
  checkKeys(node, path, key_list, issue);
  const line_chars = type === 'usecase' && kind === 'usecase' ? USECASE_LINE_CHARS : MAX_LINE_CHARS;
  if (text_kind && checkString(node, 'text', path, issue, { required: true })) warnLongLines(node.text, `${path}.text`, issue, line_chars);
  if (kind === 'state' && checkString(node, 'activity', path, issue)) warnLongLines(node.activity || '', `${path}.activity`, issue);
  if (runtime_node) {
    checkRuntimeStereotype(node, path, issue);
    return;
  }
  if (type === 'usecase' && kind === 'actor') {
    checkEnum(node, 'stereotype', path, ACTOR_STEREOTYPE_LIST, issue);
    return;
  }
  if (node.stereotype !== undefined && checkString(node, 'stereotype', path, issue) && /[«»<>]/.test(node.stereotype)) {
    issue.error(`${path}.stereotype`, '只写构造型名称，不写书名号或尖括号，脚本会加 «»');
  }
  checkStereotypeNotChinese(node, path, issue);
  if (kind === 'class' && node.attributes !== undefined && checkArray(node, 'attributes', path, issue, false)) {
    node.attributes.forEach((item, index) => {
      if (typeof item !== 'string' || !item.trim()) issue.error(`${path}.attributes[${index}]`, '应为非空字符串，一项一行');
      else if (item.includes('\n')) issue.error(`${path}.attributes[${index}]`, '一项只写一行，不用换行符');
    });
  }
}

/**
 * 检查一条连线。
 * @param {string} type 图的种类
 * @param {object} edge 连线
 * @param {string} path 路径
 * @param {Set<string>} node_id_set 节点标识
 * @param {object} issue 问题清单
 * @param {Set<string>} [frame_id_set] 部署图的框（运行节点、外部边界）的标识，连线写了它们时另作说明
 * @returns {void}
 */
function checkEdge(type, edge, path, node_id_set, issue, frame_id_set = new Set()) {
  if (!isPlainObject(edge)) return issue.error(path, '应为对象');
  // 用例图的连线不写标签：包含、扩展的关键字由 rel 定
  const key_list = type === 'usecase' ? ['from', 'to', 'from_side', 'to_side', 'label_seg'] : ['from', 'to', 'label', 'from_side', 'to_side', 'label_seg'];
  if (type === 'class') key_list.push('rel', 'from_mult', 'to_mult');
  if (type === 'component' || type === 'deployment') key_list.push('line', 'arrow');
  if (type === 'usecase') key_list.push('rel');
  checkKeys(edge, path, key_list, issue);
  for (const key of ['from', 'to']) {
    if (!checkString(edge, key, path, issue, { required: true }) || node_id_set.has(edge[key])) continue;
    if (frame_id_set.has(edge[key])) issue.error(`${path}.${key}`, `“${edge[key]}”是框：连线接到框里的部件、制品、数据存储或没有部件的运行节点上，不接框`);
    else issue.error(`${path}.${key}`, `没有节点“${edge[key]}”`);
  }
  if (checkString(edge, 'label', path, issue)) warnLongLines(edge.label || '', `${path}.label`, issue);
  checkEnum(edge, 'from_side', path, SIDE_LIST, issue);
  checkEnum(edge, 'to_side', path, SIDE_LIST, issue);
  checkPositiveInt(edge, 'label_seg', path, issue, false);
  if (edge.from === edge.to && edge.from_side && edge.to_side && (edge.from_side === edge.to_side || OPPOSITE_SIDE[edge.from_side] === edge.to_side)) {
    issue.error(path, '自连线的 from_side 与 to_side 要是相邻的两侧（如 right 与 top）');
  }
  if (type === 'class') {
    checkEnum(edge, 'rel', path, Object.keys(RELATION_MAP), issue);
    checkString(edge, 'from_mult', path, issue);
    checkString(edge, 'to_mult', path, issue);
  }
  if (type === 'component' || type === 'deployment') {
    checkEnum(edge, 'line', path, ['solid', 'dashed'], issue);
    checkEnum(edge, 'arrow', path, ['end', 'start', 'both', 'none'], issue);
  }
  if (type === 'usecase') checkEnum(edge, 'rel', path, Object.keys(USECASE_RELATION_MAP), issue);
}

/**
 * 检查组件图的分组：成员存在、各归一处、最多套一层；框的范围里不能有非成员节点，分组之间不能交叠。
 * @param {object} definition 定义
 * @param {Set<string>} id_set 节点标识（分组标识也加进来，二者不能重名）
 * @param {object} issue 问题清单
 * @returns {void}
 */
function checkGroups(definition, id_set, issue) {
  const node_map = new Map(definition.nodes.map((node) => [node.id, node]));
  const group_map = new Map();
  definition.groups.forEach((group, index) => {
    const path = `groups[${index}]`;
    if (!isPlainObject(group)) return issue.error(path, '应为对象');
    checkKeys(group, path, ['id', 'title', 'stereotype', 'members'], issue);
    if (checkId(group, path, id_set, issue)) group_map.set(group.id, group);
    checkString(group, 'title', path, issue, { required: true });
    if (group.stereotype !== undefined && checkString(group, 'stereotype', path, issue) && /[«»<>]/.test(group.stereotype)) {
      issue.error(`${path}.stereotype`, '只写构造型名称，不写书名号或尖括号，脚本会加 «»');
    }
    checkStereotypeNotChinese(group, path, issue);
    checkArray(group, 'members', path, issue);
  });
  if (issue.error_list.length) return;
  const owner_map = groupOwners(definition, node_map, group_map, issue);
  if (issue.error_list.length) return;
  const depthOf = (id) => (owner_map.has(id) ? 1 + depthOf(owner_map.get(id)) : 0);
  const shape = groupShape(definition, node_map, group_map, owner_map);
  for (const [index, group] of definition.groups.entries()) {
    if (depthOf(group.id) > 1) issue.error(`groups[${index}]`, '分组最多套一层（分组里的分组不能再含分组）');
    checkGroupRange(definition, index, group, shape, issue);
  }
}

/**
 * 分组的成员归属：成员要存在、不含自己、只归一个分组；分组之间不能互相包含成环。
 * @param {object} definition 定义
 * @param {Map<string, object>} node_map 节点
 * @param {Map<string, object>} group_map 分组
 * @param {object} issue 问题清单
 * @returns {Map<string, string>} 成员 → 所在分组
 */
function groupOwners(definition, node_map, group_map, issue) {
  const owner_map = new Map();
  for (const [index, group] of definition.groups.entries()) {
    for (const member of group.members) {
      if (!node_map.has(member) && !group_map.has(member)) issue.error(`groups[${index}].members`, `没有节点或分组“${member}”`);
      else if (member === group.id) issue.error(`groups[${index}].members`, '分组不能包含自己');
      else if (owner_map.has(member)) issue.error(`groups[${index}].members`, `“${member}”已属于分组“${owner_map.get(member)}”，一个成员只归一个分组`);
      else owner_map.set(member, group.id);
    }
  }
  // 沿“所在分组”往外走，回到出发的分组就是成环；每个环只报一次，报在环上最先写的那个分组
  const reported = new Set();
  for (const [index, group] of definition.groups.entries()) {
    const chain = [group.id];
    for (let owner = owner_map.get(group.id); owner && !chain.includes(owner); owner = owner_map.get(owner)) chain.push(owner);
    if (owner_map.get(chain[chain.length - 1]) !== group.id || chain.some((id) => reported.has(id))) continue;
    chain.forEach((id) => reported.add(id));
    // chain 里每一个都在下一个里面；从出发的分组起倒着读，就是一个包含下一个的次序
    const order = [group.id, ...chain.slice(1).reverse()];
    const step_list = order.map((id, step) => `“${id}”包含“${order[(step + 1) % order.length]}”`);
    issue.error(`groups[${index}].members`, `分组互相包含，成了环：${step_list.join('，')}：一个分组不能直接或间接包含自己`);
  }
  return owner_map;
}

/**
 * 分组框的行列范围与包含关系。
 * @param {object} definition 定义
 * @param {Map<string, object>} node_map 节点
 * @param {Map<string, object>} group_map 分组
 * @param {Map<string, string>} owner_map 成员 → 所在分组
 * @returns {{ rangeOf: Function, inside: Function }} 求范围、判断是否在某分组里（含间接）
 */
function groupShape(definition, node_map, group_map, owner_map) {
  const range_map = new Map();
  const rangeOf = (id) => {
    if (node_map.has(id)) return { r1: node_map.get(id).row, r2: node_map.get(id).row, c1: node_map.get(id).col, c2: node_map.get(id).col };
    if (!range_map.has(id)) {
      const list = group_map.get(id).members.map(rangeOf);
      range_map.set(id, { r1: Math.min(...list.map((item) => item.r1)), r2: Math.max(...list.map((item) => item.r2)), c1: Math.min(...list.map((item) => item.c1)), c2: Math.max(...list.map((item) => item.c2)) });
    }
    return range_map.get(id);
  };
  const inside = (id, group_id) => owner_map.get(id) === group_id || (owner_map.has(id) && inside(owner_map.get(id), group_id));
  return { rangeOf, inside };
}

/**
 * 一个分组框的范围：里面不能有不属于它的节点，也不能与不相干的分组交叠。
 * @param {object} definition 定义
 * @param {number} index 分组的序号
 * @param {object} group 分组
 * @param {{ rangeOf: Function, inside: Function }} shape 范围与包含关系
 * @param {object} issue 问题清单
 * @returns {void}
 */
function checkGroupRange(definition, index, group, shape, issue) {
  const { rangeOf, inside } = shape;
  const range = rangeOf(group.id);
  for (const node of definition.nodes) {
    if (node.row >= range.r1 && node.row <= range.r2 && node.col >= range.c1 && node.col <= range.c2 && !inside(node.id, group.id)) {
      issue.error(`groups[${index}]`, `框的范围（第 ${range.r1}～${range.r2} 行、第 ${range.c1}～${range.c2} 列）里有不属于它的节点“${node.id}”：把它移出范围，或加进 members`);
    }
  }
  for (const [other_index, other] of definition.groups.entries()) {
    if (other_index <= index || inside(other.id, group.id) || inside(group.id, other.id)) continue;
    const b = rangeOf(other.id);
    if (range.r1 <= b.r2 && b.r1 <= range.r2 && range.c1 <= b.c2 && b.c1 <= range.c2) issue.error(`groups[${index}]`, `与分组“${other.id}”的范围交叠：不相干的分组要放在不重叠的行列里`);
  }
}

/**
 * 检查部署图的框：运行节点（kind 为 node，实线框，构造型 device 或 executionEnvironment）与外部边界（kind 为 external，虚线框）。
 * - 部件、制品、数据存储都放在运行节点里；没有部件的运行节点（节点种类 node）可以放在运行节点里，也可以单独放；
 * - 两个运行节点相套时，只能是设备里放执行环境（带框的与没有部件的运行节点都查），所以最多套两层；
 * - 外部边界只圈运行节点，在最外层，不再套外部边界；外部边界里放什么运行节点不受上一条限制；
 * - 框的范围里不能有不属于它的节点，不相干的框不交叠。
 * 没有 groups 时只查部件是否都在运行节点里。
 * @param {object} definition 部署图定义
 * @param {Set<string>} id_set 节点标识（框的标识也加进来，二者不能重名）
 * @param {object} issue 问题清单
 * @returns {void}
 */
function checkDeploymentGroups(definition, id_set, issue) {
  const group_list = definition.groups || [];
  const node_map = new Map(definition.nodes.map((node) => [node.id, node]));
  const group_map = new Map();
  group_list.forEach((group, index) => {
    const path = `groups[${index}]`;
    if (!isPlainObject(group)) return issue.error(path, '应为对象');
    checkKeys(group, path, ['id', 'kind', 'title', 'stereotype', 'members'], issue);
    if (checkId(group, path, id_set, issue)) group_map.set(group.id, group);
    const kind_ok = checkEnum(group, 'kind', path, ['node', 'external'], issue);
    checkString(group, 'title', path, issue, { required: true });
    if (kind_ok && (group.kind || 'node') === 'node') checkRuntimeStereotype(group, path, issue);
    else if (kind_ok && group.stereotype !== undefined) issue.error(`${path}.stereotype`, '外部边界不写构造型');
    checkArray(group, 'members', path, issue);
  });
  if (issue.error_list.length) return;
  const owner_map = groupOwners({ groups: group_list }, node_map, group_map, issue);
  if (issue.error_list.length) return;
  const external = (id) => group_map.has(id) && group_map.get(id).kind === 'external';
  // 运行节点：带框的（groups 里 kind 为 node）与没有部件的（nodes 里 kind 为 node）；各自的构造型与写在哪个字段
  const group_index = new Map(group_list.map((group, index) => [group.id, index]));
  const node_index = new Map(definition.nodes.map((node, index) => [node.id, index]));
  // stereotype 是定义里写的，报错照它写；kind 是换成关键字后的，相套的规矩照它查
  const runtimeOf = (id) => {
    const entry = (stereotype, field) => ({ stereotype, kind: runtimeStereotype(stereotype), field });
    if (group_map.has(id)) return external(id) ? null : entry(group_map.get(id).stereotype, `groups[${group_index.get(id)}].stereotype`);
    const node = node_map.get(id);
    return node.kind === 'node' ? entry(node.stereotype, `nodes[${node_index.get(id)}].stereotype`) : null;
  };
  const shape = groupShape({ groups: group_list }, node_map, group_map, owner_map);
  group_list.forEach((group, index) => {
    const path = `groups[${index}]`;
    if (external(group.id) && owner_map.has(group.id)) issue.error(path, `外部边界放在最外层，不放进“${owner_map.get(group.id)}”`);
    // 两个运行节点相套：只能是设备里放执行环境
    const outer = runtimeOf(group.id);
    for (const member of outer ? group.members : []) {
      const inner = runtimeOf(member);
      if (!inner || (outer.kind === 'device' && inner.kind === 'executionEnvironment')) continue;
      issue.error(
        `${path}.members`,
        `“${group.id}”（${outer.field} 为 ${outer.stereotype}）里放了运行节点“${member}”（${inner.field} 为 ${inner.stereotype}）：两个运行节点相套时只能是设备（device）里放执行环境（executionEnvironment）；把“${member}”移出“${group.id}”，或改正其中一个的构造型`,
      );
    }
    checkGroupRange({ ...definition, groups: group_list }, index, group, shape, issue);
  });
  definition.nodes.forEach((node, index) => {
    const owner = owner_map.get(node.id);
    if (node.kind === 'node') {
      // 没有部件的运行节点放在哪里都行，相套的规矩在上面按框查过
    } else if (owner && external(owner)) {
      issue.error(`nodes[${index}]`, `“${node.id}”直接放在外部边界里：外部边界只圈运行节点，部件、制品、数据存储写进某个运行节点（groups 里 kind 为 node 的框）的 members`);
    } else if (!owner) {
      issue.error(`nodes[${index}]`, `“${node.id}”不在运行节点里：部件、制品、数据存储都写进某个运行节点（groups 里 kind 为 node 的框）的 members`);
    }
  });
}

/**
 * 检查活动图的泳道：各泳道按顺序占若干列，合起来要盖住全部节点所在的列。
 * @param {object} definition 定义
 * @param {object} issue 问题清单
 * @returns {void}
 */
function checkLanes(definition, issue) {
  let total = 0;
  definition.lanes.forEach((lane, index) => {
    const path = `lanes[${index}]`;
    if (!isPlainObject(lane)) return issue.error(path, '应为对象');
    checkKeys(lane, path, ['name', 'cols'], issue);
    checkString(lane, 'name', path, issue, { required: true });
    if (checkPositiveInt(lane, 'cols', path, issue, false)) total += lane.cols || 1;
  });
  const max_col = Math.max(0, ...definition.nodes.map((node) => node.col).filter(Number.isInteger));
  if (definition.lanes.length && max_col > total) issue.error('lanes', `泳道一共占 ${total} 列，但有节点在第 ${max_col} 列：加大某条泳道的 cols，或把节点移进来`);
}

/**
 * 每行字数超过建议值时提示。
 * @param {string} text 文字
 * @param {string} path 路径
 * @param {object} issue 问题清单
 * @param {number} [limit] 每行的字数上限
 * @returns {void}
 */
function warnLongLines(text, path, issue, limit = MAX_LINE_CHARS) {
  for (const line of splitLines(text)) {
    if (lineCharCount(line) > limit) issue.warn(path, `“${line}”超过 ${limit} 个字，用 \\n 按词换行`);
  }
}

/**
 * 文字行的总高度。
 * @param {Array<{ size?: number }>} line_list 各行
 * @returns {number} 像素
 */
function linesHeight(line_list) {
  return line_list.reduce((sum, line) => sum + (line.size === NAME_SIZE ? NAME_LINE : TEXT_LINE), 0);
}

/**
 * 文字行里最宽一行的宽度。
 * @param {Array<{ text: string, size?: number, bold?: boolean }>} line_list 各行
 * @returns {number} 像素
 */
function linesWidth(line_list) {
  return Math.max(0, ...line_list.map((line) => textWidth(line.text, line.size || TEXT_SIZE, line.bold)));
}

/**
 * 取偶数（向上）。
 * @param {number} value 数值
 * @returns {number} 偶数
 */
function even(value) {
  return Math.ceil(value / 2) * 2;
}

/**
 * 量一个节点：形状、尺寸、是否小节点、是否拉伸，以及画它要用的文字行。
 * @param {string} type 图的种类
 * @param {object} node 节点定义
 * @returns {object} 排版用的节点
 */
function measureNode(type, node) {
  const kind = node.kind || NODE_KIND_MAP[type][0];
  const base = { id: node.id, kind, row: node.row - 1, col: node.col - 1 };
  if (kind === 'initial') return { ...base, shape: 'circle', small: true, width: 20, height: 20 };
  if (kind === 'final') return { ...base, shape: 'circle', small: true, width: 24, height: 24 };
  if (kind === 'decision' || kind === 'choice') return { ...base, shape: 'diamond', small: true, width: 36, height: 36 };
  if (kind === 'action') {
    const line_list = splitLines(node.text).map((text) => ({ text, size: NAME_SIZE, bold: true }));
    return { ...base, shape: 'round', line_list, stretch_w: true, width: even(Math.max(100, linesWidth(line_list) + 28)), height: even(Math.max(36, linesHeight(line_list) + 16)) };
  }
  if (kind === 'state') {
    const line_list = splitLines(node.text).map((text) => ({ text, size: NAME_SIZE, bold: true }));
    const activity_list = splitLines(node.activity).map((text) => ({ text, size: TEXT_SIZE }));
    const width = even(Math.max(100, linesWidth([...line_list, ...activity_list]) + 28));
    const height = even(Math.max(36, linesHeight(line_list) + 16) + (activity_list.length ? linesHeight(activity_list) + 9 : 0));
    return { ...base, shape: 'round', line_list, activity_list, stretch_w: true, width, height };
  }
  if (kind === 'class') {
    const head_list = [...(node.stereotype ? [{ text: `«${node.stereotype}»`, size: TEXT_SIZE }] : []), ...splitLines(node.text).map((text) => ({ text, size: NAME_SIZE, bold: true }))];
    const attribute_list = (node.attributes || []).map((text) => ({ text, size: TEXT_SIZE }));
    const width = even(Math.max(120, linesWidth(head_list) + 28, linesWidth(attribute_list) + 24));
    const height = even(linesHeight(head_list) + 12 + (attribute_list.length ? linesHeight(attribute_list) + 11 : 0));
    return { ...base, shape: 'box', head_list, attribute_list, width, height };
  }
  if (kind === 'database') {
    // 部署图里第二行起是说明，比名称小一号；组件图的圆柱各行都用名称的字号
    const line_list = splitLines(node.text).map((text, index) => ({ text, size: index > 0 && type === 'deployment' ? TEXT_SIZE : NAME_SIZE, bold: index === 0 }));
    return { ...base, shape: 'cylinder', cap: CYLINDER_CAP, line_list, width: even(Math.max(100, linesWidth(line_list) + 28)), height: even(linesHeight(line_list) + CYLINDER_CAP + 20) };
  }
  if (type === 'usecase' && kind === 'usecase') {
    // 椭圆：文字外接矩形加留白后放大 √2 倍，矩形的四角正好落在椭圆上
    const line_list = splitLines(node.text).map((text) => ({ text, size: NAME_SIZE, bold: true }));
    const width = even(Math.max(USECASE_MIN_WIDTH, Math.SQRT2 * (linesWidth(line_list) + USECASE_PAD_X * 2)));
    const height = even(Math.max(USECASE_MIN_HEIGHT, Math.SQRT2 * (linesHeight(line_list) + USECASE_PAD_Y * 2)));
    return { ...base, shape: 'ellipse', line_list, width, height };
  }
  if (type === 'usecase' && kind === 'actor') return measureActor(base, node);
  const stereotype = type === 'deployment' ? (kind === 'node' ? runtimeStereotype(node.stereotype) : kind) : kind === 'actor' ? 'actor' : node.stereotype || (kind === 'external' ? 'system' : '');
  const line_list = [
    ...(stereotype ? [{ text: `«${stereotype}»`, size: TEXT_SIZE }] : []),
    ...splitLines(node.text).map((text, index) => (index === 0 ? { text, size: NAME_SIZE, bold: true } : { text, size: TEXT_SIZE })),
  ];
  return { ...base, shape: 'box', line_list, stretch_w: true, stretch_h: true, width: even(Math.max(120, linesWidth(line_list) + 28)), height: even(Math.max(44, linesHeight(line_list) + 16)) };
}

/**
 * 量参与者：人形在框的正中，名字（有构造型时构造型在上一行）在人形下面，人形上面留出与名字等高的空白。
 * 连线停在人形外侧 ACTOR_LINE_GAP 处（下方从名字下面进），连接点只在人形的高度、宽度里排开。
 * @param {object} base 节点的标识、种类与行列
 * @param {object} node 节点定义
 * @returns {object} 排版用的节点
 */
function measureActor(base, node) {
  const line_list = [
    ...(node.stereotype ? [{ text: `«${node.stereotype}»`, size: TEXT_SIZE }] : []),
    ...splitLines(node.text).map((text) => ({ text, size: NAME_SIZE, bold: true })),
  ];
  const figure_top = ACTOR_TEXT_GAP + linesHeight(line_list);
  const width = even(Math.max(ACTOR_FIGURE.width + (ACTOR_LINE_GAP + 2) * 2, linesWidth(line_list) + 8));
  const height = ACTOR_FIGURE.height + figure_top * 2;
  const side_inset = (width - ACTOR_FIGURE.width) / 2 - ACTOR_LINE_GAP;
  return {
    ...base,
    shape: 'actor',
    line_list,
    figure_top,
    width,
    height,
    port_w: ACTOR_FIGURE.width,
    port_h: ACTOR_FIGURE.height,
    port_margin: ACTOR_PORT_MARGIN,
    end_inset: { top: figure_top - ACTOR_LINE_GAP, bottom: 0, left: side_inset, right: side_inset },
  };
}

/**
 * 文字块的尺寸（标签、多重性）。
 * @param {string|undefined} text 文字
 * @returns {{ width: number, height: number, line_list: string[] }|null} 尺寸与各行；没有文字时为 null
 */
function textSize(text) {
  const line_list = splitLines(text);
  if (!line_list.length) return null;
  return { width: blockWidth(line_list, TEXT_SIZE) + 2, height: line_list.length * TEXT_LINE, line_list };
}

/**
 * 连线的线型与两端符号。
 * @param {string} type 图的种类
 * @param {object} edge 连线定义
 * @returns {{ dashed: boolean, head_start: string|null, head_end: string|null, label?: string }} 样式；用例图的包含、扩展另带线上的关键字
 */
function edgeStyle(type, edge) {
  if (type === 'class') return RELATION_MAP[edge.rel || 'association'];
  if (type === 'usecase') return USECASE_RELATION_MAP[edge.rel || 'association'];
  if (type === 'component' || type === 'deployment') {
    const dashed = edge.line === 'dashed';
    const head = dashed ? 'open' : 'filled';
    // 部署图的连线是通信路径，缺省不画箭头
    const arrow = edge.arrow || (type === 'deployment' ? 'none' : 'end');
    return { dashed, head_start: arrow === 'start' || arrow === 'both' ? head : null, head_end: arrow === 'end' || arrow === 'both' ? head : null };
  }
  return { dashed: false, head_start: null, head_end: 'filled' };
}

/**
 * 部署图的框：运行节点是实线框，左上角第一行构造型、第二行名称；外部边界是虚线框，左上角写名称。
 * @param {object} group 框的定义
 * @param {Set<string>} node_id_set 节点标识
 * @returns {object} 排版用的分组
 */
function deploymentFrame(group, node_id_set) {
  const external = group.kind === 'external';
  const title_list = [...(external ? [] : [{ text: `«${runtimeStereotype(group.stereotype)}»`, size: TEXT_SIZE }]), { text: group.title, size: NAME_SIZE, bold: true }];
  return {
    id: group.id,
    kind: 'group',
    text: group.title,
    title_list,
    title_align: 'left',
    dashed: external,
    title: { width: linesWidth(title_list) + 2, height: linesHeight(title_list) },
    node_ids: group.members.filter((id) => node_id_set.has(id)),
    group_ids: group.members.filter((id) => !node_id_set.has(id)),
  };
}

/**
 * 把定义整理成排版引擎的输入。
 * @param {object} definition 已检查过的定义
 * @returns {object} 排版输入
 */
function buildModel(definition) {
  const type = definition.type;
  const node_list = definition.nodes.map((node) => measureNode(type, node));
  // 一张用例图的椭圆一样大
  const ellipse_list = node_list.filter((node) => node.shape === 'ellipse');
  if (ellipse_list.length) {
    const width = Math.max(...ellipse_list.map((node) => node.width));
    const height = Math.max(...ellipse_list.map((node) => node.height));
    for (const node of ellipse_list) Object.assign(node, { width, height });
  }
  const edge_list = (definition.edges || []).map((edge, index) => {
    const style = edgeStyle(type, edge);
    let from_side = edge.from_side;
    let to_side = edge.to_side;
    if (edge.from === edge.to) {
      if (!from_side && !to_side) [from_side, to_side] = ['right', 'top'];
      else if (!to_side) to_side = LOOP_NEXT_SIDE[from_side];
      else if (!from_side) from_side = LOOP_PREV_SIDE[to_side];
    }
    return {
      id: `e${index}`,
      index,
      from: edge.from,
      to: edge.to,
      from_side,
      to_side,
      label_seg: edge.label_seg,
      style,
      label: textSize(style.label ?? edge.label),
      from_mult: textSize(edge.from_mult),
      to_mult: textSize(edge.to_mult),
      head_start: style.head_start ? HEAD_SIZE[style.head_start] : null,
      head_end: style.head_end ? HEAD_SIZE[style.head_end] : null,
    };
  });
  const node_id_set = new Set(definition.nodes.map((node) => node.id));
  const group_list = (definition.groups || []).map((group) => {
    if (type === 'deployment') return deploymentFrame(group, node_id_set);
    const text = `${group.stereotype ? `«${group.stereotype}» ` : ''}${group.title}`;
    return {
      id: group.id,
      kind: 'group',
      text,
      title: { width: textWidth(text, TEXT_SIZE, true) + 2, height: TEXT_LINE },
      node_ids: group.members.filter((id) => node_id_set.has(id)),
      group_ids: group.members.filter((id) => !node_id_set.has(id)),
    };
  });
  if (type === 'usecase') {
    // 系统边界：圈住全部用例的直角框，名称在框内上方居中
    const title_list = [{ text: definition.boundary, size: NAME_SIZE, bold: true }];
    group_list.push({
      id: '__boundary',
      kind: 'group',
      what: '系统边界',
      text: definition.boundary,
      title_list,
      title_align: 'center',
      title: { width: linesWidth(title_list) + 2, height: linesHeight(title_list) },
      node_ids: node_list.filter((node) => node.shape === 'ellipse').map((node) => node.id),
      group_ids: [],
    });
  }
  let lane_list = null;
  if (definition.lanes && definition.lanes.length) {
    let col = 0;
    lane_list = definition.lanes.map((lane) => {
      const item = { name: { text: lane.name, width: textWidth(lane.name, TEXT_SIZE, true) + 2, height: TEXT_LINE }, c1: col, c2: col + (lane.cols || 1) - 1 };
      col += lane.cols || 1;
      return item;
    });
    group_list.push({ id: '__pool', kind: 'pool', title: { width: 0, height: TEXT_LINE }, node_ids: [], group_ids: [] });
  }
  return { node_list, edge_list, group_list, lane_list };
}

/**
 * 网格图排版并生成图里的元素。
 * @param {object} definition 已检查过的定义
 * @param {object} issue 问题清单（排版中发现的情况记为需留意）
 * @param {{ line: string, tint: string }} [ink] 墨色，见 html-kit.mjs：线和框用 ink.line；这几种图没有填浅色的名称区
 * @returns {{ width: number, height: number, body: string }} 图宽、图高与元素
 */
export function renderGridFigure(definition, issue, ink = BLACK_INK) {
  const model = buildModel(definition);
  const layout = layoutGrid(model, LAYOUT_OPTION_MAP[definition.type]);
  const declared = DECLARED_TYPE_SET.has(definition.type);
  const part_list = [];
  // 分组框与泳道在最底层
  for (const frame of layout.group_frame.values()) {
    const owner = `g-${frame.group.id}`;
    // 部署图的外部边界是虚线框
    const dashed = frame.group.dashed;
    part_list.push(
      hLine(frame.left - 0.5, frame.right + 0.5, frame.top, { edge: owner, dashed }),
      hLine(frame.left - 0.5, frame.right + 0.5, frame.bottom, { edge: owner, dashed }),
      vLine(frame.left, frame.top, frame.bottom, { edge: owner, dashed }),
      vLine(frame.right, frame.top, frame.bottom, { edge: owner, dashed }),
    );
    if (frame.group.kind === 'pool') {
      part_list.push(hLine(frame.left, frame.right, frame.band_bottom, { edge: 'lane-head' }));
      for (const x of layout.separator_list) part_list.push(vLine(x, frame.top, frame.bottom, { edge: `lane-${x}` }));
    } else {
      const box = layout.title_box.get(frame.group.id);
      // 用例图、部署图的框标题写明对齐（压平时按它定锚点），可有两行；组件图的分组标题照旧一行
      const align = frame.group.title_align ? `;text-align:${frame.group.title_align}` : '';
      const line_list = frame.group.title_list || [{ text: frame.group.text, bold: true }];
      const title_of = declared ? ` data-title-of="${escapeHtml(owner)}"` : '';
      part_list.push(`<div class="ttl"${title_of} style="left:${px(box.x)};top:${px(box.y)};width:${px(box.w)};height:${px(box.h)}${align}">${textLines(line_list)}</div>`);
    }
  }
  model.lane_list?.forEach((lane, index) => {
    const box = layout.lane_box[index];
    part_list.push(`<div class="ttl" style="left:${px(box.x)};top:${px(box.y)};width:${px(box.w)};height:${px(box.h)};text-align:center">${textLines([{ text: lane.name.text, bold: true }])}</div>`);
  });
  for (const box of layout.node_box.values()) part_list.push(nodeHtml(box, ink));
  for (const edge of model.edge_list) {
    const point_list = layout.edge_point.get(edge.id).map((point) => [...point]);
    if (edge.label_seg && edge.label_seg > point_list.length - 1) issue.warn(`edges[${edge.index}].label_seg`, `路线只有 ${point_list.length - 1} 段，标签放在了最后一段`);
    const head_html = [];
    const tip_map = {};
    for (const [kind, at_start] of [[edge.style.head_start, true], [edge.style.head_end, false]]) {
      if (!kind) continue;
      const tip_index = at_start ? 0 : point_list.length - 1;
      const near = point_list[at_start ? 1 : point_list.length - 2];
      const tip = point_list[tip_index];
      const end = at_start ? 'start' : 'end';
      const direction = tip[0] > near[0] ? 'right' : tip[0] < near[0] ? 'left' : tip[1] > near[1] ? 'down' : 'up';
      const head = lineEnd(kind, tip[0], tip[1], direction, declared ? `data-head-of="${escapeHtml(edge.id)}:${end}"` : undefined, ink.line);
      head_html.push(head.html);
      tip_map[end] = [tip[0], tip[1]];
      // 线停在符号的底边，箭头尖贴着节点
      if (tip[0] === near[0]) tip[1] -= Math.sign(tip[1] - near[1]) * head.stop;
      else tip[0] -= Math.sign(tip[0] - near[0]) * head.stop;
    }
    const first_attrs = declared ? declaredEnds(edge, tip_map) : undefined;
    part_list.push(polyline(point_list, { dashed: edge.style.dashed, edge: edge.id, first_attrs }), ...head_html);
    for (const [size, box] of [
      [edge.label, layout.label_box.get(edge.id)],
      [edge.from_mult, layout.mult_box.get(`${edge.id}:from_mult`)],
      [edge.to_mult, layout.mult_box.get(`${edge.id}:to_mult`)],
    ]) {
      if (!size) continue;
      const label_of = declared ? ` data-label-of="${escapeHtml(edge.id)}"` : '';
      part_list.push(`<div class="lbl"${label_of} style="left:${px(box.x)};top:${px(box.y)};width:${px(box.w)};height:${px(box.h)};text-align:center">${textLines(size.line_list.map((text) => ({ text })))}</div>`);
    }
  }
  for (const failure of layout.failure_list) {
    if (failure.kind === 'title') issue.warn('', `${failure.frame.group.what || `分组“${failure.frame.group.id}”`}的标题放不下，压住了连线：调整进出这个分组的连线，或给它们加 to_side`);
    else {
      const edge = failure.route.edge;
      const what = failure.kind === 'label' ? '标签' : '多重性';
      issue.warn(`edges[${edge.index}]`, `${edge.from} → ${edge.to} 的${what}放不下，压住了别的元素：用 label_seg 换一段、加 from_side/to_side 改走线，或拉开节点`);
    }
  }
  // 兜底：放不下而越界的文字也要留在图里
  const box_list = [...layout.label_box.values(), ...layout.mult_box.values(), ...layout.title_box.values()];
  const min_x = Math.min(0, ...box_list.map((box) => box.x - 4));
  const min_y = Math.min(0, ...box_list.map((box) => box.y - 4));
  const width = Math.max(layout.width, ...box_list.map((box) => box.x + box.w + 4)) - min_x;
  const height = Math.max(layout.height, ...box_list.map((box) => box.y + box.h + 4)) - min_y;
  if (width > 1100) issue.warn('', `图宽 ${width} 像素，超过 1100：减少列数、文字换行或拆图`);
  if (width / height > 2.2) issue.warn('', `宽高比 ${(width / height).toFixed(2)}，大于 2.2：改成竖向排列或拆图`);
  const body = min_x || min_y ? `<div style="left:${px(-min_x)};top:${px(-min_y)};width:0;height:0">\n${part_list.join('\n')}\n</div>` : part_list.join('\n');
  return { width, height, body };
}

/**
 * 两端写明符号的图里，一条线第一段上的属性：两端的节点、两端的符号（静态 SVG 的 marker 名，没有为 none）、符号尖端的坐标。
 * @param {object} edge 排版用的连线
 * @param {{ start?: number[], end?: number[] }} tip_map 有符号的一端的尖端坐标
 * @returns {string} 属性串
 */
function declaredEnds(edge, tip_map) {
  const coordinate = (value) => Math.round(value * 100) / 100;
  const attr_list = [`data-from="${escapeHtml(edge.from)}"`, `data-to="${escapeHtml(edge.to)}"`];
  for (const [end, kind] of [['start', edge.style.head_start], ['end', edge.style.head_end]]) {
    attr_list.push(`data-${end}="${kind ? MARKER_OF[kind] : 'none'}"`);
    if (kind) attr_list.push(`data-tip-${end}="${tip_map[end].map(coordinate).join(',')}"`);
  }
  return attr_list.join(' ');
}

/**
 * 画一个节点。
 * @param {object} box 节点框（含节点信息）
 * @param {{ line: string }} ink 墨色
 * @returns {string} HTML 片段
 */
function nodeHtml(box, ink) {
  const node = box.node;
  const position = `left:${px(box.x)};top:${px(box.y)};width:${px(box.w)};height:${px(box.h)}`;
  const data = ` data-id="${escapeHtml(node.id)}"`;
  if (node.kind === 'initial') return `<div class="node dot"${data} style="${position}"></div>`;
  if (node.kind === 'final') return `<div class="node"${data} style="${position};border-radius:50%"><div class="dot" style="width:12px;height:12px"></div></div>`;
  // 用例：椭圆，名字居中；data-shape 供自检与压平按椭圆认
  if (node.shape === 'ellipse') return `<div class="node"${data} data-shape="ellipse" style="${position};border-radius:50%">${textLines(node.line_list)}</div>`;
  if (node.shape === 'actor') return actorHtml(box, data, position, ink);
  if (node.shape === 'diamond') {
    const side = Math.round((box.w / Math.SQRT2) * 100) / 100;
    return `<div class="node"${data} style="${position};border:none;background:transparent"><div style="width:${px(side)};height:${px(side)};border:1px solid ${ink.line};background:#fff;transform:rotate(45deg)"></div></div>`;
  }
  if (node.shape === 'cylinder') return cylinderHtml(box.x, box.y, box.w, box.h, node.line_list, ink).replace('class="node cyl"', `class="node cyl"${data}`);
  if (node.kind === 'class') {
    const head = `<div style="padding:5px 12px">${textLines(node.head_list)}</div>`;
    const body = node.attribute_list.length ? `<div style="align-self:stretch;border-top:1px solid ${ink.line};padding:4px 10px;text-align:left;flex:1">${textLines(node.attribute_list)}</div>` : '';
    return `<div class="node"${data} style="${position};justify-content:flex-start">${head}${body}</div>`;
  }
  if (node.kind === 'state' && node.activity_list.length) {
    const head = `<div style="padding:7px 12px 6px">${textLines(node.line_list)}</div>`;
    const body = `<div style="align-self:stretch;border-top:1px solid ${ink.line};padding:3px 10px 4px;flex:1;display:flex;flex-direction:column;justify-content:center">${textLines(node.activity_list)}</div>`;
    return `<div class="node round"${data} style="${position};justify-content:flex-start">${head}${body}</div>`;
  }
  return `<div class="node${node.shape === 'round' ? ' round' : ''}"${data} style="${position}">${textLines(node.line_list)}</div>`;
}

/**
 * 画参与者：透明的节点框里，正中是人形（圆头、身体、手臂、两腿），人形下面是名字。
 * 人形的几何同时写在节点的 data-head（头的圆心与半径）与 data-lines（身体、手臂、两腿三条折线）上，
 * 坐标相对节点框左上角；压平脚本照它们画，不从画出来的样子反推。
 * data-port 是连线停住的矩形（左、上、右、下，相对节点框左上角）：人形外侧留 ACTOR_LINE_GAP，下边在名字下面，自检照它查线端。
 * @param {object} box 节点框（含节点信息）
 * @param {string} data data-id 属性
 * @param {string} position 位置与尺寸的样式
 * @param {{ line: string }} ink 墨色：人形的线条用 line，头是白底
 * @returns {string} HTML 片段
 */
function actorHtml(box, data, position, ink) {
  const node = box.node;
  const f = ACTOR_FIGURE;
  const x0 = (box.w - f.width) / 2;
  const y0 = node.figure_top;
  const cx = x0 + f.width / 2;
  const radius = f.head / 2;
  const hip = [cx, y0 + f.hip_y];
  const foot_y = y0 + f.height;
  const line_list = [
    [[cx, y0 + f.head], hip],
    [[cx - f.hand_x, y0 + f.arm_y], [cx + f.hand_x, y0 + f.arm_y]],
    [[cx - f.foot_x, foot_y], hip, [cx + f.foot_x, foot_y]],
  ];
  const coordinate = (value) => Math.round(value * 100) / 100;
  const head_data = [cx, y0 + radius, radius].map(coordinate).join(',');
  const lines_data = line_list.map((point_list) => point_list.map((point) => point.map(coordinate).join(',')).join(' ')).join(';');
  const stroke = (left, top, width, height) => `<div data-part="figure" style="position:absolute;left:${px(left)};top:${px(top)};width:${px(width)};height:${px(height)};background:${ink.line}"></div>`;
  const leg = (to_x) => {
    const length = Math.hypot(to_x - cx, foot_y - hip[1]);
    const angle = Math.round(Math.atan2(foot_y - hip[1], to_x - cx) * 10000) / 10000;
    return `<div data-part="figure" style="position:absolute;left:${px(cx)};top:${px(hip[1] - 0.5)};width:${px(length)};height:1px;background:${ink.line};transform-origin:0 50%;transform:rotate(${angle}rad)"></div>`;
  };
  const part_list = [
    `<div data-part="figure" style="position:absolute;left:${px(cx - radius)};top:${px(y0)};width:${px(f.head)};height:${px(f.head)};border:1px solid ${ink.line};border-radius:50%;background:#fff"></div>`,
    stroke(cx - 0.5, y0 + f.head, 1, f.hip_y - f.head),
    stroke(cx - f.hand_x, y0 + f.arm_y - 0.5, f.hand_x * 2, 1),
    leg(cx - f.foot_x),
    leg(cx + f.foot_x),
    `<div data-part="text" style="position:absolute;left:0;top:${px(y0 + f.height + ACTOR_TEXT_GAP)};width:${px(box.w)}">${textLines(node.line_list)}</div>`,
  ];
  const inset = node.end_inset;
  const port_data = [inset.left, inset.top, box.w - inset.right, box.h - inset.bottom].map(coordinate).join(',');
  return `<div class="node"${data} data-shape="actor" data-head="${head_data}" data-lines="${lines_data}" data-port="${port_data}" style="${position};border:none;background:transparent">${part_list.join('')}</div>`;
}
