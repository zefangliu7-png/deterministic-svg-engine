---
name: deterministic-svg-engine
description: >-
  Architect spec-driven deterministic SVG diagram compilers for engineering
  circuits, phasor diagrams, free-body diagrams, and physics mechanisms so LLMs
  output structured Spec DSL JSON instead of raw SVG coordinates. Includes
  subject-profile isolation, two-pass bounding-box autoscaling, tspan math halo
  formatting, anti-mismatch validation, and 1-round Checker-to-Builder retry.
  Use when designing AI technical diagram generators. Not for auditing existing
  SVG files (use svg-diagram-qa) or brand logos.
---

# Spec-Driven Deterministic Engineering SVG Engine

用「学科硬路由 → 判别联合 Spec DSL → 确定性分区 SVG 编译器 → 双向校验与单轮纠偏」彻底替代大模型裸写 SVG 坐标，消除电路/力学图几何失真、跨学科误画与标注重叠。

## 5 步设计流程

### Step 1：收敛有穷判别联合 Spec DSL
最小 JSON 样例（并联电路、相量图、固定斜面机构）、分区规范与数学下标 `<tspan>` 编译规则见 [spec-dsl-and-layout-rules.md](./references/spec-dsl-and-layout-rules.md)：
- 顶层使用单一枚举键（如 `topology` 或 `scene`），模型只填物理语义与数值，像素坐标 100% 由编译器计算。
- 考题示意图坚持**无剧透原则**：仅画已知量与约束，不提前剧透未知内力。

### Step 2：分区画布 + `<tspan>` 白色光环 + 两遍自适应缩放
- 顶部图题带、主体结构带与外侧标注带物理隔离；所有数学文字加 `paint-order="stroke"` 白色描边光环，防止导线穿透文字。
- 相量图与多向量合成图采用**两遍布局**：Pass 1 计算全部端点与圆弧外接框（注意 SVG 向下为 `+y`，需用 `-sin(θ)`，并对共线情形设最小跨度下限防除零）；Pass 2 统一等比缩放居中，永不裁切出界。

### Step 3：学科硬路由 + 消除 Prompt 诱导失效
- 从代码底层按学科配置物理隔离渲染链路（电工题库禁止进入力学受力引擎）。
- 出题 Prompt 中**严禁放 `"diagram": null` 占位**（防模型偷懒放弃出图），**严禁贴固定单一 RLC 完整样例**（防模型照抄模板）。

### Step 4：双向语义校验（防错配 + 防误杀）与 1 轮纠偏
完整错配拦截与防误杀白名单规则见 [anti-mismatch-and-retry.md](./references/anti-mismatch-and-retry.md)：
- 拦截空导线框、固定斜面画成可动楔块、细杆碰撞画成圆盘等真错配；放行合理等效描述（如铁心线圈等效 R-L 串联并联 C 补偿不强判磁路）。
- 失败时将具体错误原因回传模型仅做 **1 轮**定向纠偏。

### Step 5：确定性回退与无图自洽清理
- 对参数无歧义的高频标准题支持正则提参确定性合成；若最终仍无法确认可靠图形，隐藏错误图并自动清理题干中孤立的“如图所示 / 如下图所示 / 如图”。

## 验收门控

- [ ] 每个支持拓扑/机构均具备单元测试（含跨学科反泄漏、共线零跨度防除零与空框拦截）。
- [ ] 已验证无图兜底路径自动清理孤立的“如图所示”引用。
