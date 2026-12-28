# China futures exchange notices / 中国期货交易所公告

Free weekly snapshots of public notices from China's six futures exchanges, compiled by [China Exchange Circulars](https://chinaexchangecirculars.com/) from the official exchange websites. It also records every change we observe in margins, price limits, trading fees and position limits, contract by contract, since 12 October 2026.
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24667582.svg)](https://doi.org/10.5281/zenodo.24667582)

## English

Free public notice data from SHFE, INE, DCE, CZCE, GFEX and CFFEX, compiled
by [China Exchange Circulars (CEC)](https://chinaexchangecirculars.com/) from
the six exchanges' official websites, updated weekly.
See [CEC public data](https://chinaexchangecirculars.com/data/) and
[notices](https://chinaexchangecirculars.com/notices/).
Official exchange publications prevail; preserve their source links and dates.
Observed parameter-change history is public following the 2026-12-11 sales sunset.
See the [history page](https://chinaexchangecirculars.com/data/parameter-changes/).
Current whole parameter snapshots are excluded from this dataset.

### Files and public endpoints

Each row below has both `data/<name>.json` and `data/<name>.csv`.
The JSON retains the complete public response, including metadata and nested
fields. CSV contains only the indicated record array; it does not repeat the
top-level metadata. [openapi.json](openapi.json) is the supplied public CEC
OpenAPI 3.1 contract, captured on 2026-11-29 and extended for parameter history on 2026-12-11.

| Name | Public endpoint | CSV records | Initial count |
| --- | --- | --- | ---: |
| notices | [/data/notices.json](https://chinaexchangecirculars.com/data/notices.json) | `records` | 75 |
| announced-changes | [/data/announced-changes.json](https://chinaexchangecirculars.com/data/announced-changes.json) | `changes` | 1 |
| holiday-notices | [/data/holiday-notices.json](https://chinaexchangecirculars.com/data/holiday-notices.json) | `records` | 93 |
| change-dashboard | [/data/change-dashboard.json](https://chinaexchangecirculars.com/data/change-dashboard.json) | `changes` | 57 |
| parameter-changes | [/data/parameter-changes.json](https://chinaexchangecirculars.com/data/parameter-changes.json), [/data/parameter-changes.csv](https://chinaexchangecirculars.com/data/parameter-changes.csv) | `changes` | generated at update |

The first four initial snapshots are from 2026-11-29. These are source-defined windows, not
complete exchange histories; observation dates can precede the snapshot date.
The announced-changes feed explicitly covers only single-contract DCE
trading-margin clauses and is not comprehensive. The dashboard JSON also
keeps `latestIds`; its CSV contains change
cards only. Snapshot counts are not promises about future coverage.

### Fields

The OpenAPI contract explicitly lists the following record fields:

| Feed | Fields and meaning |
| --- | --- |
| notices | `id`: notice identifier; `url`: source URL; `exchange`: exchange code; `title`: official Chinese title; `published_date`: publication date; `body_text`: official Chinese body text; `official_url`: official source link. |
| holiday-notices | `exchange`, `year`, `holiday`: exchange/year/holiday; `kind`: `schedule` or `holiday-risk`; `published_date`: publication date; `title_zh`, `title_en`: titles; `url`, `url_zh`: CEC notice links; `official_url`: official source; `mo_url`: Markets Open exchange/year holiday calendar. |

For notices, the contract also declares `format` and `built_at` (strings),
`window` (object) and `records` (array). It declares only an object response
for the other feeds, without required record fields or detailed types.
The following describes the supplied public snapshot, not additional OpenAPI
guarantees:

| Feed | Observed structure |
| --- | --- |
| announced-changes | `format`, `as_of_date`, `scope`, `changes`; each change has `exchange`, `product`, `contract`, `field`, `unit`, `previous`, `announced`, `published_date`, `effective_date`, `effective_boundary`, `status`, `latest_parameter_date`, `latest_parameter_value`, `notice_url`, `official_url`, `qualification`. These identify the announced change, its values/units, effective boundary, later observation and source qualifications. `decimal_ratio` values use 0.1 for 10%. |
| holiday-notices | `format`, `generated_at`, `count`, `records`. |
| change-dashboard | `format`, `builtAt`, `window`, `changes`, `latestIds`. Change cards contain `noticeId`, `exchange`, `title`, `topic`, `topicLabel`, `publishedDate`, `effective`, `scope`, `summary`, `qualification`, `reading`, `noticeUrl`, `officialUrl`, `evidenceQuotes`, `limitations`, `id`, `productKeys`, `metrics`. `effective` and `reading` are objects; `evidenceQuotes`, `productKeys`, `metrics` are arrays. |

Source spelling, exchange-code case, relative URLs, nulls and nested values
are preserved in JSON. CSV uses UTF-8, source field names, JSON text for nested
objects/arrays, and empty cells for null or absent values; consult JSON when
those distinctions matter. Additional record fields are retained automatically.

### Updates, license and citation

`parameter-changes.json` / `.csv` contain the full observed event history since
**2026-10-12**, refreshed with the site's existing daily builds and archived here
weekly. This is not a complete legal rule-change history; `trade_date` is the
observation trading date, not an inferred effective date. New observations and
rule/scope updates can appear without a numerical change. Null is not zero.
Its JSON metadata is `format: cec-parameter-changes/v1`, `builtAt`, `coverage`
(`from`, `through`, `exchanges`), `license` and `changes`.

The fixed CSV order is:

`id trade_date previous_date exchange product contract field unit old new old_value new_value detail fee_basis old_fee_basis new_fee_basis source_url notice_url`

| History fields | Meaning |
| --- | --- |
| `id` | `pc-` + SHA-256 of the JSON tuple [uppercase exchange, uppercase contract, field, trade_date]; stable when values or input order change. |
| `trade_date`, `previous_date` | Observation trading date and prior observation date. |
| `exchange`, `product`, `contract`, `field` | Exchange, product/contract code and changed parameter (position limits, margins, price limits, fees/basis or trading limits). |
| `unit` | `decimal_ratio` (0.1 = 10%), `CNY_per_lot`, `lots`, `fee_basis`, `basis_transition`, `unknown`, or `see_detail` for position rules with mixed lots/percent. |
| `old`, `new` | Numeric scalar or null; fee_basis changes use strings. Objects use null here. |
| `old_value`, `new_value`, `detail` | Readable object summaries and typed flattened object leaves in `detail.old` / `detail.new` (dot paths), including rule scope/units; internal collection metadata is omitted. CSV encodes detail as JSON. |
| `fee_basis`, `old_fee_basis`, `new_fee_basis` | Fee basis (`ratio` / `per_lot`) and each side's basis; non-fee rows use null. A basis change must not be read as a same-unit numerical comparison. |
| `source_url` | Official URL taken verbatim from the supplied current source list; dated links are not historical receipts. |
| `notice_url` | CEC notice link only for an unambiguous exact announced-change match on exchange, product, contract, field, unit, date and both values; otherwise empty. |

Rows sort by descending trade_date then ID. Unlike the other feeds, the history
CSV has strictly fixed columns; unknown fields require an explicit schema update.

The included workflow is configured for Mondays at 03:17 UTC. It creates a
commit, `vYYYY.MM.DD` tag and GitHub Release only if data files change. Identical
inputs do not rewrite files. The repository snapshot is weekly even when CEC
publishes more frequently. Zenodo archiving requires the repository integration
to be enabled before a GitHub Release is created.

The compilation and repository contents use [CC BY 4.0](LICENSE).
Attribute Bruce Wang and CEC, retain source/license links and indicate changes.
This license grants no additional rights to third-party exchange publications.

> Wang, Bruce. China futures exchange notices / 中国期货交易所公告.
> China Exchange Circulars. Zenodo. https://doi.org/10.5281/zenodo.24667582. CC BY 4.0.

`10.5281/zenodo.24667582` is the concept DOI and always resolves to the latest weekly version.
Each weekly release also gets its own version DOI on Zenodo; cite that one
for an exact snapshot. See [CITATION.cff](CITATION.cff) and [.zenodo.json](.zenodo.json).

## 中文

本数据集免费提供上期所（SHFE）、上海国际能源交易中心（INE）、大商所（DCE）、
郑商所（CZCE）、广期所（GFEX）和中金所（CFFEX）的公开公告数据，来自六所官网，
经 [CEC 中国期货交易所公告](https://chinaexchangecirculars.com/) 整理，每周更新。
另收录 2026-10-12 以来逐合约的保证金、涨跌停板、手续费和持仓限额变更，每条有日期、旧值和新值。
可查看 [CEC 公开数据](https://chinaexchangecirculars.com/data/)和
[公告](https://chinaexchangecirculars.com/notices/)。以交易所官方公告为准，复用时保留来源链接和日期。
2026-12-11 停售后，[参数变更历史](https://chinaexchangecirculars.com/zh/data/parameter-changes/)公开；本数据集仍不含整张当前参数快照。

### 文件与字段

上表五类数据分别为公告（notices）、已宣布的变化（announced-changes）、
节假日公告（holiday-notices）、变化看板（change-dashboard）、参数变更历史（parameter-changes），均提供同名 JSON 和 CSV。
前四类初始副本日期为 2026-11-29，记录数依次为 75、1、93、57。
JSON 保留公开响应的全部字段、嵌套结构和元数据；CSV 只导出上表指定的记录数组。
变化看板 JSON 保留 `latestIds`，CSV 仅含变化卡片。
这些是来源定义的时间窗口，并非全部历史；数据观察日期可能早于副本日期。
已宣布变化的来源明确限定为大商所单合约交易保证金条款，覆盖不全面。

字段以上附 [OpenAPI 契约](openapi.json) 为准：公告字段为标识 `id`、来源链接 `url`、
交易所 `exchange`、中文标题 `title`、发布日期 `published_date`、中文正文 `body_text`、
官方链接 `official_url`；节假日公告字段为交易所/年份/节日 `exchange/year/holiday`、
类别 `kind`（`schedule` 或 `holiday-risk`）、发布日期 `published_date`、
中英标题 `title_zh/title_en`、CEC 链接 `url/url_zh`、官方链接 `official_url`、
Markets Open 该所年历链接 `mo_url`。

OpenAPI 对另外两类只声明对象响应，未规定记录字段和细化类型；英文表格完整列出
本次公开副本中观察到的字段，不把它们冒充为契约保证。
已宣布变化包含合约、字段、单位、前值/宣布值、生效日期/边界、后续观察和来源限定；
`decimal_ratio` 中 0.1 表示 10%。看板变化卡片包含主题、摘要、生效信息、来源与限制。
JSON 保留原字段拼写、交易所大小写、相对链接、空值及嵌套内容；CSV 为 UTF-8，
嵌套值写为 JSON 文本，空值或缺失值为空单元格，需要区分时使用 JSON。

### 更新、许可与引用

`parameter-changes.json` / `.csv` 自 **2026-10-12** 起保留全量逐次观测历史，
网站随现有日常构建更新，数据集每周归档。观测交易日不是推断的规则生效日，
也不代表全部规则变化；规则范围更新、新合约首次出现也可能形成记录。空值不等于零。
JSON 顶层含格式、构建时间、起止日和交易所 coverage、许可及 changes 数组。
固定 CSV 列顺序见上；`id` 由交易所、合约、字段、trade_date 的 JSON 元组作 SHA-256，
前缀 pc-。`trade_date/previous_date` 为本次/前次观测日期；exchange/product/contract/field
为交易所、品种、合约、参数字段。`old/new` 保留数字或空值（fee_basis 为字符串）；
对象改用 `old_value/new_value` 可读摘要及 `detail.old/new` 点路径展开，数值仍为数字，
同时保留限仓规则范围和单位，不含内部采集元数据。CSV 中 detail 为 JSON 文本。
unit 的 decimal_ratio 表示 0.1=10%，CNY_per_lot 为元/手，lots 为手；限仓见详情中的
lots/percent，手续费基准变化标 basis_transition，未知基准不猜。
fee_basis 及 old_fee_basis/new_fee_basis 分别说明费用基准及前后基准；非费用行为空。
source_url 原样取自当前提供的官方来源表，带日期链接不表示该历史的原始凭证；
notice_url 仅在交易所、品种、合约、字段、单位、日期及前后数值均严格匹配公开预告时填写，
否则留空。按交易日倒序、ID 升序排列。历史 CSV 不自动增加未定义列。

所附 workflow 配置为每周一 UTC 03:17 更新；仅数据文件变化时提交、打
`vYYYY.MM.DD` 标签并创建 GitHub Release。相同输入不会重写文件。
CEC 自身更新可更频繁，本仓库仅为周度快照。
Zenodo 须先开启仓库集成，再创建 Release 才能自动归档。
Zenodo DOI：[10.5281/zenodo.24667582](https://doi.org/10.5281/zenodo.24667582)

汇编及仓库内容采用 [CC BY 4.0](LICENSE)，请署名 Bruce Wang 与 CEC，保留来源、
许可证链接并注明修改；该许可不为第三方交易所材料另行授予权利。
引用格式见上方模板及 [CITATION.cff](CITATION.cff)。`10.5281/zenodo.24667582` 是概念 DOI，始终指向最新周版；
每个周版在 Zenodo 上另有版本 DOI，引用具体快照时请用版本 DOI。
