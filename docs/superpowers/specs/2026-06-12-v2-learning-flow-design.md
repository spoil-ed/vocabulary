# v2.0.0 核心学习流重构 设计文档

日期:2026-06-12 · 状态:已确认(全部六项,组大小 20)

## 需求(借鉴主流背单词软件)

A. 间隔重复复习(墨墨/Anki) B. 小组关卡制(百词斩) C. 错词当轮重现(并入 B)
D. 词根助记展示 E. 熟词斩(百词斩) F. 打卡与统计热力图(扇贝/墨墨)

## 数据模型(localStorage `vocab-exam-state` 新增键)

```
runType: 'normal'|'books'|'srs'   // 取代 reviewMode 布尔;旧档 reviewMode:true → 'books'
srs:      { ielts: { [wordId]: [level, dueDayNum] }, toefl: {...} }
mastered: { ielts: [wordId...], toefl: [...] }          // 运行时转 Set
dailyLog: { 'YYYY-MM-DD': [answeredCount, correctCount] }  // 跨考试合计
retryPhase: bool, retryIds: [id...], groupWrongIds: [id...]  // 组内重测中断恢复
```
dueDayNum = 本地时区日序号。容量评估:双库全刷 ≈ 240KB,远低于 5MB 配额。

## A. 间隔重复(简化 SM-2)

- 间隔表 `[1,2,4,7,15,30,60]` 天;level = 连续答对次数(封顶 7)。
- 每次判题调度(含重测):答对 → level+1,due = today + interval[level-1];
  答错/看答案/超时 → level=0,due = 明天。错后重测答对自然落到 level1(明天),无需特判。
- 「今日复习(N)」按钮(复习错题+生词 旁):N = 当前考试 due≤今天 且未斩的词数,
  点击 beginRun('srs', dueWords()),无视词频/CEFR 筛选;可跨刷新恢复(由 shuffledIds 直接重建)。
- 斩词时删除其调度记录。

## B+C. 小组关卡(GROUP_SIZE=20)

- `moveToNextWord/skipWord` 越过组边界(index%20==0 或到尾)→ 若本组有错词
  (groupWrongIds)进入重测:错词乱序成 retryQueue,答对出队、答错排队尾(重测不重复计分,
  answeredIds 已含);队空 → 组小结弹窗(第 x/y 组 · 错词列表,Enter 继续)。
- 轮末(index≥length):若全部答完 → 总报告(关闭后 wrapRound+继续),不再弹组小结;
  未答完(跳过造成)→ 静默 wrapRound 续轮(保留 v1.7 语义)。
- 总报告触发点从 submitAnswer/showAnswer/handleTimeout 移到组边界逻辑(先重测后报告)。
- 进度文本:`45/872 · 第3/44组`,重测中显示 `重测 n 词`。
- navWord(自由回看)与 jumpToWord 在重测阶段禁用;弹窗关闭统一走
  dataset.continue('next'→loadNextWord,'wrap'→wrapRound+loadNextWord)。

## D. 词根助记

- exampleBox 下新增 #rootBox(同 example-box 样式),判题后/学习展示阶段显示
  `词根助记:in(进入)+clud(关闭)+e → ...`;默写阶段必须隐藏(词根拆解泄露拼写)。
- 四处重复的例句展示代码合并为 showWordExtras()。

## E. 熟词斩

- 操作行新增「斩 '」按钮 + 快捷键 `'`:加入 mastered、删 SRS 记录、从本轮
  shuffledWords/retryQueue/groupWrongIds 移除;若已计分则回退 completedCount/answeredIds。
- 所有新轮(普通/books/srs)开轮时过滤已斩词;错题本/生词本数据不动。
- 侧边栏已斩词显示 ⚔ 标记,点击 confirm 恢复(下轮生效)。

## F. 打卡与统计

- incrementDaily(correct) 落 dailyLog;header 新增 ▤ 统计按钮,弹窗含:
  连续打卡(今天未学则从昨天起算)、累计天数、总词次、已斩数、
  12 周日历热力图(CSS grid,按当日量/目标分 5 档透明度)、近 14 天正确率柱状图。纯 CSS。

## 版本与文档

v2.0.0(架构更新)。帮助弹窗新增:记忆曲线与今日复习、关卡与重测、熟词斩、统计;快捷键表加 `'`。

## 测试(playwright)

分组重测全流程、SRS 调度断言(改 localStorage due 验证队列)、斩词过滤与恢复、
词根显隐(默写阶段不可见)、统计弹窗渲染、旧档 reviewMode 迁移、v1.9 既有 13 项关键路径。
