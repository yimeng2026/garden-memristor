# 预注册（FCF 版）· G3 氧化物忆阻器模拟突触

> 本模板是 [garden-fcf](https://github.com/yimeng2026/garden-fcf)
> `falsifiable-claim-v1` schema 的 G3 线预填版：把本线主指标与零模型
> 预填为机器可读格式；提交前删除未用字段、写定占位门槛。

```json
{
 "claim_id": "G3-memristor-statistical-states",
 "statement": "HfO₂ 忆阻器的可区分状态数以统计口径（K 倍合成标准差）计不低于应用下限，且 STDP 不落入漂移噪声带",
 "main_metric": {
  "name": "统计可区分状态数",
  "direction": "higher_better",
  "threshold": "≥ 应用下限（预注册写定）；STDP 与打乱时序对照可区分"
 },
 "zero_model": {
  "type": "matched_random",
  "definition": "打乱时序对照组 + 不配对基线组 + 单器件内置换检验（Nperm ≥ 1000）",
  "params": {
   "nperm": 1000,
   "temperatures_C": [
    25,
    85,
    125
   ]
  }
 },
 "stop_conditions": [
  "硬击穿率超上限",
  "状态数低于下限",
  "STDP 判零"
 ],
 "research_phase": "Confirmatory",
 "verdict": "未运行",
 "evidence": [
  {
   "name": "占位（实测未开始）",
   "sha256": "0000000000000000000000000000000000000000000000000000000000000000"
  }
 ]
}
```

## 使用规则
1. 提交（commit）即锁定；判定只对照本 JSON。
2. Exploratory 阶段数据不得用于阶段门晋级或专利实施例。
3. 判 null 结果同步登记到 garden-null-registry（H9）。
