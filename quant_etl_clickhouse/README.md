# A 股日线 ETL 到 ClickHouse

这是一个面向技术验证的最小 ETL 项目。

目标很简单：

1. 从东方财富相关数据源拉取 A 股日线
2. 清洗成统一格式
3. 写入 ClickHouse

这版设计刻意保持简单，方便你先把链路跑通。

## 你需要理解的几个词

- `ETL`: 抽取、整理、入库
- `ODS`: 原始层，尽量少改动，主要用于留痕和排查问题
- `DWD`: 清洗后的正式分析层，给策略和查询直接用
- `ClickHouse`: 分析数据库，这里负责存和查

## 目录

```text
quant_etl_clickhouse/
├─ .env.example
├─ Dockerfile
├─ README.md
├─ requirements.txt
├─ docker-compose.etl.yml
├─ scripts/
│  └─ run_once.py
├─ sql/
│  ├─ 01_create_database.sql
│  └─ 02_create_tables.sql
└─ src/
   └─ quant_etl/
      ├─ config.py
      ├─ pipeline.py
      ├─ clickhouse_client.py
      ├─ extract/
      │  └─ eastmoney.py
      ├─ transform/
      │  └─ normalize.py
      └─ load/
         └─ clickhouse_loader.py
```

## 方案说明

这版只做 A 股日线，不做分钟线。

原因很简单：

- 日线更稳定
- 更容易验证 ETL
- 更适合你当前“先跑通技术链路”的阶段

数据流如下：

```text
AKShare -> Python 清洗 -> ClickHouse ODS -> ClickHouse DWD
```

## ClickHouse 表设计

会创建四样东西：

1. 数据库 `analytics`
2. 原始表 `analytics.ods_a_share_daily_raw`
3. 清洗表 `analytics.dwd_a_share_daily`
4. 视图 `analytics.vw_a_share_daily`

为了方便重复跑、少踩坑，这里 `DWD` 使用 `ReplacingMergeTree`。

你可以先简单理解成：

- 同一只股票同一天如果重复导入
- 新版本会覆盖旧版本

如果你不想自己写 `FINAL`，可以直接查视图 `quant.vw_a_share_daily`。

## 第一步：准备配置

把 `.env.example` 复制成 `.env`，然后按你的服务器实际情况修改：

```bash
cp .env.example .env
```

你最需要改的是：

- `CLICKHOUSE_HOST`
- `CLICKHOUSE_PORT`
- `CLICKHOUSE_USER`
- `CLICKHOUSE_PASSWORD`
- `A_SHARE_SYMBOLS`

根据你当前的 `docker-compose.yml`，默认推荐直接这样配：

```text
CLICKHOUSE_HOST=clickhouse
CLICKHOUSE_PORT=8123
CLICKHOUSE_DATABASE=analytics
CLICKHOUSE_USER=default
CLICKHOUSE_PASSWORD=
```

原因是你现有环境里：

- ClickHouse 服务名是 `clickhouse`
- 暴露的 HTTP 端口是 `8123`
- 默认数据库环境变量是 `analytics`
- Docker 网络名是 `bigdata-net`

如果你的 ETL 容器和 ClickHouse 在同一个 Docker 网络里，`CLICKHOUSE_HOST` 可以直接写成：

```text
clickhouse
```

如果不是同一个网络，才改成服务器 IP。

## 第二步：创建表

进入 ClickHouse 客户端后执行：

```sql
-- 先执行
sql/01_create_database.sql

-- 再执行
sql/02_create_tables.sql
```

如果你习惯直接进容器，可以在服务器上类似这样执行：

```bash
docker exec -it clickhouse-server clickhouse-client
```

然后把 SQL 内容贴进去执行。

## 第三步：本地直接运行

```bash
pip install -r requirements.txt
python scripts/run_once.py
```

## 第四步：用 Docker 跑

```bash
docker compose -f docker-compose.etl.yml up --build
```

这个 compose 文件只负责 ETL 容器本身，不会重复创建你的 ClickHouse。

它已经按你当前环境接入外部 Docker 网络：

```text
bigdata-net
```

所以前提是：

- 你的 ClickHouse 仍然挂在 `bigdata-net`
- ETL 项目在服务器上用 `docker compose` 单独启动

## 第五步：定时跑

先不要上 Airflow，第一版用 `cron` 就够了。

例如每天晚上 20:00 跑一次：

```cron
0 20 * * 1-5 cd /opt/quant-etl-clickhouse && docker compose -f docker-compose.etl.yml run --rm quant-etl
```

意思是：

- 周一到周五
- 晚上 20:00
- 运行一次 ETL

## 你现在最常改的地方

### 1. 股票列表

在 `.env` 里改：

```text
A_SHARE_SYMBOLS=600519,000001,601318
```

### 2. 时间范围

在 `.env` 里改：

```text
START_DATE=20230101
END_DATE=20241231
```

### 3. 复权方式

```text
ADJUST=qfq
```

你现在可以把它简单理解成“更适合画线和回测”的价格。

## 最简查询示例

查某只股票：

```sql
SELECT *
FROM analytics.vw_a_share_daily
WHERE symbol = '600519'
ORDER BY trade_date;
```

查最近 10 天：

```sql
SELECT symbol, trade_date, close
FROM analytics.vw_a_share_daily
WHERE symbol = '600519'
ORDER BY trade_date DESC
LIMIT 10;
```

## 当前边界

这版先不做：

- 全市场自动拉全量股票列表
- 分钟级历史数据
- Airflow 编排
- 实时流处理
- 多数据源切换

先把“拉一组股票日线并入库”跑通，后面再扩。

## 我建议你的下一步

把这套先部署到服务器，验证下面 3 件事：

1. 能连上 ClickHouse
2. 能拉到 1 只股票的日线
3. 能在 ClickHouse 里查到结果

这三件事一旦成立，你的 ETL 基础就搭起来了。
