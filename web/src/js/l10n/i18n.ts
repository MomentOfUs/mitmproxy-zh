/**
 * 轻量本地化：把源码里的英文文案翻成中文。
 * 查表顺序：精确匹配 → 折叠空白后匹配 → 动态串规则 → 原样回退。
 */
import { zh } from "./zh";
import { OPTION_ZH } from "./zhOptions";

const PATTERNS: [RegExp, (m: RegExpExecArray) => string][] = [
    [/^(\d+) of (\d+) flows? selected$/, (m) => `已选中 ${m[1]} / ${m[2]} 条流量`],
    [/^(\d+) flows? selected$/, (m) => `已选中 ${m[1]} 条流量`],
    [/^Delete (\d+) flows?$/, (m) => `删除 ${m[1]} 条流量`],
    [/^Delete (\d+) flows?\?$/, (m) => `删除 ${m[1]} 条流量？`],
    [/^(\d+) flows?$/, (m) => `${m[1]} 条流量`],
    [/^Intercept: (.+)$/, (m) => `拦截：${m[1]}`],
    [/^Filter: (.+)$/, (m) => `过滤：${m[1]}`],
];

/** 统一处理 NBSP、HTML 实体与多余空白，既不破坏展示又能命中词表。 */
const normalize = (s: string) =>
    s
        .replace(/&nbsp;/g, " ")
        .replace(/&apos;/g, "'")
        .replace(/&quot;/g, '"')
        .replace(/&amp;/g, "&")
        .replace(/\u00a0/g, " ")
        .replace(/\s+/g, " ")
        .trim();

const flat = new Map<string, string>();
const flatNorm = new Map<string, string>();
for (const [k, v] of Object.entries(zh)) {
    flat.set(k, v);
    flatNorm.set(normalize(k), v);
}
for (const [k, v] of Object.entries(OPTION_ZH)) {
    flat.set(k, v);
    flatNorm.set(normalize(k), v);
}

/** 翻译一段界面文案；找不到译文时原样返回。 */
export function t(text: string, vars?: Record<string, string | number>): string {
    let out = flat.get(text);
    if (out === undefined) out = flatNorm.get(normalize(text));
    if (out === undefined) {
        for (const [pattern, render] of PATTERNS) {
            const m = pattern.exec(normalize(text));
            if (m) {
                out = render(m);
                break;
            }
        }
    }
    if (out === undefined) out = text;
    if (vars) {
        out = out.replace(/\{(\w+)\}/g, (all, key) =>
            key in vars ? String(vars[key]) : all,
        );
    }
    return out;
}

/** 选项弹窗里的 help 原文翻译。 */
export function tOptionHelp(help: string): string {
    return t(help);
}
