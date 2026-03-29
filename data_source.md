# 数据源汇总

## 1. Vault Hunter — DeFi Vault 数据源

### 核心免费数据源

#### DeFiLlama
- **URL**: `https://yields.llama.fi` / `https://api.llama.fi`
- **数据**: ~10,000+ 池子的 APY（apyBase、apyReward）、TVL、IL 风险标记（il7d）、统计字段（mu、sigma）、历史趋势（/chart/{pool}）
- **免费**: 完全免费，无需 API key
- **格式**: REST API
- **关键端点**:
  - `/pools` — 全部池子数据
  - `/chart/{pool}` — 单池历史趋势
- **备注**: 覆盖 5,000+ 协议，是最佳起点，可覆盖 90%+ 需求

#### Beefy API
- **URL**: `https://api.beefy.finance`
- **数据**: APY 拆解（交易 APR / 质押 APR / vault APR / 费用）、结构化风险标记（risks 对象）、vault 退役原因（含 exploit）
- **免费**: 完全免费，无需 API key
- **格式**: REST API
- **关键端点**:
  - `/apy/breakdown` — APY 分项拆解
  - `/vaults` — vault 列表及风险信息
- **备注**: 风险标记和 APY 拆解是独有数据

#### Yearn yDaemon
- **URL**: `https://ydaemon.yearn.fi`
- **数据**: 净/毛/远期 APR、风险评分数组、策略债务分配、费用明细
- **免费**: 完全免费
- **格式**: REST API
- **更新频率**: 价格 30s，APY 10min
- **备注**: 已标记为 legacy，后续产品为 Kong（自托管 GraphQL）

#### Pendle API
- **URL**: `https://api-v2.pendle.finance`
- **数据**: 隐含收益率（固定利率）、PT/YT 定价、小时级历史时序数据
- **免费**: 免费，使用 computing-unit 计量
- **格式**: REST API
- **备注**: 隐含收益率数据为独家

#### Morpho API
- **URL**: `https://api.morpho.org/graphql`
- **数据**: Vault 分配、策展人数据、供应/借贷 APY、奖励活动利率
- **免费**: 免费，限 5,000 requests / 5 minutes
- **格式**: GraphQL

#### Curve API
- **URL**: `https://api.curve.finance/v1`
- **数据**: 池 APY、交易量、Gauge CRV 奖励、隐藏/异常池列表
- **免费**: 免费，有 Swagger 文档
- **格式**: REST API

### 链上 / 子图数据源

#### The Graph 子图
- **URL**: `https://thegraph.com`
- **数据**: Aave、Compound、Uniswap、Curve 等的标准化数据（Messari 维护统一 schema）
- **免费**: 去中心化网络 100,000 次免费查询/月，之后按查询付费（~$0.00004/次）
- **格式**: GraphQL
- **备注**: 托管服务正在下线，推荐使用去中心化网络

#### 链上 RPC 直读
- **数据**: ERC-4626 vault 的 `totalAssets()`、`convertToAssets()` 实时 TVL 和 share price
- **免费**: 取决于 RPC 提供商（Alchemy/Infura/QuickNode 均有免费额度）
- **格式**: JSON-RPC
- **备注**: 适合实时异常检测和验证

### 付费数据源（非必需）

#### Zapper
- **URL**: `https://build.zapper.xyz`
- **价格**: $99-$499/月
- **格式**: GraphQL
- **备注**: 更适合投资组合追踪，非 vault 分析首选

#### DeBank Cloud
- **URL**: `https://cloud.debank.com`
- **价格**: 按 credit 付费
- **备注**: 更适合钱包维度查询

### 推荐方案
以 **DeFiLlama** 为主数据层，用 **Beefy**（风险/拆解）、**Pendle**（隐含收益率）、**Morpho**（分配数据）做补充，链上 RPC 做实时异常检测。

---

## 2. Perp Insider — CEX 合约数据源

### 交易所原生 API（免费）

#### Binance
- **URL**: `https://fapi.binance.com`
- **数据**: Funding rate（当前+历史）、OI（当前+历史，含 USD 计值）、全局多空账户比、头部交易者多空持仓比、Taker 买卖比（CVD 原始数据）、期现价差（premiumIndex）
- **免费**: 市场数据免费，无需 API key
- **格式**: REST API + WebSocket
- **关键端点**:
  - `/fapi/v1/fundingRate` — 历史 funding rate
  - `/fapi/v1/openInterest` — 当前 OI
  - `/futures/data/openInterestHist` — 历史 OI
  - `/futures/data/globalLongShortAccountRatio` — 多空账户比
  - `/futures/data/topLongShortPositionRatio` — 头部交易者多空比
  - `/futures/data/takerlongshortRatio` — Taker 买卖比
  - `/fapi/v1/premiumIndex` — 期现价差
  - WebSocket `!forceOrder@arr` — 实时清算流
- **备注**: REST 清算端点 `allForceOrders` 目前维护中，请用 WebSocket

#### Bybit
- **URL**: `https://api.bybit.com/v5`
- **数据**: Funding history、OI（5min-1D 区间）、账户买卖比
- **免费**: 市场数据免费
- **格式**: REST API + WebSocket
- **备注**: 清算数据仅 WebSocket，无头部交易者持仓比端点

#### OKX
- **URL**: `https://okx.com/api/v5`
- **数据**: Funding rate（含溢价、上下限）、"Rubik"分析套件（OI+成交量历史、多空账户比、头部交易者比率、Taker 分品种成交量）
- **免费**: 免费
- **格式**: REST API
- **备注**: 单次响应数据最丰富

#### Bitget
- **URL**: `https://api.bitget.com/api/v2`
- **数据**: Funding rate（含 interval 元数据）、OI
- **免费**: 免费
- **格式**: REST API
- **备注**: 分析端点较少

### 聚合平台（付费）

#### Coinglass
- **URL**: `https://www.coinglass.com`
- **数据**: 聚合清算数据（10+ 交易所）、**清算热力图**（即将被清算的价位集群）、**OI 加权 funding rate**、交易所资金流
- **价格**: ~$49/月
- **格式**: REST API
- **备注**: 清算热力图和 OI 加权 funding 为独家数据

#### Coinalyze
- **URL**: `https://coinalyze.net`
- **数据**: **预计算 CVD**（Cumulative Volume Delta）、OI 加权 funding、聚合 OI/清算
- **价格**: ~$29/月
- **格式**: REST API
- **备注**: 预计算 CVD 为最佳来源

#### Laevitas
- **URL**: `https://app.laevitas.ch`
- **数据**: 基差/期限结构分析、期权分析
- **价格**: ~$49/月
- **格式**: REST API
- **备注**: 专业级衍生品分析

#### Velo Data
- **URL**: `https://velodata.app`
- **数据**: 年化基差、CVD、OI 加权 funding
- **价格**: ~$49/月
- **格式**: REST API

#### CryptoQuant
- **URL**: `https://cryptoquant.com`
- **数据**: **交易所资金流**（标记钱包追踪）、鲸鱼仓位分析、**预估杠杆率**
- **价格**: ~$39/月
- **格式**: REST API
- **备注**: 独有的链上+衍生品结合分析

#### Glassnode
- **URL**: `https://glassnode.com`
- **数据**: 链上+宏观衍生品分析
- **价格**: ~$799/月（Professional）
- **备注**: 价格偏高，更适合深度研究而非实时推送

#### Tardis.dev
- **URL**: `https://tardis.dev`
- **数据**: Tick 级历史数据回放（订单簿、成交、清算）
- **价格**: ~$49/月
- **备注**: 适合回测 CVD 策略

### 数据覆盖总结

| 数据维度 | 最佳免费来源 | 最佳付费来源 |
|---------|------------|------------|
| Funding Rate | Binance / OKX / Bybit API | Coinglass（聚合） |
| Open Interest | Binance API（有 USD 计值） | Coinglass / Coinalyze |
| 清算数据 | 交易所 WebSocket | Coinglass（聚合+历史） |
| 多空比 | Binance API（变体最多） | Coinglass（多交易所） |
| 基差/期现价差 | Binance premiumIndex | Laevitas（期限结构） |
| CVD | Binance aggTrades（需自算） | **Coinalyze**（预计算） |
| 清算热力图 | 无免费来源 | **Coinglass**（唯一可靠来源） |
| 交易所资金流 | 无免费来源 | **CryptoQuant** |
| 鲸鱼仓位 | Binance 头部交易者比率 | **CryptoQuant** / Nansen |
| OI 加权 Funding | 可从交易所 API 自算 | **Coinglass** / **Coinalyze** |

### 推荐成本方案
- **$0/月**: 交易所原生 API 覆盖 funding、OI、多空比、基差、原始 CVD
- **+$29/月 Coinalyze**: 预计算 CVD + 聚合视图
- **+$49/月 Coinglass**: 清算热力图 + OI 加权 funding
- **+$39/月 CryptoQuant**: 交易所资金流 + 鲸鱼追踪
- **总计 ~$117/月** 覆盖全部 10 个维度

---

## 3. DEX Shark — 链上 DEX 合约数据源

### 协议原生 API

#### Hyperliquid API
- **URL**: `https://api.hyperliquid.xyz`
- **数据**: 钱包级仓位（资产/规模/入场价/杠杆/未实现 PnL/清算价）、交易历史（userFills）、funding 历史、清算事件、订单簿快照、K 线数据、保证金和账户价值、Vault 仓位和跟随者数据
- **免费**: 完全免费，无需 API key
- **格式**: REST API（POST `/info`）+ WebSocket（`wss://api.hyperliquid.xyz/ws`）
- **限频**: ~1200 req/min（20/sec）
- **关键端点**:
  - `{"type": "clearinghouseState", "user": "0x..."}` — 钱包完整仓位和保证金
  - `{"type": "userFills", "user": "0x..."}` — 交易历史
  - `{"type": "metaAndAssetCtxs"}` — 全市场元数据、funding rate、OI
  - WebSocket 订阅: `trades`、`l2Book`、`userFills`、`userFundings`、`liquidations`
- **备注**: Hyperliquid 运行自有 L1 链，数据全链上但通过中心化 API 访问，无 EVM 子图

#### dYdX v4 Indexer
- **URL**: `https://indexer.dydx.trade/v4`
- **数据**: 子账户仓位（规模/入场价/未实现 PnL）、历史成交、funding 支付、**每日 PnL 历史**、清算订单、订单簿、K 线
- **免费**: 免费，无需 API key
- **格式**: REST API + WebSocket（`wss://indexer.dydx.trade/v4/ws`）
- **限频**: ~100 req/10s per IP
- **关键端点**:
  - `/v4/addresses/{address}/subaccountNumber/{n}/perpetualPositions` — 仓位
  - `/v4/addresses/{address}/subaccountNumber/{n}/fills` — 成交
  - `/v4/addresses/{address}/subaccountNumber/{n}/historicalPnl` — 每日 PnL
  - `/v4/liquidations/perpetualMarket/{market}` — 清算事件

#### GMX Subgraph
- **URL**: The Graph 子图 + `https://stats.gmx.io`
- **数据**: 仓位增加/减少/清算事件、交易历史、费用、OI、钱包 PnL（从事件推导）
- **免费**: The Graph 免费 10 万次/月
- **格式**: GraphQL
- **关键查询**:
  - `trades(where: {account: "0x..."})` — 钱包全部交易
  - `liquidatedPositions` — 清算事件
  - `positions(where: {account: "0x..."})` — 当前仓位
- **备注**: GMX v2（Synthetics）使用不同合约结构和子图

#### Vertex Protocol
- **URL**: `https://archive.prod.vertexprotocol.com/v1`
- **数据**: 子账户仓位和余额、历史成交、funding 支付、清算事件、市场汇总（OI/成交量）、PnL 快照
- **免费**: 免费，无需 key
- **格式**: REST API（JSON-RPC 风格 POST）+ WebSocket
- **限频**: ~10 req/sec

#### Gains Network (gTrade)
- **数据**: 交易开启/关闭事件、仓位规模/杠杆/抵押品、清算事件、单笔 PnL
- **格式**: GraphQL 子图（Polygon + Arbitrum）
- **免费**: The Graph 免费额度内

#### Synthetix Perps
- **数据**: 仓位修改事件（开/调/关）、清算事件、funding 累计、钱包仓位历史
- **格式**: GraphQL 子图（Optimism + Base）
- **备注**: Kwenta 和 Polynomial 作为前端可能有更清洁的数据子图

### 区块链数据平台

#### Dune Analytics
- **URL**: `https://dune.com`
- **数据**: 全部 EVM 链 + Solana 的原始和解码链上数据，社区预建仪表盘（GMX/Hyperliquid/dYdX/Gains/Synthetix 等），自定义 SQL 查询
- **免费**: Web UI 免费（2,500 credits/月）；API 需 Plus 计划 $349/月
- **格式**: SQL + REST API
- **备注**: 最灵活的自定义分析工具，但查询可能耗时数分钟，适合批量分析

#### Flipside Crypto
- **URL**: `https://flipsidecrypto.xyz`
- **数据**: 30+ 链的解码数据，含 perps 专用解码表（`arbitrum.gmx.*`、`optimism.synthetix.*`）
- **免费**: 免费 5,000 查询秒/月，含 API 访问
- **格式**: SQL + Python/JS SDK
- **价格**: Pro $49/月（50K 查询秒）

### 智能钱包 / 鲸鱼追踪平台

#### Arkham Intelligence
- **URL**: `https://platform.arkhamintelligence.com`
- **数据**: 实体标记钱包（基金/鲸鱼/协议）、跨链交易追踪、投资组合追踪、Hyperliquid 仓位追踪、大额转账提醒
- **免费**: 有限免费 API（需 Arkham 账户），完整 API 需 ARKM 质押或企业计划
- **格式**: REST API + Web UI
- **备注**: 钱包身份识别最强

#### Nansen
- **URL**: `https://nansen.ai`
- **数据**: Smart Money 钱包标签、钱包画像+历史表现、DEX 交易活动、Token 流向、Perps 仪表盘
- **价格**: $150/月起（Analyst）；API $1,500+/月
- **备注**: 行业标准的 smart money 标签，价格较高

#### DeBank Cloud API
- **URL**: `https://cloud.debank.com`
- **数据**: 100+ 链 + 10,000+ 协议的钱包投资组合，含 perps 仓位（GMX/Gains 等的持仓/PnL/抵押品）
- **价格**: 按调用付费（仓位查询 ~$0.02/次），最低充值 ~$200
- **限频**: 100 req/sec
- **关键端点**: `user/complex_protocol_list` — 返回跨协议 perps 仓位

#### Copin.io
- **URL**: `https://copin.io`
- **数据**: **跨 DEX perps 交易员排行榜**、钱包级 PnL（跨 Hyperliquid/GMX/Kwenta/Vertex/Gains/dYdX 等）、持仓历史（入场/出场/规模/杠杆/PnL）、交易员统计（胜率/平均杠杆/最大回撤）
- **免费**: Web UI 免费，API 半公开（可逆向）
- **备注**: 最贴合 DEX Shark 需求的现成工具

#### Hypurrscan
- **URL**: `https://hypurrscan.io`
- **数据**: Hyperliquid 专用浏览器——仓位历史、PnL、交易历史、鲸鱼排行榜
- **免费**: 完全免费
- **备注**: Hyperliquid 的"区块浏览器"

### 监控 / 提醒服务

#### Cielo Finance
- **URL**: `https://cielo.finance`
- **数据**: 钱包级交易监控、多链 feed、perps 交易筛选、Telegram/Discord 提醒
- **免费**: 免费额度可追踪有限数量钱包

### 链上直读 / RPC

#### 直接 RPC + Event Logs
- **数据**: EVM perps 协议的完整实时钱包级数据
- **事件示例**:
  - GMX v2: `PositionIncrease`、`PositionDecrease`、`OrderExecuted`、`PositionLiquidated`
  - Gains: `TradeOpened`、`TradeClosed`、`TradeLiquidated`
  - Synthetix Perps: `PositionModified`、`PositionLiquidated`、`FundingRecomputed`
- **RPC 提供商**: Alchemy（300M CU/月免费）、QuickNode、Infura（100K req/天免费）
- **备注**: 最精细、最实时，但需自建索引器

### 数据覆盖总结

| 用途 | 最佳来源 |
|-----|---------|
| Hyperliquid 钱包追踪 | Hyperliquid API、Copin.io、Arkham、Hypurrscan |
| GMX 钱包追踪 | GMX Subgraph、Copin.io、DeBank、Dune |
| dYdX 钱包追踪 | dYdX Indexer、Copin.io |
| 跨协议 PnL | Copin.io、DeBank Cloud、Dune |
| Smart Money 识别 | Arkham（实体标签）、Copin.io（绩效排名）、Nansen |
| 清算数据 | 协议原生 API、Coinglass、Dune |
| 实时大额交易提醒 | Hyperliquid WS、RPC 事件订阅、Cielo Finance |
| 自定义分析 | Dune Analytics、Flipside Crypto |

### 推荐零成本起步组合
- **Hyperliquid API** — 最佳单协议数据，完全免费
- **Copin.io** — 跨协议交易员分析，免费
- **The Graph 子图** — GMX / Synthetix / Gains 数据
- **Dune Analytics** — 自定义查询（Web UI 免费）
