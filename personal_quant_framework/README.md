# 个人量化交易项目框架

这是一套适合个人开发和逐步扩展的量化交易工程骨架，目标不是一次性做成“大而全平台”，而是先把最常用的交易闭环搭清楚：

- 数据读取与标准化
- 策略研究与信号生成
- 风控约束
- 回测撮合与绩效分析
- 后续平滑扩展到仿真盘 / 实盘

## 目录结构

```text
personal_quant_framework/
├─ README.md
├─ requirements.txt
├─ scripts/
│  └─ run_backtest.py
└─ src/
   └─ pqtrading/
      ├─ config/
      ├─ data/
      ├─ strategies/
      ├─ risk/
      ├─ backtest/
      └─ analytics/
```

## 分层设计

### 1. `config`

集中管理基础配置：

- 数据文件路径
- 初始资金
- 手续费、滑点
- 最大仓位
- 最大回撤阈值

### 2. `data`

负责把不同来源的行情数据整理为统一字段，至少统一为：

- `symbol`
- `datetime`
- `open`
- `high`
- `low`
- `close`
- `volume`

这样后面的策略和回测引擎不需要关心原始数据格式差异。

### 3. `strategies`

每个策略只关心两件事：

- 如何从行情中生成指标
- 何时输出目标仓位

这里提供了一个最小可运行的双均线策略示例：

- 快线上穿慢线 -> 做多
- 快线下穿慢线 -> 空仓

### 4. `risk`

策略先产生“理想目标仓位”，再由风控层统一裁剪：

- 限制最大仓位
- 超过最大回撤后强制降为 0 仓位

这可以避免把风控逻辑散落在每个策略里。

### 5. `backtest`

回测引擎负责：

- 根据目标仓位计算持仓变化
- 计入手续费与滑点
- 生成净值曲线、收益序列、交易次数等结果

### 6. `analytics`

统一输出关键指标：

- 总收益
- 年化收益
- 年化波动
- 夏普比率
- 最大回撤

## 快速开始

1. 安装依赖

```bash
pip install -r personal_quant_framework/requirements.txt
```

2. 安装依赖

```bash
pip install -r personal_quant_framework/requirements.txt
```

3. 运行示例回测

```bash
python personal_quant_framework/scripts/run_backtest.py
```

默认会先尝试通过 `AKShare` 从东方财富相关数据源拉取 A 股日线数据。
当前默认示例参数在 `src/pqtrading/config/settings.py` 里：

- `symbol="600519"`: 股票代码
- `start_date="20230101"`: 开始日期
- `end_date="20241231"`: 结束日期
- `adjust="qfq"`: 前复权

首次成功拉取后，数据会缓存到 `personal_quant_framework/data_cache/`。

如果在线拉取失败，脚本会自动回退到仓库里的 `data/barData.csv`，这样你仍然可以继续做本地技术验证。

## 适合个人项目的后续演进

建议按下面顺序迭代：

1. 先把一份数据接进来并跑通回测
2. 再增加多个策略和参数搜索
3. 然后接入组合层和风险预算
4. 最后再增加实盘下单接口、日志、监控、告警

## 当前示例的边界

这是一个适合个人项目起步的“工程骨架 + 最小样例”，不是高频撮合器，也不是完整 OMS / PMS。

如果你后面要继续扩展，我建议下一步优先做：

- 多标的组合回测
- 参数配置文件化
- 交易日志持久化
- 实盘网关抽象层
