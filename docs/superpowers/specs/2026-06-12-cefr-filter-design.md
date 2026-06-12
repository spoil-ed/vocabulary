# CEFR 等级筛选 + 版本号语义 设计文档

日期:2026-06-12 · 状态:已确认(用户选择"按方案实施")

## 需求

1. 在现有 高频/中频/低频 词频筛选之外,增加 CEFR(A1/A2/B1/B2/C1/C2)等级筛选。
2. 确立版本号语义:主版本=架构更新,次版本=功能增加,修订号=bug 修复。

## 数据方案

现有 `exam-data-*.js` 词条无 CEFR 字段。通过三源合并标注,按权威性优先:

| 优先级 | 数据源 | 覆盖等级 | 说明 |
|---|---|---|---|
| 1 | Oxford 5000 (tyypgzl/Oxford-5000-words) | A1–C1 | 牛津官方学习者词表 |
| 2 | CEFR-J (data/cefrj-vocab.csv) | A1–B2 | 已在仓库 |
| 3 | Words-CEFR-Dataset (Maximax67) | A1–C2 | ML 推导,补充 C2 与长尾词 |

同词多级取最低级(最早学到即认为属于该级)。无匹配 → `cefr: ""`(未分级)。
实测覆盖率:IELTS 91.5%(6487 词),TOEFL 89.4%(12172 词)。

实现:`scripts/add_cefr.py` 一次性脚本,就地为两份 exam-data 文件每个词条追加
`cefr` 字段,保持现有单行 JSON 格式不变。

## UI 方案

- `bandSelect` 旁新增 `<select id="cefrSelect">`:全部等级 / A1…C2 / 未分级,选项文案带词数统计(与词频下拉一致)。
- 筛选语义:`currentVocabulary = fullVocabulary.filter(band匹配 AND cefr匹配)`,原 `applyBand()` 扩展为双条件。
- 切换 CEFR 与切换词频行为一致(重开一轮、退出复习模式)。
- 状态持久化:`saveState/loadState` 增加 `cefr` 键,默认 `all`。

## 版本号语义

`主.次.修` = `架构更新.功能增加.bug修复`,写入应用内帮助弹窗。
本次变更为功能增加:v1.8.0 → **v1.9.0**。

## 测试

- 两份数据文件标注后 JS 语法有效、词条数不变、cefr 分布与预检一致。
- 浏览器验证:筛选叠加生效、计数正确、刷新后筛选恢复、与考试切换/复习模式无冲突。
