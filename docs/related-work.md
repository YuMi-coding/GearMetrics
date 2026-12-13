# GearMetrics | 二手相机保值研究综述

**2026-12-12 · v0.9.0 快照 · 23 项来源 · 定向范围综述**

**Research question.** Do hardware capabilities improve predictions of real resale retention for unseen camera families, conditional on age, launch price, brand and replacement status?

**Summary.** Existing work covers hedonic camera prices, innovation shocks, inflation-adjusted launch prices and resale rankings. In the 40-body dealer sample, adding near-full-width 4K high-frame-rate capture reduces leave-line-out MAE by 0.020 percentage points. Reclassifying two successors reverses that gain. Prospective, channel-specific validation is the next test. No causal effect or user demand is established.

## 1　先回答最初的问题

给 Canon R6 II 找合理价、解释 Sony A7S III 为什么保值、预测下一代发布后旧机跌多少，需要三种证据。把三件事混起来，会让一个好用的报价查询看起来像因果研究。

| 要回答的问题 | 合适的观察单位与对照 | 目前的证据 |
|---|---|---|
| 同成色的 R6 II 卖多少钱 | 同地区、时间、成色、配件与渠道的单笔交易或报价分布 | 能比较渠道的汇总价格，尚不能精确匹配个体 |
| 哪些规格有额外预测力 | 整条未参与训练的产品线，比较加规格前后的误差 | 能做探索性检验。两个候选特征的增益都不稳定 |
| 新机发布让旧机多跌了多少 | 同期可比旧机，在公告前后的真实观察 | 缺足够长的独立历史和多个独立事件 |

建议将项目定位为**开放、可复核的相机残值预测基准**。公开的研究价值在于把假设、来源、失败案例和样本外误差放在一起。当前证据支持开展这项实验，不能证明首创、用户规模或付费意愿。

## 2　相机研究已经做到哪一步

下表的左两列概括原研究，最后一列为本项目的判断。链接直达来源。学术条目依据可访问的摘要、工作论文或统计表，未复现外部原始回归。

| 来源 | 已有工作 | 对 GearMetrics 的含义和局限 |
|---|---|---|
| [Fehder、Nelling、Trester，2009，Innovation and price](https://www.tandfonline.com/doi/abs/10.1080/00036840701222488) | 用比价网站的数码相机价格做特征回归，发现创新冲击前已有价格调整，之后仍有反应 | 与我们的假设最接近。特征定价和创新冲击都有先例，报价反应不能直接外推到当代二手成交 |
| [Winker 与 Rippin，2005，德国数码相机](https://www.econstor.eu/bitstream/10419/23942/1/2005-005E.pdf#page=3) | 在数码相机上研究特征回归与质量调整 | 可借鉴规格标准化。统计价格指数与单台机器转售价的目标不同 |
| [美国 BEA，相机价格指数的质量调整](https://www.bea.gov/sites/default/files/papers/WP2005-1.pdf#page=3) | 对同一类商品比较不同质量调整方法 | 把调整方法列为敏感性分析。一般 CPI 只衡量购买力变化 |
| [日本统计局，2024 年 CPI 年报附录 7](https://www.e-stat.go.jp/stat-search/file-download?fileKind=2&statInfId=000040263685#page=4) | 2024 年 12 月相机方程覆盖上市 48 个月内的机型，含像素、感光元件和套装镜头等变量 | 可借用变量字典。直接套用会遗漏老机，并混淆裸机与套装 |
| [Lou、Prentice、Yin，2008，Product Ageing](https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID1294926_code253618.pdf?abstractid=1294926) | 研究美国数码相机需求，指出遗漏产品年龄会扭曲弹性和技术进步估计 | 上市年龄应进入基线。产品上市年限和某台机身的磨损需分开 |
| [みんなのカメラ，日本市场成交研究](https://www.minnacamera.com/mags/2177) | 以平均交易价对照含税上市价。镜头平均保值率 66.9%，剔除 GR IV 后机身为 57.7% | 直接覆盖二手保值率。两组年龄、选样和异常值处理不同，9.2 个百分点不能解释为镜头的因果优势 |

### 可以从其他耐用品借什么

| 研究 | 可迁移的结论或设计 | 不宜照搬的部分 |
|---|---|---|
| [Rosen，1974，Hedonic Prices and Implicit Markets](https://www.journals.uchicago.edu/doi/10.1086/260169) | 把产品看作特征组合，估计条件价格关系 | 单个系数无法单独识别消费者偏好或升级收益 |
| [Makov 等，二手智能手机，Journal of Industrial Ecology](https://onlinelibrary.wiley.com/doi/10.1111/jiec.12806) | 分析约 50 万条 eBay 苹果和三星已售记录。品牌与经济寿命相关，部分看似耐用的规格作用有限 | 应控制品牌、成色并检验增量。手机估计值不能用于相机 |
| [Nakavachara 与 Saengchote，2017，PIER 66](https://www.pier.or.th/en/dp/066/) | 泰国逾 32 万条二手 iPhone 挂牌未显示新品上市后降价速度加快 | 把零效应列为有效结果。斜率未变仍可能有一次性跳跌或提前调整 |
| [Why Do Computers Depreciate?，NBER 10831](https://www.nber.org/papers/w10831) | 拆分重置成本变化、技术过时、初始折损和年龄相关折旧 | 要收集当期替代新品价格。仅有首发价与二手价无法完成分解 |
| [Lacetera、Pope、Sydnor，NBER 17030](https://www.nber.org/papers/w17030) | 大规模二手车批发交易显示里程整数阈值附近的价格变化 | 可检验快门数阈值。电子快门、读数缺失和视频使用削弱其磨损代理能力 |

两个相似的研究结果可以并存。创新前后价格逐渐变化，和上市后跌速没有明显增加，在统计上并不矛盾。设计事件研究时要预先区分**公告前趋势、公告当期水平变化、之后斜率变化**。

## 3　现有软件、市场数据与复用边界

以下按公开方法页、界面或仓库说明比较。没有独立审计平台交易流水或验证其内部过滤器。

| 来源 | 实际指标或可用材料 | 建议用途与限制 |
|---|---|---|
| [Should You Buy This Camera，方法 1.1–2.3](https://shouldyoubuythiscamera.com/reports) | 最新二手最低价除以名义 MSRP，按发布年份算几何年化折旧 | 最直接的产品基线。最低价受库存量影响，年化假定匀速复合变化 |
| [MPB Used Camera Gear Price Index](https://www.mpb.com/en-us/price-index) | 100 款机身与镜头，按交易量固定权重的 Laspeyres 指数，每半年调整样本和权重 | 比较整体行情。用作控制时检查目标机身权重、地区和换篮日期 |
| [Digicam Atlas](https://digicamatlas.com/stories/digicam-launch-prices/) | 52 台便携机，来源可追溯的首发价、CPI-U 和 CC BY 4.0 CSV | 可核对通胀换算流程。只有首发价，机型范围不同 |
| [Used Camera Hub](https://usedcamerahub.com/methodology) | 30 天中位数，低于 8 笔转 90 天，再不足显示挂牌。经销商下架推断售出，eBay 另行确认 | 保存来源类别与实际窗口。退出库存可能来自撤单，混合指标会随渠道权重变动 |
| [cameraprice.watch](https://cameraprice.watch/method/) | 七个 eBay 市场，90 天汇总、滚动 30 天曲线，样本稀少时跨市场汇总 | 记录地区与回退标记。美国单市场不能混入多国汇总，成交标签仍有误差 |
| [Kannmu 中文查询](https://kannmu.com/tools/camera-prices/zh/) | 界面区分美国 eBay、闲鱼成交、闲鱼挂牌和历史档案 | 可作为跨市场口径检查入口，标签本身无法验证最终支付金额 |
| [日本中古相场比较](https://kakakuhikakuonline.com/resale/) | 同状态日中位数，比较一段时间首尾，机型间窗口可不同 | 适合观察短期走势。分母是期初二手价，用它无法直接复现首发保值率 |
| [usefulHQ Used Price Index，GitHub](https://github.com/ryzendigo/usefulhq-used-price-index) | 最低一口价，连续两天共同样本，截尾几何平均 | 可借鉴构造同款报价指数。公开汇总数据不能还原逐笔成交 |
| [Camera-Market，GitHub](https://github.com/FHDth03/Camera-Market) | Python CLI、相机规格 CSV、筛选与可视化 | 可参考探索流程。仓库说明未展示逐期同款成交验证 |
| [Used Tech Radar，GPU](https://usedtechradar.com/used-gpu-price-index) | 美国 eBay 正常工作显卡固定价挂牌的每日中位数 | 参考拆包、故障品过滤和日度聚合。挂牌不能充当成交 |

上线前逐来源记录获取时间、许可、可否再分发、字段定义与历史修订。数据公开可读不等于允许批量再发布。没有明确授权的来源优先发布数据字典、处理代码和可再分发的测试输入。上表没有证明任何服务存在稳定的批量接口。

## 4　用 v0.9.0 的冻结数据检验假设

本节数字来自离线 Python 重跑和逐行统计。价格均为快照值。以 2026 年 11 月 CPI-U 作为 12 月快照的代理，公告月作为起点。实质保值率为

```text
real_MSRP = launch_MSRP × CPI_base / CPI_announcement
retention_pp = 100 × observed_price / real_MSRP
```

一般物价上涨会抬高折算后的历史首发价。实际买家若以折扣入手，其持有成本应另用实付价计算。短期面板保留名义价格。建议并行建模 log 二手价，把 log 实质首发价作为自由系数，检查分母与解释变量共用 MSRP 造成的机械相关。

### 4.1　A7S III 是提出假设的样本

40 款无反，按产品线整体留出。训练折内先拟合年龄曲线，再用实际首发价的对数、品牌和是否被取代等变量预测残差。表中误差单位为保值率百分点，越小越好。右列仅将 Canon EOS R 与 RP 改为已有功能后继机。

| 规格组合 | 原定义 MAE | 原定义 RMSE | 功能后继定义 MAE |
|---|---:|---:|---:|
| 基线 | 4.9365 | 6.3031 | 4.6050 |
| 加近全宽 4K 100/120p | 4.9161 | 5.9125 | 4.6676 |
| 加双 CFexpress | 5.0024 | 6.1546 | 4.7031 |
| 两项都加 | 5.0852 | 6.2007 | 4.8882 |

- 加视频特征后，A7S III 的绝对误差从 15.49 降到 11.53，仍明显低估。40 款中刚好 20 款改善，R6 III 则恶化 7.71。平均改善 0.0204，换后继定义后恶化 0.0626。变化的是**预测增益方向**，没有估计硬件的因果效应。RMSE 更重视大误差，结论应随预先选择的损失函数解释。
- 先观察到 A7S III 偏差才提出视频假设，留出产品线仍不能撤销假设筛选。下一批新机型才是独立检验机会。两种后继定义也不能按这次误差挑赢家。
- 两项都没有、仅视频、仅双 CF、两者兼有的样本数为 32、3、1、4。即使两特征间 VIF 仅约 1.63，单独识别双 CF 的对照仍很少。优先寻找同定位的反例。双 CF 只是卡槽类别，不能代替持续写速、缓存清空时间或存储成本。

### 4.2　日期与渠道审计

| 文件 | 重跑结果 | 能回答的问题 |
|---|---|---|
| channel_gaps.csv | 14 个匹配型号的经销商报价相对 eBay 中位价的溢价中位数 14.60%。R6 II 为 $1,839 对 $1,584，后者 27 笔，差 $255 | 报价与成交口径差异。成色、保修、地区与时间不完全匹配，不能视为利润 |
| daily_sales.csv | 最新记录聚成 24 款、72 个型号日。原始样本 93 条 | 近期成交示例。无法恢复完整成交量，缺日不能补零 |
| observed_panel.csv | 38 条发布快照，27 款，11 月 21 日至 12 月 12 日。16 款仅一次，11 款两次，相隔 1–9 天 | 复查来源与刷新。滚动窗口大量重叠，同一笔成交可反复出现 |
| trend_panel.csv | 27 条直接发布锚点，54 条按公布变化率倒推 | 展示近似历史。按当前价除以一加变化率推算时携带锚点信息，放入过去训练集会泄漏未来 |
| matched_panel.csv | 14 款，42 行，含 28 个推算值 | 统一锚点的趋势对照。与渠道匹配的 14 款不是同一个集合 |

### 4.3　复核路径

在解压后的仓库根目录使用 Python 3.12。下面只读冻结输入。详见 [原研究记录](research-v0.8.md)，其中旧版脚本命令以当前 README 为准。

```bash
PYTHONPATH=src python -m gearmetrics --workspace runs/survey run
```

```python
import csv
from collections import defaultdict, Counter
from datetime import date
from pathlib import Path

def rows(name):
    with (Path("runs/survey/results") / (name + ".csv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f))

dates = defaultdict(set)
for r in rows("observed_panel"):
    dates[r["model"]].add(date.fromisoformat(r["asof"]))
print(Counter((max(v) - min(v)).days for v in dates.values()))
print(Counter(r["kind"] for r in rows("trend_panel")))
errors = defaultdict(dict)
for r in rows("design_predictions"):
    if r["sample"] == "mirrorless":
        errors[r["model"]][r["terms"]] = abs(float(r["gap_pp"]))
gain = {m: e["base"] - e["wide"] for m, e in errors.items()}
print(len(gain), sum(x > 0 for x in gain.values()), sum(gain.values()) / len(gain))
print(errors["a7s-iii"], min(gain.items(), key=lambda x: x[1]))
for table in ("design_scores", "design_alternative", "design_coverage"):
    for r in rows(table):
        if r["sample"] in ("mirrorless", "functional_successors"):
            print(r)
```

## 5　下一轮实验应该如何设计

### 先固定一个能失败的预测任务

1. **目标**　按月末截点预测美国裸机下一完整月的成交中位价。固定渠道和成色，成色缺失单列。完整交易流不可得时，单独预测未来公开的同窗口汇总值并标明来源。经销商报价另设任务。
2. **基线**　同时比较最近一期价格延续、同品牌同年龄段中位保值率、现有年龄和价格模型。仅使用截点当时发布的数据、已知后继和当时的 CPI 版本。历史验证需记录发布时点。
3. **增量**　逐组加入视频、存储、可替代性。预先锁定主指标 MAE，另报美元误差、RMSE、每条产品线的胜负与覆盖率。比较同一批有真实目标的行。分别检验未来月份与从未见过的产品线。
4. **失败条件**　若新规格仅能修正 A7S III，跨时间或后继规则不稳，就保留为案例解释。按产品线报告配对损失变化，独立产品线太少时列出逐线结果及去掉单线的范围。滚动窗口重叠时按实际覆盖期隔开训练与验证。
5. **工程优先级**　先验证时间戳、渠道回退、去重、原始与推算标志、缺失原因。CI 用固定样本做回归测试。采集和发布单独管理，任何历史重建都要保存版本。

### 可替代性与存储成本如何量化

为照片、视频分别预设任务门槛。在月份 t，仅比较已经供货、满足门槛的其他机身。先以同卡口为主，跨卡口另加镜头迁移成本做情景分析。一个可复核的候选指标是

```text
substitutes(i,t) = sum over eligible j != i of exp(-weighted_distance(i,j))
```

距离使用训练期固定尺度的规格差，缺失值不作零处理。权重先等权，另报纯计数、最低替代总成本及去掉单个竞品的结果。只比较公告时已知的规格或截点时已验证的固件功能。不要按目标机同期二手价筛选竞品，否则因变量会回到特征中。

存储成本按固定录制模式、时长、冗余要求计算。先根据码率和时长算容量，再筛选机身实际允许的卡种、最低持续写速等级和双卡限制，最后求当期最低可行的卡组与必要读卡器成本。已有卡与新购分开。机身实测持续写速、卡标称峰值、最低保证写速分别记录。没有历史卡价时只做情景分析，避免用今天的 CFexpress 价格解释多年前的选择。

### 面板识别的两个硬约束

- **年龄与固定效应。** 上市年龄等于观察月份减公告月份。型号固定效应吸收公告月份和静态硬件，月份固定效应吸收日历时间，线性年龄因此完全共线，参见 [年龄、时期和队列的识别问题](https://onlinelibrary.wiley.com/doi/10.1002/sim.7305)。规格与时间的交互可描述相对趋势，但也会捕捉某类机身共遇的市场变化。需要说明约束，不能同时宣称独立识别三者。
- **后继机事件。** 预先区分正式公告和首批供货。同系列第一台后继作为主事件，功能替代作敏感性分析。保留公告前的提前反应窗口，剔除同期大促另做对照。参考 [Callaway 与 Sant’Anna，2021](https://ideas.repec.org/a/eee/econom/v225y2021i2p200-230.html) 按首次处理时间分组，选未受冲击且无明显预期的可比机型。竞品也被降价波及时对照组受污染。先画逐事件路径、检查前趋势、伪事件日期和共同支持。缺少多个事件或可信平行趋势时只报描述性结果。

## 6　检索范围和剩余盲区

2026-12-12 按美国中部时间检索英文、日文、中文公开网页，覆盖出版社、NBER、SSRN、PIER、统计机构、GitHub 和平台方法页。由二手报道追溯到日本原始市场报告。按问题相关性、指标可解释性和来源可追溯性选取 23 项，论文不同版本择一。排除缺少数据口径的通用购买建议。下列为实际查询样例。

- `digital cameras hedonic prices consumers price innovation cameras successor product lifecycle panel regression price dynamics cameras paper`
- `"used digital cameras" price depreciation secondary market hedonic photographic equipment used camera prices ebay academic study`
- `中古カメラ 価格 ヘドニック 回帰分析 デジタルカメラ 中古価格 論文`
- `二手 相机 价格 回归 保值率 研究 闲鱼 特征价格 模型`
- `used smartphone resale value depreciation features product longevity eBay paper Makov Apple Samsung price model`
- `"Are consumers forward looking" iPhones price decline abstract announcement Saengchote`
- `site:github.com used cameras price depreciation tracker ebay dataset cameras MPB resale price`
- `site:minnacamera.com "66.9%" リセールバリュー 60`

这是一轮定向检索，未穷尽付费数据库、非公开经销商研究或代码库，未进行独立双人筛选。没有发现同时公开机身规格、真实历史价格、替代规则和跨产品线验证的完整同类实现，不能由此断言不存在。若要验证用户需求，另做买卖双方的真实报价任务测试，记录现有工具、决策变化与复用行为。此次没有访谈或问卷数据。

