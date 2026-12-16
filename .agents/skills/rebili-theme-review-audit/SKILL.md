---
name: rebili-theme-review-audit
description: 审查与审计 RE:哔哩终端 .rebtheme 主题包或源码目录：执行安全红线检查、WCAG 可读性对比度审计、7 层覆盖溯源分析、单页/混搭隔离核验与版本差异对比。当用户要求审查、验收、排错或对比主题包时触发。
---

# RE:哔哩终端 `.rebtheme` 主题审查与审计规程（AI Agent）

## 审计目标

回答四个可验证问题：
1. **是否安全合规**（无代码、无路径穿越、无压缩炸弹、无敏感信息、无越权操作、资产魔数真实）？
2. **每个属性最终从哪一层胜出**（7 层覆盖链无意外覆盖或漂移）？
3. **在圆屏/方屏/低功耗/亮暗/播放器/伪装页下是否安全降级且字迹清晰**？
4. **相比基线版本或内置默认主题实际改了哪些令牌**？

## 标准审计流程

### 1. 安全、协议与对比度全量校验

```bash
rebili-sdk theme validate <target> --json
```

逐项检查输出：
- `ok`: 必须为 `true`，任何 `errors` 均为阻断级缺陷（Blocker）。
- `warnings`: 重点排查：
  - 未知色键/组件键（宿主将忽略，属于作者预期落空）；
  - `bindTarget` 不在 20 项白名单中（导致手表端调参无视觉变化）；
  - WCAG 对比度不足（手表户外/低亮度下字迹模糊）。
- `assets`: 核对是否包含未引用冗余大文件或超大图标。

### 2. 多维度 7 层溯源检查

分别检查以下 5 种高风险上下文：

```bash
# 常规暗色圆屏
rebili-sdk theme inspect <target> --screen round_466 --json
# 常规亮色方屏
rebili-sdk theme inspect <target> --screen rect_378x496 --light --json
# 低功耗紧凑圆屏（验证 HOST_GUARD 强制关闭玻璃/氛围光 + 小屏字号规则）
rebili-sdk theme inspect <target> --screen compact_round_low_power --json
# 播放器页在亮色请求下（验证 HOST_GUARD 强制恒暗）
rebili-sdk theme inspect <target> --page player.main --light --json
# 伪装隔离页（验证完全回落内置默认）
rebili-sdk theme inspect <target> --page disguise.calculator --json
```

### 3. 差异对比审计

与内置默认主题或上一版本 `.rebtheme` 对比：

```bash
rebili-sdk theme diff builtin.scheme.classic_terminal <target> --json
rebili-sdk theme diff old.rebtheme new.rebtheme --json
```

### 4. 输出结构化审计结论

向用户汇报时，严格区分**已机器验证的结论**与**需人工看画面的 L2 主观确认项**：
- **阻断项（Blocker）**：列清具体文件路径、字段和修复建议。
- **风险告警（Warning）**：列出对比度数值、未生效 `bindTarget`、高分辨率素材或低功耗未降级项。
- **差异摘要**：汇总改动的令牌数量、涉及的 `pageId` 和专属设置项。
- **人工视觉确认清单**：建议用户通过 `rebili-sdk theme preview <target> report.html` 或真机试用检查整体美感与圆屏边缘观感。
