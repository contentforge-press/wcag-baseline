# 内部复核单 — Northwind Coffee

- 扫描：11 页 / 114 处 / critical 42 / serious 72
- 规则：11 类；组件：10 个；预估 6.0 小时
- 生成日期：2026-12-04

## 数字核对

| 项 | 报告里的数 | 扫描 JSON |
|---|---|---|
| 总实例 | 114 | 114 |
| 页数 | 11 | 11 |

## 交付前必查

1. 每条发现都有 selector + DOM 片段，无编造。
2. 没有 certified / fully compliant / guaranteed 字样。
3. 覆盖声明写了 20–30%，不是认证。
4. 客户 logo、主色、联系方式已替换。
5. 手动观察与规则问题分开列。
6. critical 项必须在 roadmap 的 Now 段。

## 需要人工判断的点

- 根因归组是否合理（同一组件是否被拆成两个）。
- 是否存在平台不可控区域（Shopify checkout 等），需在 scope 里排除。
- 客户所在司法辖区（EU/US）决定声明模板用哪版。