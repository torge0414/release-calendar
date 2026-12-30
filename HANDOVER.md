# Release Calendar 维护手册

更新日期：2026-12-30。本文合并了原来的 `HANDOVER.md`、`MAINTENANCE.md`、`AGENT_COLLABORATION.md` 和 `GAME_SELECTION.md`，是这个项目唯一的维护、协作与收录说明。

所有面向用户的日期和时间用北京时间（Asia/Shanghai，UTC+8）。

本文记录已经核对过的仓库状态和用户要求，不是对全部发行信息的重新背书；收录作品时仍要核对官方来源。用户的最新要求优先于本文。确认了新要求，就同步更新本文，避免下一位依赖过时的说明。

## 1. 项目概况

这是 Torge 的游戏和电影发行日历，面向中文用户，提供近期发行时间、倒计时、封面、评分和游戏购买入口。游戏是人工精选，电影以中国内地院线上映为准。

| 项目 | 内容 |
| --- | --- |
| 网站 | https://torge0414.github.io/release-calendar/ |
| GitHub 仓库 | https://github.com/torge0414/release-calendar |
| 主分支 | `main` |
| 部署 | GitHub Pages，`main` 分支根目录，legacy 构建；推送 `main` 即触发构建 |
| 技术 | 单个 `index.html`（内联 CSS / JS）直接读取同目录的 `releases.json`、`movies.json`；Python 脚本维护数据；GitHub Actions 每日刷新。没有 npm 构建、前端框架或后端数据库 |
| 工作仓库 | Kimi 负责维护，本机副本位于 `H:\Release Calendar\release-calendar`；GitHub 远端 `main` 是发布基准（见 §2、§12、§13） |
| 内容窗口 | 上月、本月、下月，共三个连续月份 |
| 页面分类 | 游戏、电影 |
| 用户 | Torge，设计师。视觉细节要逐项对着真实页面看，不能只看代码 |

本文依据的基准是 `main` 的 `eb39668`（每日评分更新），其上一个人工提交是 `64957a4`（移除页头年份显示）。

当时的条目数量如下。数量是快照，不是月度配额，不要为了凑数加进不符合口径的作品：

| 月份 | 游戏 | 电影 |
| --- | ---: | ---: |
| 2026-09（上月） | 10 | 6 |
| 2026-10（本月） | 11 | 10 |
| 2026-11（下月） | 3 | 1 |

阅读顺序：本文 → `index.html`、`scripts/`、`.github/workflows/` 的实际实现。文档和代码不一致时，分别查用户最新要求、提交记录和实际行为；代码里遗留的注释不等于新需求。

## 2. 负责人与协作

2026-12-02 用户确认由 **Kimi 完全负责** Release Calendar，包括维护本文、游戏和电影名单、功能与视觉修改、验收及发布。此前 Codex 总负责的安排终止；原 Codex 定时任务「Release Calendar 月度名单整理」取消，不再运行。改变收录口径、产品范围或权限仍由用户决定。

| 事项 | 负责方 |
| --- | --- |
| 月度名单 | Kimi；仅在用户明确要求时手动执行完整更新与发布（§10），不设常规定时任务 |
| 网站具体任务 | Kimi，从改动、验证到发布全程负责 |
| 每日评分与各平台价格 | 现有 GitHub Actions，不另建 |

协作与发布规则：

- Kimi 负责改动、验收和发布。发布前同步远端，确认没有覆盖每日机器人或其他协作者的提交。
- 每项任务开始时明确：目标、基准提交、允许改动的文件或函数、验收标准、是否涉及数据与发布。
- `index.html` 是主要冲突点。若用户安排其他协作者同时参与，改动要先后进行；确需并行，就在独立分支或 `git worktree` 里做范围明确的补丁，由后完成的一方负责合并并告知对方。
- Kimi 在本机副本工作前先查看 `git status`，确认未提交改动的归属，保留其他人的工作。
- 需要本地修改时，**动手前先同步远端基准**：先 `git fetch origin`，核对 `HEAD` 与 `origin/main`；工作区干净且本地没有未推送提交时，先 `git pull --ff-only` 再改。已有未提交改动时先辨认归属并备份，不能为了拉取而覆盖。发布后或隔了一段时间再继续改，也要重新 fetch，不能假定本地仍是最新。
- `candidates/latest.json` 只是候选快照，不是线上正式名单。判断作品是否已发布必须查远端 `releases.json`、`movies.json`；不能因为本地旧 HEAD 或本地 `img/` 缺文件，就认定线上也没有。2026-11-16 曾因此重复补入线上已有的《饥饿游戏：收获日出》，此后先核对远端再动手。
- 前端任务尽量不碰 JSON；月度名单任务提交发布清单和同轮 `candidates/review.json` 结构化审核；采集任务分清每日字段刷新和月度名单编辑。每日机器人仍会写 `main`，发布前必须核对其新提交。
- 月度名单仅在用户明确要求时更新。没有本次明确要求时，不运行常规月度准备、不提交 `candidates/publish.json`、不改两份正式 JSON；发现名单问题时记录下来并报告用户，等待用户决定。
- 每次交付说明：基准和成果提交、改了哪些文件或函数、实际行为变化、运行过的检查、浏览器证据、未验证的事项和已知限制。遇到规格冲突，先描述具体差异，不静默改回旧版本。

只读本文不产生新的产品需求。没有任务时可以先检查环境、理解代码、记录问题，但不要就此提交、推送、更新月度名单或新建定时任务。

## 3. 用户已确认的要求

- 游戏和电影都只显示上月、本月、下月，按时间升序，跨年也必须成立。月份页签永远只有 3 个，写「上月 / 本月 / 下月」，不要改成更多月份，也不要在页签上再写一遍月份名。
- 月度名单仅在用户明确要求时更新。常规更新保留上月已发布清单，重新核对本月和下月；用户指定的更新范围和清理优先。
- 每天更新保留条目的现有评分。下月游戏如果提前有媒体评分也要更新，不要按「已发售」过滤。
- 日常刷新不得增删清单、改发行日期或平台。Steam 国区、PS 港服、Nintendo 港服现价由现有自动任务更新。
- 来源失败、未开放评分或价格时保留有效旧值。不能清空，也不能用未评分的 0 覆盖有效的电影评分或人数。
- 游戏是重点精选，不是所有新发售作品。旧作换平台上市要剔除（§4）。
- 2026-12-01 用户移除音乐分类。月度名单从此只整理游戏和电影。
- 2026-12-14 用户要求每次更新月度列表后即时清除已经完全不再需要的文件：`apply_publication.py` 发布落盘时自动删除 `img/` 下不再被正式清单或页面引用的 `game_*` / `movie_*` 文件，并在清空发布清单时顺带删除 `candidates/posters/` 中未选用的残留候选海报；站点图标等静态资源保留。
- 用户对视觉很严。样式改动要在真实页面上看过（桌面和手机宽度）再推送。功能能跑不等于视觉验收完成。
- 发布授权（2026-10-10、10-13）：按用户要求完成的改动，检查通过后直接提交并推送 `main`，确认 Pages 部署和线上效果，不再逐版询问；用户特别说「只改本地」时服从。无实际变化不提交。实际更新、连续来源失败、部署失败或需要决定时简要说明。这项授权针对现有网站的修改发布，不表示可以自行扩大产品范围。
- 改变收录口径、加回已否决作品、新建或关掉月度任务、改系统权限，都要先得到用户的具体决定，不能当作普通修复顺带做掉。

## 4. 游戏收录口径

本网站是用户的重点游戏发行日历，不是发行数据库或全部 Steam 新品列表。规则由用户于 2026-10-01 确认：主要收录大中型新作、知名系列新作、真正的重制版（remake）和大型剧情 DLC；小体量独立作品默认不收，除非用户指定。本规则只针对游戏，电影不受影响。

### 判断顺序

1. **发行身份**：确认是新作、完全重新制作的 remake，或有新区域 / 新剧情的大型扩展。旧作移植、次世代升级、remaster、只打包既有内容的完全版，以及小型道具 / 皮肤 DLC 不收录。先核对作品本身的发行历史，不能只看新平台商店日期。
2. **重点范围**：优先主机第一方核心作品、已纳入精选范围的知名系列主线新作 / 续作，以及有官方项目介绍支持的大中型新 IP。重制版、大型剧情 DLC 也须属于这一重点范围。衍生小品不会因为带有知名 IP 自动入选。
3. **体量与编辑判断**：核对官方介绍中的完整战役 / 剧情、新区域、探索结构等内容，再决定是否适合这份重点清单。商店存在、名人参与、大厂发行、售价、磁盘大小、Steam 的「独立」标签或画面风格，都不是独立的入选 / 排除依据。不能凭营销文案宣称作品已经证实为 AAA、AA 或拥有某个预算 / 时长。
4. **边界默认保守**：明显的小体量合作解谜 / 派对小品、未被用户指定的小众项目不加入；预算或规模未公开且不足以判断的作品暂不收录，不把「暂不收录」说成已证实是小制作。地点、角色或系统清单的数量，以及「有完整剧情」，都不能单独证明达到中型体量，必须有足够具体的内容规模依据。之后有了足够的官方规模资料或用户指定，先解释理由、等用户决定再复审，不能在每月任务里悄悄重新加入。
5. **日期与评分**：前三项通过后，才核对上月 / 本月 / 下月、平台和链接。没有评分不影响真正新作入选；高评分也不能让不符合范围的作品入选。

这仍是人工精选，不存在可靠的商店「体量字段」。维护者须在本节记录边界作品的决定及来源；不能把「全部新作」「有官方页面」或「Steam 热门愿望单」当成自动收录标准。上月保留策略不阻止用户明确要求的范围清理。

### 排除旧作换平台再发行

以作品本身的首次发售为准，不把旧游戏后来登陆 Steam、PlayStation、Switch 或 Switch 2 的日期当成新作发售日期。排除跨平台移植、次世代升级版，以及只加入既有内容的完全版、豪华版、合集、Encore Edition；不能只凭新平台商店日期、版名变化或已有高评分判断为新作。每月整理前须查原版商店或发行商页面，确认是否已在其他平台发售。

官方明确标注的 remake，以及有首次发售新内容的大型扩展，只要符合精选范围，就不按「移植」误删；但只有画质提升的 remaster 或升级通行证不能冒充重制新作。分不清是移植还是重制 / 新内容时先核对官方说明，仍不明确就请用户决定。新扩展与本体同捆的条目必须明确代表新扩展，不能用旧本体日期或旧本体评分冒充。

2026-10-01 按用户要求剔除的旧作跨平台条目，不能因为新平台开放预购或有了评分就加回：

| 排除条目 | 新平台商品编号 | 原作已发售的核对来源 |
| --- | --- | --- |
| Marvel's Guardians of the Galaxy: Encore Edition | Nintendo 70010000119220 | [Steam 原作（2021 年）](https://store.steampowered.com/app/1088850/) |
| 剑星 完全版 | Nintendo 70010000123391 | [Steam 原作（2025 年已发售）](https://store.steampowered.com/app/3489700/) |
| 暗喻幻想：ReFantazio（NS2 版） | Nintendo 70010000105918 | [Steam 原作（2024 年）](https://store.steampowered.com/app/2679460/) |
| 皮克敏4 Nintendo Switch 2 Edition + 大家来挑战！当多虑检定 | Nintendo 70010000135062 | [Nintendo Switch 原作（2023 年）](https://www.nintendo.com/jp/switch/ampya/index.html) |

### 暂不收录的边界作品

2026-10-01 复审时，9 月原有 10 款属于既定重点系列 / 核心新作，全部保留；10 月从 16 款收紧为 12 款，11 月从 7 款收紧为 3 款。日期、平台、价格和可信评分都没有因为筛选而改写。

下列作品已移出，月度更新里不要悄悄加回。有了足以复审的新资料，先向用户解释并等决定：

| 条目 | 决定理由 | 已核对的官方来源 |
| --- | --- | --- |
| Warhammer 40,000: Boltgun 2 | 复古射击衍生作，不因战锤授权自动进入重点范围；不是断言所有复古 FPS 都小体量 | [Steam 3115160](https://store.steampowered.com/app/3115160/) |
| 愚者不灭（Stupid Never Dies） | 新工作室动作 RPG；当前缺少足够的重点项目规模依据，暂不收录，不臆测预算 | [Steam 3486530](https://store.steampowered.com/app/3486530/) |
| Remothered: Red Nun's Legacy | 小众恐怖系列续作，不属于当前重点系列范围；三部曲身份不自动取得资格 | [Steam 3335310](https://store.steampowered.com/app/3335310/) |
| 異界揭蹤／ANOMALITH | 小众生存 TPS；当前重点项目规模依据不足，暂不收录 | [Steam 4017880](https://store.steampowered.com/app/4017880/) |
| 恸哭幽光／CRYMELIGHT | 小众 rogue 动作作品，不属于当前重点范围；不因发行商或配音阵容自动入选 | [Steam 3891160](https://store.steampowered.com/app/3891160/) |
| Edge of Memories | 官方介绍支持完整动作 RPG，但当前不足以确认符合本清单的大中型重点项目口径，暂不收录，而非断言为小游戏 | [Steam 2738170](https://store.steampowered.com/app/2738170/) |
| SONIC PICO PARK | 多人合作解谜联动小品，不因索尼克授权自动入选 | [Steam 4304060](https://store.steampowered.com/app/4304060/) |
| 暗影之路／Shadow of the Road | 官方介绍支持剧情驱动的独立回合制 RPG，但当前规模依据不足且未获用户指定，暂不收录 | [Steam 1173980](https://store.steampowered.com/app/1173980/) |
| Clive Barker's Hellraiser: Revival | 2026-10-07 用户决定剔除（提交 `3944245`）：知名度来自恐怖电影 IP，不是知名游戏系列；体量未公开，与 Remothered 同属影视授权恐怖衍生作 | [Steam 1551980](https://store.steampowered.com/app/1551980/) |
| Witchbrook（巫奇魔法学院） | 2026-12-02 复审：独立生活模拟项目，官方介绍尚不足以确认符合本清单的大中型重点项目口径；不因高愿望单或全平台发行自动收录 | [Steam 1846700](https://store.steampowered.com/app/1846700/) |
| Armatus | 2026-12-02 复审：第三人称 roguelite 射击新 IP，当前重点项目规模依据不足，暂不收录，不臆测预算 | [Steam 3660710](https://store.steampowered.com/app/3660710/) |
| 末世神枪 | 2026-12-09 同轮复审移出，暂缓收录。开发团队的发售公告明确说明团队规模较小。官方资料确认完整单人及联机战役，目前缺少足够的中大型项目规模依据。 | [开发者公告](https://store.steampowered.com/news/app/3734220/view/1851095567592534) |
| 《战争传说》扩展包：法登萨骑士 | 2026-12-09 同轮复审移出，暂缓收录。付费扩展包含法登萨新区域、分支剧情和地域首领。同期免费更新包含骑兵职业、骑战和育马等机制，现有资料不足以确认付费剧情扩展达到大型 DLC 的体量。 | [Shiro Games 公告](https://store.steampowered.com/news/app/1527950/view/1848557880479483) |
| Arizona Sunshine（2027 第三人称重制版） | 2026-12-09 同轮复审移出，暂缓收录。官方确认是基于 VR 2 故事的第三人称重制，新增分屏合作及可操控的 Buddy，目前缺少大中型重制项目的规模依据。 | [Vertigo Games 官方项目页](https://arizona-sunshine.com/) |
| Usual June | 2026-12-20 用户要求更严格判断体量后决定暂缓收录并移出。官方列出 20 个地点、25 名以上角色及战斗、成长和原创剧情，但这些只能确认完整独立动作冒险的内容框架，不能单独证明达到中型体量；缺少进一步规模依据时按规则暂缓。 | [Steam 2702430](https://store.steampowered.com/app/2702430/) / [Finji 官方项目页](https://finji.co/games/usualjune/) |
| Rockbeasts | 2026-12-20 复审：独立乐队经营叙事 RPG 新 IP，首发为前五章。官方介绍了任务、资源经营和节奏演出等系统，但不足以确认达到大中型重点项目体量；编剧与配音阵容不作为规模依据，暂缓收录。 | [Steam 1445880](https://store.steampowered.com/app/1445880/) |

2026-10-07 用户补充确认：知名 IP 的衍生作（如 Hot Wheels、星球大战：银河赛车手、恶魔城、空之轨迹 2）仍按既有编辑判断保留，只剔除 Hellraiser。10 月清单由 12 款减为 11 款。

### 已记录的保留决定

以下是当时的编辑选择，不代表重新确认了预算、游玩时长或未来档期：

- **《不朽遗志 Valor Mortis》**：官方定位为有完整剧情、探索和成长系统的第一人称类魂动作项目，由《幽灵行者》开发团队制作，作为重点新 IP 保留。[官方项目页](https://valormortis.com/)
- **《龙之信条2：Dark Arisen》**：新扩展包含新区域、新剧情及 12 个迷宫挑战，符合大型剧情 DLC 范围，不是旧本体换平台。封面和价格处理见 §6。[扩展的 Steam 页面](https://store.steampowered.com/app/2593290/)
- **《塞尔达传说 时之笛》2026 重制版**：Nintendo 官方明确说明为完全重制版，不是旧作移植。[Nintendo 商品页](https://ec.nintendo.com/HK/zh/titles/70010000130795)
- 11 月其余保留《Football Manager 27》和《Grand Theft Auto VI》。

2026-11-01 月度整理（Claude）：

- 12 月加入 **勇者斗恶龙怪物仙境4 枯木国的碧安卡与芙萝拉**（DRAGON QUEST MONSTERS: The Withered World，Steam 国区官方中文名，系列新作，[Steam 3681610](https://store.steampowered.com/app/3681610/)，PS 香港 12-03 00:00）和 **Warhammer 40,000: Dawn of War IV**（系列正统续作，70+ 关战役，[Steam 2272360](https://store.steampowered.com/app/2272360/)）。11-02 用户指出 DQM 应使用 Steam 官方中文译名，已改正；以后标题先查 `appdetails?l=schinese` 的 `name`，有官方中文名就用中文名。
- 暂不收、等用户决定：Attack on Titan 3（12-10，动画授权衍生系列，Steam 页面还没写日期）、Professor Layton and the New World of Steam（12-10 见于新闻，Steam / PS / Nintendo 香港都没找到商店条目）。
- 2026-11-02 用户决定收 **雷曼：传奇再叙**（Rayman Legends Retold，12-03）：官方称「a bold reimagining」，有新内容、改写的剧情和全新画面，按重制版处理。[Steam 4084710](https://store.steampowered.com/app/4084710/)；Nintendo 港服当时未标价。
- 不收：Cronos: Lazarus（约 9.99 美元的剧情 DLC，体量不够大型扩展）、Stronghold 4（12-07 是抢先体验）、Path of Exile 2 1.0（2024-12 已抢先体验发售）、Azur Promilia、Petit Planet（免费手游 / PC，无 Steam 条目）。

2026-11-11 月中核对（只核对本月与下月，无增删）：

- 本月 3 款日期不变：时之笛 11-05、足球经理27 11-10、GTA VI 11-19（已进厂压盘，官方口径不再延期）。下月 3 款 Steam 日期仍为 12-03（DQM 枯木国、Dawn of War IV、雷曼：传奇再叙）。
- Attack on Titan 3 的 Steam 页面已上线（[Steam 2916700](https://store.steampowered.com/app/2916700/)，标 2026-12-09）；仍维持 11-01 的「暂不收、等用户决定」，不在月度任务里自行加入。
- Professor Layton and the New World of Steam 在 Steam 仍无商店条目，维持暂不收。

2026-12-02 月度整理（Kimi）：

- 手动准备 run `46866825636`、统一发布 run `46871970327` 均成功，正式数据提交为 `144110d`。Wikipedia 游戏候选连续两轮返回 429，本轮 `games` 为空，因此按官方商店与发行商资料补查，没有绕过限制；豆瓣 `37522788` 的 404 不影响低热度候选判断。2026-12-03 起正式弃用 Wikipedia，游戏候选改为直接合并 Steam 与 Game Informer。
- 新增 **白银之城**（虚幻引擎 5 开放世界侦探动作 RPG，[PS 香港 10015692](https://store.playstation.com/zh-hans-hk/concept/10015692)，12-14 11:00 GMT+8）、**无限大**（都市开放世界 RPG，官方展示两座城市与探索、战斗系统，[Steam 4814120](https://store.steampowered.com/app/4814120/) / [PS 香港 10009022](https://store.playstation.com/zh-hans-hk/concept/10009022)，2027-01-15 18:00 GMT+8）和 **密特罗德 绝境嗜生**（任天堂第一方 2D 系列新作，[Nintendo 香港 70010000135074](https://ec.nintendo.com/HK/zh/titles/70010000135074)，2027-01-28，HKD 449）。《无限大》Steam 国区未开放，保留全球日期与港服入口，Steam 价格留空，不伪写国区免费价格。
- 《雷曼：传奇再叙》Nintendo 港服补为 HKD 308；《海岛大亨7》按 Steam 与 PS 官方日期改为 2027-01-28，并补 PS 现价 HKD 346.50；DQM 换用当前 Steam 官方中文头图。《超级枪弹辩驳２×２》《STRANGER THAN HEAVEN》《Fate/EXTRA Record》《战锤40000：黑暗异端》补充已核实的 PS 入口，其中 Stranger / Fate 分别为 HKD 468 / 388，另外两款未标价。
- 电影保留 12 月现有五部，日期与热度仍过线；1 月无新增过线影片，上月游戏和电影均未改动，正式电影海报沿用 `existing`，本轮没有电影海报发布。
- 不加入：Forza Horizon 6 的 PS5 版属于 2026-05 已发售作品的移植；其首个扩展仅公布日期，名称与新内容规模未公开，暂不判断。Titan Quest II 已于 2025 年抢先体验，按既有口径不把 1.0 当成首次发售。FFXIV: Evercold 只有 2027 年 1 月窗口，没有确切日期，不猜填。Witchbrook 与 Armatus 按上表暂不收录。Attack on Titan 3、Professor Layton and the New World of Steam 维持此前「暂不收、等用户决定」，未因本次例行整理擅自加入。

2026-12-20 月度整理（Kimi，准备 run [50609495430](https://github.com/torge0414/release-calendar/actions/runs/50609495430)）：

- 新增 **仁王３ 天草大乱**（Nioh 3: Bloody Insurrection，12-17）。官方确认新增岛原地图与剧情强敌、由多个战域组成的修罗战场终局玩法，以及同时拥有两部扩展后解锁的四周目，符合知名系列大型剧情 DLC 口径。[Steam 4003960](https://store.steampowered.com/app/4003960/) 国区现价 ¥98；[PS 香港](https://store.playstation.com/zh-hans-hk/product/HP0106-PPSA32786_00-NIOH3DLC00000002) 的 `2026-12-16T16:00:00Z` 换算为北京时间 12-17 00:00，现价 HKD 151。审核时 [Metacritic](https://www.metacritic.com/game/nioh-3-bloody-insurrection/) 尚未形成媒体评分，保留 `mc: null`。
- 封面为 `img/game_nioh3_bloody_insurrection.jpg`，从上述 PS 官方方形主视觉裁成 460×215；保留人物、扩展标志和副标题，避免 Steam 头图左上角的紫色 DLC 角标。购买链接与价格仍分别使用 Steam 和 PS 官方条目。
- 排除 **Nioh 3 / Nioh 3: Complete Edition**：本体已于 2026 年 2 月发售，1 月候选为 Xbox 移植和打包本体及既有两部扩展的完全版，没有首次发售的新扩展内容；新扩展《天草大乱》已单独收录。[Steam 原作](https://store.steampowered.com/app/3681010/) / [Team NINJA 完全版说明](https://teamninja-studio.com/nioh3/us/ce/)。**Demon Tides** 的 1 月主机版属于 2026-02-19 已发售 PC 作品的移植，[Steam 原作](https://store.steampowered.com/app/2585890/)。**Broken Sword - The Smoking Mirror: Reforged** 官方明确列为 4K 画面、增强音频和原作／新版切换等增强复刻，不按完全重制收录，[Steam 3335460](https://store.steampowered.com/app/3335460/)。**Rockbeasts** 按上表暂缓。
- 本月与下月现有游戏档期已重新核对；15 个可读取精确日期的 PS／Nintendo 平台条目与正式清单一致。本月与下月电影无新增，三部过线《暮光之城》候选均为旧片重映；上月游戏和电影未改动。豆瓣 `39065432` 单片详情发生一次 SSL 握手超时，该候选为演唱会影像且想看 2,953，按类型与热度排除，不影响其他候选。

2026-12-21 月度整理（Kimi，准备 run [50773519916](https://github.com/torge0414/release-calendar/actions/runs/50773519916)）：

- Steam 与 Game Informer 均成功，合并得到 677 条去重候选，`errors` 为空。本轮新增 Steam 候选为试玩、工具或小型独立项目，没有符合重点口径的新增作品；本月与下月现有 15 款游戏均保留，上月清单不变。
- 复核 12 个现有 Steam 条目：《无限大》国区仍未开放，其余 11 个均可读取；16 个可读取精确日期的 PS／Nintendo 平台条目与正式清单一致。《战锤40000：黑暗异端》PS 页未提供精确时间，Steam 仍为 2027-01-28。Steam 日期与北京时间相差一天的条目由 PS 精确时间确认，不按日期字符串直接改期。
- 本月与下月现有 10 部电影均保留，无新增。《明天，会更好》想看 7,837，《勇敢者游戏3：失控世界》想看 7,437；三部《暮光之城》候选与《雄狮少年》均为旧片重映。《蛛楼》候选详情因数量上限跳过，单独补查确认仍为 2026-12-04。本轮没有正式名单变更，`candidates/publish.json` 保持空操作；空清单统一发布仅用于清理未选用候选海报和验收。

2026-12-22 月度整理（Kimi，准备 run [50967919141](https://github.com/torge0414/release-calendar/actions/runs/50967919141)）：

- Steam 与 Game Informer 均成功，合并得到 681 条去重候选，`errors` 为空。Steam 前 500 条采集上限本轮仅覆盖到 12 月 29 日，已另用 Game Informer 全年表与 1 月公开档期补查 1 月作品；新增候选均为试玩、原声带或小型独立项目，本月与下月现有 15 款游戏全部保留，上月清单不变。
- 重新核对 PS 港服 12 个条目 `releaseDate` 与 Nintendo 港服 6 个条目 `availabilityStarts`，换算北京时间后与正式清单一致。Steam `appdetails` 确认《赛车手乐园》仍为 2027-01-21 且未开放售价；《无限大》国区仍未开放（港区日期字符串为 2027-01-14，按 PS 北京时间 2027-01-15 10:00 维持原日期，不按差一天的日期字符串改期）；《战锤40000：黑暗异端》Steam 日期仍为 2027-01-28。
- 补查排除：Magix 等月度列表所列 1 月 7 日“Way of the Hunter 2”实为已抢先体验游戏的《Sampurna Mountains》地图 DLC；`Construction Simulator: Evolution`（1-19）为 Steam 抢先体验；《Planet of Lana II》（1-26）仅为移动端移植（本体 2026-03-05 已发售）。`School Days Remastered` 属小众视觉小说复刻。既有暂缓项（Curse of the Crimson Stag、Witchbrook、Armatus、Usual June、Rockbeasts、Arizona Sunshine、Attack on Titan 3、雷顿教授与蒸汽新世界等）维持原决定。
- 本月与下月现有 10 部电影均保留，无新增。《明天，会更好》想看 7,932，《勇敢者游戏3：失控世界》想看 7,477；三部《暮光之城》候选（想看 34,105／30,843／32,781）与《雄狮少年》《奇迹男孩》均为旧片重映，《金哲》与《魔法秘境》属上月片单不动。`candidates/publish.json` 保持空操作，空清单统一发布用于清理 5 张未选用候选海报与线上验收。

2026-12-25 月度整理（Kimi，准备 run [51750062774](https://github.com/torge0414/release-calendar/actions/runs/51750062774)）：

- 本轮 Steam 采集到 361 条（覆盖 12-25 至 12-30）后，后续翻页出现一次空解析，记录降级错误 `steam upcoming: no valid release rows` 并中止翻页；Game Informer 完整成功（187 条），合计 548 条候选并通过 `check_candidates.py` 警告级校验（非全来源失败）。电影详情受 `DOUBAN_MAX_DETAILS` 上限影响，《金哲》《蛛楼》等候选 `mainland_date` 未回填，已单独补查豆瓣接口确认《金哲》pubdate 为 2026-11-20、《蛛楼》沿用正式清单 12-04 档期。Steam 500 条之外及 12-30 之后的 12 月尾段、1 月作品另以 Game Informer 与公开新闻补查。
- 正式游戏无增删：本月 6 款、下月 9 款全部保留，上月 3 款不变。复核 12 个 PS 条目（11 个有精确 `releaseDate`，《黑暗异端》PS 仍未给精确时间）、5 个本月/下月 NS 条目 `availabilityStarts`，北京时间均与清单一致。STAGE TOUR（12-09）、仁王 DLC（12-16）、枪弹辩驳（1-13）、STRANGER THAN HEAVEN（1-14）的 Steam `appdetails` 日期字符串比北京时间早一天，均由对应 PS 精确时间确认维持原日期。《赛车手乐园》与《黑暗异端》仍未开放售价，《无限大》国区仍 `success=false`。MC 复核本月已评 4 款分数不变，《白银之城》《仁王３ 天草大乱》页面仍未出分。
- 新候选排除/暂缓：`Hotel Galactic`（1-26 为 EA 转 1.0，参照 PoE2 口径不收）、`Talaka`（1-21 独立动作 Roguelite，体量依据不足暂缓）、`Die in the Dungeon`（12-24 Xbox 为 2026-05-01 PC 原版移植）、`Killing Things With Your Friends`（1-20 EA）。其余新增 Steam 条目为试玩、工具、原声带、MH Wilds 挂件小 DLC 或小型独立项目。
- 本月与下月现有 10 部电影均保留，无新增。《明天，会更好》想看 8,697，《勇敢者游戏3：失控世界》想看 7,648；《暮光之城》三部重映想看 34,151／30,876／32,822 仍按重映排除；《金哲》《魔法秘境》《珠穆朗玛：云中彼岸》属上月或纪录片。`candidates/publish.json` 保持空操作，空清单统一发布用于清理 5 张未选用候选海报与线上验收。

用户点名复核收录补充（2026-12-25）：用户确认收录 **大侠立志传：侠道相逢**（Steam `3956640`，官方英文名 Hero's Adventure: Another Tale），档期 **2027-01-20**（Steam）。依据：Steam `type: game` 完全独立外传 RPG（非 DLC），官方披露序章+四章+后日谈、4+1 结局、单结局 20–30H／全收集约 60H、首发 20 名伙伴及专属支线与结局插画，并加入百绝洞天、江湖传承与首发创意工坊。时间核对：TapTap 12-07 公告为北京 2027-01-20 11:00，[Steam 英文公告](https://store.steampowered.com/news/app/3956640/view/1851095567586462) 为 PST 2027-01-19 19:00（同为北京 11:00）；商店页显示 1 月 19 日是美西日历日期，后台时间戳 `1800417600` 为 PST 20:00（北京 1-20 12:00），日期统一写 `2027-01-20`。Steam 国区尚未开预购标价，`steam_price` 留 `null`；[Metacritic 页面](https://www.metacritic.com/game/heros-adventure-another-tale/) 已存在但未出分，`mc` 为 `null`。

2026-12-28 月度整理（Kimi，准备 run [52218507851](https://github.com/torge0414/release-calendar/actions/runs/52218507851)）：

- Steam 采集到 259 条后再次出现 `steam upcoming: no valid release rows` 降级警告，Game Informer 完整成功（188 条），合计 447 条候选。本地诊断确认原因：Steam `sort_by=Released_ASC` 把所有精确日期未发售作品排在前面，之后紧接大量 `2026`／`December 2026`／`Q4 2026` 无确切日条目，整页无 `%b %d, %Y` 日期时 `steam_rows` 返回 0 触发脚本 `break`（并非 Steam 封禁或空列表）；年份模糊区段在 `start` 约 500–2400 之间，2027 年 1 月精确日期条目从 `start` 约 2400 延续到约 5900。因此本轮用本地宽松解析直接扫描 `start=2100..6000`，覆盖了全部 2027-01-01 至 2027-01-31 的精确日期 Steam 条目（2,600+ 条），未只依赖前 500 条候选。采集脚本未改动。
- 正式游戏无增删：本月 6 款、下月 10 款（含 12-25 用户点名收录的《大侠立志传：侠道相逢》01-20）全部保留，上月 3 款不变。复核 12 个 PS 条目（11 个有精确 `releaseDate`，`黑暗异端` PS 仍无精确时间）和 5 个本月/下月 NS `availabilityStarts`，北京时间均一致；STAGE TOUR、仁王 DLC、枪弹辩驳、STRANGER THAN HEAVEN 的 Steam 字符串早一天仍由 PS 精确时间确认。《赛车手乐园》《侠道相逢》《黑暗异端》仍未标价（侠道相逢后台时间戳仍为北京 01-20 12:00），《无限大》国区仍不可用。本月已评 MC 的 4 款分数均与 Metacritic 一致（其中《雷曼》82 分已由每日机器人刷新），其余未出分。
- 新核对排除/暂缓：`Titan Quest II`（1-19 为 1.0/主机版，PC 已于 2025-08-01 抢先体验）、`Earth Defense Force 6` Switch 2（1-28 为 2024 PC／2022 主机旧作移植）排除；`HELLCARD II`（1-21 牌组构筑 Roguelike）、`Ardenfall`（1-25 独立第一人称开放世界 RPG）因中型体量依据不足暂缓。1 月 28–31 日其余低编号候选均为小型独立项目。既有暂缓项全部维持。
- 本月与下月现有 10 部电影均保留，无新增。《明天，会更好》想看 9,739，《勇敢者游戏3：失控世界》想看 7,823；《暮光之城》三部重映（34,199／30,915／32,856）排除；《林冲：风雪山神庙》（4,475）、《愤怒的小鸟3》（3,723）、《养蜂人2》（1,926）热度不足；《沧海琴声》评分人数 3,638 未达线。`candidates/publish.json` 保持空操作，空清单统一发布用于清理 4 张未选用候选海报与线上验收。

2026-12-28 验收追补（Kimi）：线上验收发现封面 `data-cand` 未转义双引号导致图片加载失败时 `cf` 必抛 `Unexpected end of JSON input`，已在提交 `c0ead1f` 修复（`esc(JSON.stringify(cand))`）并补回归测试。另因《白银之城》唯一外链 `ps_img` 在本机持续命中证书过期的 CDN 节点，按官方 PS 3840×2160 主视觉裁存本地 `img/game_silver_palace.jpg`（460×215，32.9KB）并通过发布清单补写 `cover_img`，其余字段不动。

2026-12-30 月度整理（Kimi，准备 run [52698494702](https://github.com/torge0414/release-calendar/actions/runs/52698494702)）：

- 窗口仍为 2026-11、12 与 2027-01，无需滚动。云端 Steam 在模糊日期区段触发 `steam upcoming: no valid release rows` 降级警告（277 条合并候选）；本地按 12-28 方法补扫 Steam `start=0..1000` 与 `2000..6100` 精确日期条目，覆盖 12 月尾段与 2027-01 全月共 2,040 条，并交叉核对 Game Informer（109 条）、Steam 热门即将推出榜、公开 1 月档期文与任天堂港服资讯，未发现新的符合口径游戏。
- **移除《战锤40000：黑暗异端》**：Owlcat 官方公告（Steam 社区 2026-12-16「Release Date Update」）与 `appdetails`（app `3710600`）确认档期已从 2027-01-28 延期至 **2027-02-25**（PS 港服仍为 `releaseDate.value: null`）。2027-02 超出当前三个月窗口，本轮用 `games.remove` 移出 1 月清单（`review.json` 记为 `defer`），待窗口覆盖 2027-02 后再复核收录。其余本月 6 款、下月剩余 9 款全部保留，上月 3 款不变。复核 PS `releaseDate`、NS `availabilityStarts` 与 Steam `appdetails` 均一致（STAGE TOUR、仁王 DLC、枪弹辩驳、STRANGER THAN HEAVEN 的 Steam 字符串早一天仍由 PS 精确时间确认为北京时间次日）；本月已出 MC 的 4 款分数不变，《白银之城》MC 仍为 TBD（用户分 6.9），其余未出分。
- 新增电影 **《林冲：风雪山神庙》**（豆瓣 `37215145`，2026-12-31 上映，105 分钟，追光动画出品、邹靖／黄鹤宇导演的新动画电影）：本轮「想看」升至 **5,277**（12-28 为 4,475），过 5,000 上映前热度线；`pubdate` 仅 `2026-12-31(中国大陆)`，非重映。候选海报为 TMDB 中文正式定档海报（TMDB movie 1424330，600×900，192KB，画面上 12月31日 与导演署名核对一致），发布后落为 `img/movie_37215145.jpg`。本月其余 8 部、下月 2 部电影保留（《明天，会更好》想看 10,223、《勇敢者游戏3》7,973 仍过线）；三部《暮光之城》重映（34,238／30,955／32,890）继续按重映排除，《愤怒的小鸟3》（3,779）、《养蜂人2》（2,125）等热度未过线。4 张本轮候选海报中 3 张未选用，由统一发布工作流自动清理。

## 4A. 电影收录口径

2026-10-15 用户要求重定电影规则：**按热度筛，不按评分筛**，目标是低关注度的小片和烂片不出现。之前没有成文规则，按月凭感觉挑，前后不一致（例如收了 4.8 分的《老江湖》却没收 7.0 分的《活色生香》）。

1. **范围**为中国内地院线新片。先核对作品的原始公映记录和本次内地发行性质。旧片重映、修复或纪念版，以及时隔多年才首次引进内地的老片均排除。《疾速追杀》（2014）和《笑傲江湖2：东方不败》（1992）已于 2026-11-18 按用户要求移除。遇到档期较晚、发行性质不明的跨地区影片，先核对发行史，确认属于新片发行再收录。低幼动画、纪录片、戏曲、舞台和演唱会影像也排除。全年龄动画照常筛选。
2. **上映前**（每月整理时人工判断）：豆瓣「想看」≥ **5,000** 才收。想看人数在豆瓣「即将上映」接口里（`https://m.douban.com/rexxar/api/v2/subject_collection/movie_soon/items`，字段 `wish_count`）；单片详情接口没有这个字段。
3. **上映后**（页面自动执行，`index.html` 的 `movieVisible()`，常量 `MOVIE_MIN_VOTES = 5000`、`MOVIE_GRACE_DAYS = 7`）：上映满 7 天、豆瓣评分人数仍不到 5,000（包括「暂无评分」）就不显示。数据留在 `movies.json`，每日任务刷新 `votes` 后过线会重新出现。月份全空时显示「暂无符合条件的影片」。
4. 评分只用来显示，不作为门槛。

5,000 这条线来自 2026-10-15 的数据：9～10 月内地新片里，评分人数 5,508～158,001 的都是有讨论度的片子，《死亡禁区实录》3,689、《侦战》3,428、《怪屋》约 2,600 以下明显冷门，中间有自然断层。想看人数同样以 5,000 为线（《鲸口脱险》6,036 收，《三星堆：未来往事》851、《试探》1,166 不收）。

豆瓣移动接口对同一 IP 有频率限制（`subject_ip_rate_limit`，code 1309）：连续请求二三十次就会触发，约半小时内恢复。批量查询时每次间隔 3 秒以上，不要短时间连查几十部。

2026-10-15 按此规则调整的记录：

| 条目 | 决定 |
| --- | --- |
| 敦煌英雄（09-25，评分人数 12,299）、活色生香（10-01，14,144） | 加入。海报一开始直接引用豆瓣图床，线上不显示（豆瓣防盗链），2026-10-16 换成 `img/` 本地文件（540px 宽豆瓣原图）。不要用豆瓣外链当海报 |
| 一路超平安（09-19，上映 26 天仍暂无评分） | 去掉 |
| 三星堆：未来往事（想看 851）、试探（想看 1,166） | 去掉，热度不够；离上映还远，想看人数涨过 5,000 再加 |
| 象行记 | 去掉，纪录片 |
| 一个夜晚与三个夏天（10-13 上映） | 暂留在 7 天观察期内，10-20 起由页面按评分人数自动判断 |
| 侦战（3,428）、死亡禁区实录（3,689）、怪屋 | 不收，热度不够 |
| 小猪佩奇、小羊肖恩3、新大头儿子、戴帽子的猫、红孩儿；杀死比尔：血色全传等重映；大熊雨林、喂喂喂足球队（纪录片）；京剧电影 | 按范围规则不收 |

2026-11-11 月中更新（只核对本月与下月）：

| 条目 | 决定 |
| --- | --- |
| 深度安静（11-19，想看 11,523） | 2026-11-12 已收录并恢复上线。影片于 2025 年在台湾公映，豆瓣评分 6.8 / 3,499 人是台湾上映积累的。大陆档期以 11-19 为准。手动工作流 run `43150018654` 将当时的候选海报原样移入 `img/movie_35211934.jpg`（540×800，119531 字节，移动前后 blob SHA 均为 `a7ab959fa2a9866e4f3a18fc12a92561c460609f`），随后恢复 JSON 条目 |
| 试探（想看 1,504）、魔法秘境（想看 2,466）等其余 11～12 月候选 | 不收，热度不够 |
| 笑傲江湖2：东方不败（1992，10-30 首次内地上映，评分人数 24 万+） | 2026-11-12 用户曾特批用于清单驱动的完整云端试跑。monthly-prep run `43157255372` 下载候选海报，publish-selection run `43162464730` 生成提交 `28083d1`，同批写入条目、移动海报并清空清单。2026-11-18 按老片排除规则移除 |
| 海上钢琴师（11-15） | 重映（豆瓣 pubdate 2019-11-15 中国大陆），不收；monthly-prep 已标 `in_window: false` |

## 5. 数据来源与结构

数据来源会变化；下面的链接是核对入口，不代表商店或豆瓣保证长期提供自动抓取接口。游戏和电影的范围都含人工筛选，仓库没有可复现的「所有值得收录作品」算法。

### 游戏（`releases.json`）

- 发行、平台、价格：Steam 商店及接口、PlayStation 香港、Nintendo 香港。必要时核对发行商页面。媒体传闻不能当成已确认日期。
- 媒体评分：条目 `mc_url` 对应的 Metacritic 页面。不是 Steam 好评率，也不是用户评分。
- Steam 普通游戏：`https://store.steampowered.com/api/appdetails?appids={id}&cc=cn&l=schinese`。价格只接受中国区 CNY，`final` 以分计，数据里存的是换算后的数值。
- Steam 套装：`https://store.steampowered.com/api/packagedetails?packageids={id}&cc=cn&l=schinese`。必须用 `steam_package_apps` 核对套装实际包含的作品编号，不能用 DLC 单卖价代替完整版价。
- PS / Nintendo 用香港商店来源，不要把它们的数字价格当成已换算的人民币。PlayStation 页面的 UTC 时间要换成香港 / 北京时间再写日期。不同平台可以不是同一天。

顶层是 `fetched_at`、`updated`、`groups`。每个 group 有 `year`、`month`、`label`、`games`。游戏字段主要是 `title`、`date`、`year/month/day`、`dev`、`mc`、`mc_url`、`plats`、`cover_img`，以及顶层 `steam/ps/ns` 和对应的 `_url/_img/_price`。

`plats[].key` 只用 `steam`、`ps`、`ns`，配套 `name/date/url/img/price`。页面平台按钮和价格读 `plats`，所以顶层 `steam_price`、`ps_price`、`ns_price` 必须与 `plats` 里对应平台的价格一致。

`dev`、中英双语标题和括号说明都可以留在 JSON 里供维护时辨认。页面不显示开发商，标题在显示时处理（§7），不要为了对齐页面改 JSON。

### 电影（`movies.json`）

- 以中国内地院线上映为准，不自动扩成全球电影或流媒体清单。收录按 §4A 的热度规则，不声称全量。
- 入口：https://movie.douban.com/coming 和 https://movie.douban.com/cinema/nowplaying/beijing/ 。
- 日常脚本按 `sid` 访问 `https://m.douban.com/rexxar/api/v2/movie/{sid}?ck=&for_mobile=1`，使用移动 User-Agent、条目 Referer 和 JSON Accept，并核对返回 id。
- 豆瓣移动接口可能限流。遇到验证或接口失败时保留可信的档期和评分数据，按实际情况报告。海报统一从 TMDB 选取，存成 `img/` 本地文件，详见 §6。

结构同样是三个 groups，内容数组为 `movies`。条目有 `title`、`sid`、`url`、`date`、`year/month/day`、`score`、`votes`、`poster`，以及 `info/directors/actors/genres/director`。`score` 是豆瓣 10 分制，页面显示为乘 10 后取整。`year` 是院线年份，`info` 里的制作年份可以不同，不要为了统一改掉。

### 来源失败

保留可信旧值。电影未评分的 0 或空值不能覆盖有效分数或人数；Steam 0 元可以表示免费，和缺价不是一回事。`index.html` 从相对路径读取两份 JSON，改数据结构前必须同步修改页面。

## 6. 封面

游戏封面框固定为 **460×215**（约 2.14:1），`object-fit: cover`。选图优先 Steam `header.jpg`。不要用 `capsule_616x353`（约 1.74:1）或宽于约 2.35 的套装横幅当主封面。已经核对过的 460×215 图可以放在 `img/`，用 `cover_img` 优先显示。

电影海报框固定为 **2:3**，页面用 `object-fit: cover`；源图不是 2:3 时会被裁切。`poster` 指向 `img/` 里的本地文件，存进仓库前缩到 600px 宽、JPEG 质量 80 左右（每张约 50–190KB）。`check_data.py` 对超过 220KB 的本地封面和海报会提醒。

### 电影海报统一从 TMDB 获取，发布前复核画面

1. 电影海报的唯一渠道为 TMDB API 或同一影片的 TMDB 公开海报库。豆瓣用于核对影片、内地档期、热度和评分。`monthly-prep.yml` 通过仓库的 Actions Secret `TMDB_API_KEY` 读取 TMDB v3 API Key，并安装 Pillow。常规月度任务沿用已有的正式海报，翻新已有海报时走人工核对。
2. 用豆瓣片名、原名和原始发行年份查 TMDB，只有唯一的同名同年结果才继续。选图顺序是严格 2:3 的中文海报、接近 2:3 的中文海报、英文海报。英文同样先选严格 2:3，再选接近 2:3。相近比例按网页填满 2:3 框时至少能保留原图 90% 的画面来判断，每种语言和比例分组最多尝试下载四张。
3. 校验 TMDB 元数据和实际下载尺寸一致，将图片等比缩放到 600px 宽，保存为质量约 80 的 JPEG。严格 2:3 的输出是 600×900。遇到比例接近的图片，下载文件保留完整画面，由网页在 2:3 的框内显示。
4. 候选文件为 `candidates/posters/movie_<sid>.jpg`。`poster_source` 记录 `tmdb` 或 `existing`，`poster_gallery` 记录 TMDB 影片 ID、海报库、图片地址、语言和尺寸。查询失败或找不到合格图时，原因写入 `poster_gallery` 和 `errors`，候选保留为缺图，后续从 TMDB 补查。电影页脚提供 TMDB 署名。
5. 发布通过人工复核的海报。打开原图，核对影片、导演或主演、现片名和地区，也查看候选海报的 `poster_source` / `poster_gallery`。同一比例档内，如有多个中文版本，优先选对应内地上映且使用现片名的正式海报。TMDB 的中文标签涵盖多个地区，公开海报库可按地区比较。《我们仅有一次的人生》原名《余烬》，需核对图上的现片名。发布后打开桌面和手机页面检查裁切。
6. 要在云端单独验证 TMDB，在手动运行月度准备工作流时填写 `tmdb_test_sids`，填 `candidates/latest.json` 里一个或多个豆瓣 ID，以空格分隔。验证只下载到临时目录并输出结果，工作流跳过候选刷新和提交。

2026-11-18 用 TMDB 逐部核对正式清单中 14 部影片的海报，替换了 13 个图片文件。《饥饿游戏：收获日出》选中的内地定档海报与仓库原文件一致。12 张为严格 2:3 中文海报，另两张为接近 2:3 的中文海报。《生日快乐》的内地定档图为 2000×2990。《我们仅有一次的人生》采用现片名的内地定档图（2000×2933），海报库的严格 2:3 图仍使用旧片名《余烬》。

候选顺序：`cover_img`、Steam、Nintendo、PlayStation，加载失败再换下一张。`data-cand` 写入 HTML 属性时必须用 `esc(JSON.stringify(cand))` 转义双引号（2026-12-28 修复未转义导致 `dataset.cand` 被截断为 `[`、加载失败时 `cf` 抛 `Unexpected end of JSON input` 的问题）。刷新价格时不能把已验证的 `cover_img` 盖回不适配的外链。外链必须返回真正的图片；只有一个来源时更要检查。

现有比例不对的外链先留在数据里，由 CSS 裁进 460×215，下次改名单时再换成 `header.jpg`。不要改回「每张图用自己的比例」，也不要改回 16:9。

`ckw()` 仍会给宽于 2.35 的图加上 `.wide`。CSS 对 `.cover.wide` 同样是 `object-fit: cover`，所以超宽横幅是裁切，不是留白。`scripts/test_game_cover.js` 检查这个 class 还在，不要为了「视觉上不再 letterbox」删掉 `ckw()`。

《Dragon's Dogma 2: Dark Arisen》：

- 这是有新剧情 / 新区域的扩展，不是 2024 年本体。
- Steam 套装：`https://store.steampowered.com/sub/1686522/`，`steam_package_apps` 为 `[2054970, 2593290]`（本体和新扩展），套装中国区现价由每日任务刷新。
- 封面 `cover_img = "img/game_dd2_dark_arisen.jpg"`，460×215，取自 Nintendo 香港商店的官方主视觉（1920×1080）裁切。Steam 扩展头图左上角带紫色 DLC 角标，2026-10-14 按用户要求换掉，不要换回。购买链接和价格不要跟着封面改。

《Fire Emblem: Fortune's Weave》修过封面加载，保留现有优先封面和兜底。

图片按需加载：卡片里的 `<img>` 只写 `data-src`。`wakeVisible()` 在当前分类的当前月份显示时才写入 `src`。其余月份和分类切过去才加载封面。隐藏页叠在首屏位置，仅靠 `loading="lazy"` 会提前下载图片。新增卡片时保留 `data-src`。

页面不再引用的本地图片直接删除。

一些 Nintendo CDN 图片实际是 JPEG，但 MIME 为 `application/octet-stream`。`check_data.py --images` 以文件魔数判断，不能只凭 MIME 把有效 JPEG 判为失效；非图片内容即使声明 `image/*` 也不能通过。

## 7. 当前页面

源码在 `index.html`。下面是已经和用户确认、线上在用的规则。旧版的英文眉题、全大写「RELEASE CALENDAR」刊头、海报墙、白卡片和阴影、彩色平台底、悬停上浮、16:9 游戏封面、游戏 / 电影切换时的横向滑动，都不要恢复。

### 页头

- 页头从月份数字和页签开始。页面保留供读屏使用的站名标题，浏览器标签页图标使用 `img/release-calendar-logo.svg` 和 32×32 PNG 兼容版本。
- 月份数字是页面的主视觉，和列表左对齐。按用户要求不显示年份；年份数据仍用于月份选择、跨年判断和倒计时。
- 手机月份数字固定占 `2ch` 宽度（`flex:0 0 2ch`），保留大号衬线和左对齐；切换月份时游戏 / 电影按钮不能跟着数字字形宽度左右移动。
- 「游戏 / 电影」在月份数字旁边，和月份用相同的文字页签与 1px 下划线，无外框和反色底。类别列表只淡入淡出，所以类别下划线直接定位到选中项；`aria-pressed` 随切换更新。
- 上月 / 本月 / 下月靠右，和类别页签之间只留空白（`.mh .gap`），不画横线（2026-10-14 按用户要求去掉）；共用一条 1px 下划线（`#tabs > .tabg`），切月时和列表一起以约 0.6 秒滑向选中项。首次加载、恢复偏好和调整屏宽时直接定位下划线，不补播动画。
- 页面不显示更新时间（2026-10-14 按用户要求去掉）。JSON 里的 `updated` 仍由每日任务维护，不要删。
手机（≤640px）页头显示月份数字、游戏和电影页签，以及上月、本月、下月页签。空间不足时月份页签可以换行。
- 两组页签在桌面（≥641px）用 16px 字号和 18px 间距，在手机用 14px 字号和 16px 间距。按钮和下划线跟随文字宽度，点击范围由 `.tab::after` 向上下各扩 11px、左右各扩 8px，桌面实测约 48×45px。用 `min-width` / `min-height` 撑按钮会让下划线比文字宽。页签容器 `.tabs` 必须保持 `overflow:visible`，加横向滚动会裁掉 `::after` 点击区，还会把扩展区算进滚动宽度，手机上切到「下月」时可能裁掉「上月」（2026-10-14 修过）。
- 两栏共用 `.wrap` 的 `max-width: 860px`。不要再加 `body.view-movie .wrap { max-width: 1040px }`，那条规则会在淡出时把还看得见的游戏列表突然拉宽。

### 字体和颜色

- 桌面月份用 Georgia / Songti 衬线。手机月份用默认齐线数字的 Times New Roman / Times 衬线（`--score-serif`），52px / 700、固定 `2ch` 宽，数字特性 `normal`，避免 Georgia 在部分手机上让 9 显得更大。
- 作品标题：桌面衬线 26px / 700、1.25 行高；手机无衬线 16px / 600、1.4 行高。按实际内容占一行或两行，不预留两行高度。
- 桌面中文标题的字体栈是 `Georgia, "Times New Roman", "Songti SC", "RC Title Serif SC", SimSun`。Mac 用系统宋体；Windows 没有带真粗体的中文衬线体，会加载仓库里的思源宋体 Bold 子集 `fonts/title-serif-sc-bold.woff2`（约 740KB，常用 3755 字加当前标题用字，2026-10-14 按用户选择加入）；手机标题是无衬线，不会下载。不要把 SimSun 挪回子集字体前面，否则 Windows 又会变成宋体伪粗体。启动遮罩最多等 1.2 秒让字体到位，字体加载完会重算列表高度。
- 评分用默认齐线数字的 Times New Roman / Times 衬线（`--score-serif`），不要改回 Georgia。
- 无衬线（PingFang SC / 微软雅黑 / Noto Sans SC）用于日期、状态、价格、页签、页脚。
- 页脚显示当月作品数量和评分来源，并注明评分每日更新。
- 浅色底 `#eef0f3`，深色底 `#101114`。主文字 `#1c1d21` / `#f4f5f6`，日期 `#444c59` / `#c5ccd6` 加重，已发布状态 `#606772` / `#a3aab4`。
- 游戏正文默认 6px 间距、手机 4px。游戏和电影的日期、状态统一 13px / 1.5 行高，日期 600、已发布状态 500。日期和状态之间共用「·」，左右各 6px、`--dim` 色、.65 透明度。电影标题到信息行间距 3px。
- 时间状态分两种颜色。「今天 / 明天发售或上映」用金色 `#e8b764`（`--today`），「还有 N 天」用蓝灰色 `#9cb7de`（`--soon`），已发售或上映用 `--dim`。
- 评分颜色为 ≥80 绿色 `#72c698`、≥60 黄色 `#d49d48`、<60 红色 `#ef9398`。
- 平台链接悬停用下划线反馈。评分链接悬停和键盘聚焦只改变颜色、不加下划线，保留绿 / 黄 / 红含义，提亮当前评分色，过渡 0.22 秒。键盘聚焦描边保留。

### 游戏列表

- 通栏细线分隔，没有白底卡片和阴影。圆角只在封面上。
- 封面桌面宽 256px，手机（≤640px）宽 `clamp(108px,32vw,148px)`；比例仍是 460/215，`object-fit: cover`。
- 桌面（≥641px）右侧信息区与封面等高：标题和日期靠上，平台价格用 `margin-top:auto` 对齐封面底部；标题最多自然换行两行。这组规则只在桌面媒体查询里，不影响手机的紧凑间距和触摸区域。
- 平台只显示图标加价格，没有 Steam 紫、PS 蓝、NS 粉色块。无障碍名字仍带平台名。
- 评分和标题同一行，靠右。评分数字和标题第一行的中文字形上下对齐（2026-10-15 起，游戏、电影、桌面、手机同一套规则）：
  - 字号让数字字形高度等于中文字形高度：Times 数字约 0.68em，中文约 0.96em，所以桌面评分 36px 配 26px 标题，手机评分 24px 配 16px 标题（游戏和电影一样）。
  - `.txt .tline` 用 `align-items:baseline` 先按基线对齐；中文字形会沉到基线以下约 0.1em、数字不会，所以 `.gscore` 再下移 `top:.065em`（桌面）/ `.085em`（手机），让字形中心重合。Windows 实测中文标题上下误差约 1px；英文标题因为有下伸部，评分会略高 1–4px。
  - `.gscore` 上下各 `-1em` 外边距，不参与标题行高度，不会把标题往下推。
  - 之前试过顶对齐加经验负边距、纯基线对齐、手机电影单独 `top:3px`，都会随屏宽和字号变化对不齐，不要再改回去。
- 评分由 `scoreLink()` 拆成每位一个 `.dg`，格子是 `inline-grid`，列宽 `--score-digit-width: 0.56em`。不要改回整段文字加 `min-width: 2ch`，也不要改回 `flex` + `1ch`：手机上的数字不等宽，`1ch` 格子会被字形撑开，十位和个位对不齐。评分的 `font-feature-settings` 保持 `normal`。
- 游戏名用 `gameTitle()` 在显示时处理：有中文就只留中文，去掉英文名和括号里与名字无关的说明（「塞尔达传说 时之笛（2026 重制版）」显示为「塞尔达传说 时之笛」）。纯英文标题保留英文，紧贴中文的罗马数字也保留（「侠盗猎车手VI」）。™ ® © 一律去掉，避免单独折行。全角数字按半角数字显示，与英文标题中的数字字形一致。
- 日期行只有「10月2日 · 已发售」这种日期和状态，不显示开发商。「今天 / 明天发售」只靠金色文字提示，不加左侧色条（旧卡片遗留的色条已于 2026-10-14 删除）。
- 游戏卡片上的平台价格四舍五入到整数，保留 ¥ 或 HK$。JSON 保留原始精度。平台没有价格时，图标后显示灰色的「暂无价格」。
- 手机评分与平台链接的行盒为 24px，用伪元素上下各扩展 10px，保证至少 44×44px 触摸范围；链接 `z-index:3`，高于日期状态文字。平台图标 13px，图标与价格间距 4px，平台之间横向间距 12px（2026-10-14 从 6px 加大，避免价格和下一个图标连在一起）；价格换行时行间距 20px，相邻行的触摸范围不重叠。

### 电影列表

- 同一条 860px 栏里 3 列海报，≤640px 为 2 列。海报 2:3。网格顶部留白和游戏第一行的上内边距一致（桌面 16px、手机 14px），切换视图时列表从同一高度开始（2026-10-14 修过，之前电影离页头只有约 10px）。
- 标题最多两行，要能看全（例如「生化危机：爆发夜」），不要改回单行省略号。
- 评分在标题右侧，桌面 36px、手机 24px，同样用 `.dg` 格子，对齐规则同游戏。手机评分以 28px 行盒配合上下各 8px 的伪元素保持 44px 触摸高度，横向额外点击范围不挤占标题空间。
- 日期与上映状态同排，字号、字重和「·」与游戏一致。倒计时写成「还有10天」，不加空格；游戏也一样（2026-10-14 统一）。
- 不显示电影类型、导演、地区；这些数据仍保留在 JSON 里。

### 卡片分享

- 鼠标悬停在游戏封面或电影海报上，图片压暗并显示居中的分享图标。键盘聚焦时也显示图标。
- 点击游戏封面或电影海报会生成当前卡片的 PNG，并复制到剪贴板。图片采用深色背景，保留封面和作品信息，四周各留 16 CSS 像素的同色边距（导出的 2 倍图中为 32 像素），外框沿用封面圆角，角外透明。浏览器拒绝写入剪贴板时，页面提供 PNG 下载。
- 电影截图按该卡片的内容定高，网页上的海报网格仍按每排的最高卡片对齐。
- 游戏截图去掉列表内的上下行距和底部分隔线，从卡片内容边缘统一计算四周留白。
- 截图渲染库 `vendor/html2canvas-pro.min.js` 在首次分享时加载。截图中的封面须为本站图片，或由允许跨源访问的图床提供。PlayStation 的《Until Dawn 2》封面使用本站副本 `img/game_ppsa05719.jpg`。

### 动效、主题与可访问性

- 游戏 / 电影切换约 0.22 秒淡入淡出（`animFade`），并保留当前所选月份（2026-10-13 起，不再重置到本月）。月份切换约 0.6 秒左右滑动（`animSwap`）。
- 页面固定使用深色配色，底色 `#101114`。如需验证配色或字体，使用 Chromium 和移动端 WebKit，并在系统浅色、深色设置下确认页面保持深色。保留 `prefers-reduced-motion`。
- 偏好键：
  - 视图 `glwView`（localStorage，`game` / `movie`）。
  - 月份 `glwTab_tabs_month`（sessionStorage，存年月如 `2026-10`，不存页码）：只在本次浏览里记住，重新打开网站总是回到本月（2026-10-14 起）。
- 隐藏的类别和月份页用 `inert` 和 `aria-hidden="true"` 退出键盘与读屏导航，切换开始即更新，保留原有淡出动画。月份和类别按钮用 `aria-pressed` 表示选择。键盘焦点用 `focus-visible` 描边，不要拿掉。
- 手机（≤640px）月份、类别按钮和平台、评分链接的点击范围至少 44×44px。检查扩展后的范围有没有重叠或被附近文字挡住。
- 手机上在列表区左右滑动可以换月（左滑看下一个月），距屏幕左右边缘 24px 以内的触摸不算，留给系统返回手势。列表底部不放换月按钮（2026-10-14 试加后按用户要求去掉）。
- 启动时 `#boot` 盖住页面。两份 JSON 并发请求，每个分类复用进行中的请求并单独渲染。月份页签始终共用同一组按钮。当前分类完成加载或显示错误后退出遮罩。验收时等遮罩消失再看布局。
- 月份、倒计时和电影上映天数按北京时间计算。到北京时间午夜或页面恢复时重新核对日期。跨月后仍显示上月、本月、下月，缺少新月份数据时按间隔重新读取正式清单。

## 8. 代码入口

```text
release-calendar/
├─ index.html              页面、内联样式、内联 JavaScript
├─ releases.json           游戏清单
├─ movies.json             电影清单
├─ img/                    本地封面和海报（只放页面在用的）
├─ fonts/                  桌面标题用的思源宋体 Bold 子集、字表和 OFL 许可证
├─ scripts/
│  ├─ check_data.py        数据结构、日期、月份与图片魔数校验；标题有子集字体缺的字时提醒
│  ├─ check_candidates.py  候选来源健康、降级警告与同轮人工审核校验
│  ├─ check_workflows.py   GitHub Actions YAML 和项目触发规则校验（需要 PyYAML）
│  ├─ build_title_font.py  重建标题子集字体（需要 fontTools、brotli 和思源宋体源文件，不在日常流程里）
│  ├─ test_calendar.py     月份约束、图片魔数和 Steam 套装价格等回归检查
│  ├─ apply_publication.py 校验基准哈希，合并清单并移动候选电影海报；全部成功才落盘
│  ├─ refresh_publication_base.py 编辑清单后刷新基准哈希，只在人工发布前运行
│  ├─ test_apply_publication.py 清单变更、基准过期、幂等与失败回滚测试
│  ├─ test_game_candidates.py 游戏候选降级、来源失败与结构化审核测试
│  ├─ test_workflows.py   工作流触发器、条件语法与步骤引用测试
│  ├─ test_month_tabs.js   月份、偏好持久化和隐藏页可访问性检查
│  ├─ test_game_cover.js   封面优先级、图片比例和标题处理检查
│  ├─ test_movie_posters.py TMDB 影片匹配、语言和比例优先级、缺图、等比缩放测试（需要 Pillow）
│  ├─ verify_live.py      等待目标 Pages 构建并比较线上与本地正式 JSON
│  ├─ test_verify_live.py  Pages 状态、线上数据与只读 API 后备测试
│  ├─ update_scores.py     现有评分及 Steam / PS / Nintendo 价格刷新；--dry-run 不写文件
│  ├─ monthly_prep.py      手动月度准备：滚动窗口、抓候选、从 TMDB 下载海报
│  └─ requirements-workflows.txt 工作流校验专用 PyYAML 版本
├─ candidates/             latest.json、review.json、posters/ 和 publish.json，不被页面读取
├─ .github/workflows/
│  ├─ daily-scores.yml     每日数据刷新，实际变化才提交
│  ├─ check-images.yml     手动图片检查
│  ├─ monthly-prep.yml     仅在用户明确要求更新名单时，通过 workflow_dispatch 滚动窗口并准备候选数据（§10）
│  ├─ publish-selection.yml 发布清单变化后统一合并数据、搬海报、测试并提交（§10、§12）
│  └─ publish-movie-poster.yml 后备：手动把指定 sid 的候选 JPEG 海报移入 img/（§12）
├─ .nojekyll               GitHub Pages 静态资源标记
└─ HANDOVER.md             本文
```

`index.html` 的样式按区块排列：配色与字体、基础、启动遮罩、页头（月份与页签）、视图与月份切换、列表通用、游戏、海报网格（电影）、桌面、手机。关键函数（按函数名搜索）：

| 函数 | 作用 |
| --- | --- |
| `refreshPanel()` / `loadPanel()` | 分类请求去重、错误提示和独立渲染 |
| `moveGlider()` | 页签下划线定位及移动 |
| `setPageActive()` / `tabbed()` | 隐藏页可访问性、三个月页签、共享月份、会话内记住月份、滑动入口 `_switchBy` |
| `wakeVisible()` | 只加载当前分类当前月份的图片 |
| `hideBoot()` | 等标题字体（最多 1.2 秒）后揭开启动遮罩 |
| `stackFit()` | 同步容器高度，防止切换时裁切或塌陷 |
| `animSwap()` / `animFade()` | 月份滑动、类别淡入淡出 |
| `readBeijingDay()` / `syncCalendarDate()` | 北京日期、跨日更新和月份数据重查 |
| `scoreLink()` | 把评分拆成固定宽度数字格 |
| `card()` / `gameTitle()` | 游戏行和中文标题显示处理 |
| `cf()` / `ckw()` | 封面失败兜底和超宽图标记 |
| `mcard()` | 电影卡片、评分、日期和状态 |
| 文件末尾的几个 IIFE | 类别切换、手机滑动换月 |

测试通过源码边界切出片段单独运行，移动或重构函数时要同步调整测试：

- `scripts/test_month_tabs.js` 切出北京时间、月份控制、图片加载和分类请求的源码片段，测试跨年、滑动入口 `_switchBy`、隐藏页、按需加载和请求去重。
- `scripts/test_game_cover.js` 切出 `function card(` 到 `function firstChar(`，以及 `function ckw(` 到第一个 `/* ---------- 电影` 注释（所以样式表里的区块注释不能用这个开头）。`gameTitle()` 必须留在这一段里；`scoreLink()` 在 `card()` 前面，测试条目没有 `mc`，不会调用它。

## 9. 每日自动化

### 评分和各平台现价：`.github/workflows/daily-scores.yml`

计划时间每天两次：UTC 00:00 和 10:00（北京时间 08:00 和 18:00，2026-10-23 用户同意从每天一次改成两次，因为大作的评分常在发售前一天才出，一天一次会空档近一天），也可手动 `workflow_dispatch`。scheduled run 经常晚点（实测晚 1～7 小时），不要向用户承诺固定时间一定更新完。

用 Python 3.12 跑 `scripts/update_scores.py`，前后各跑一次 `check_data.py`。只有 `releases.json` 或 `movies.json` 真有变化才提交并推 `main`，提交说明是「自动更新评分和各平台价格」。用仓库 `GITHUB_TOKEN`，不需要私人 token。

脚本行为：

- 只读取现有 `mc_url`、电影 `sid` 和 Steam 链接，遍历全部保留月份，不区分已发售或未发售。不增删作品，不改日期或平台。
- 游戏更新 `mc`，电影更新 `score` 和 `votes`。没有游戏媒体评论数量字段，不要承诺这个功能存在。
- Steam 更新顶层 `steam_price` 和 `plats` 内价格（中国区人民币现价，含折扣）；编号或币种不符、价格未开放、接口失败时保留旧价。套装先核对 `steam_package_apps` 再接受价格。
- PS 与 Nintendo 分别更新顶层 `ps_price`、`ns_price` 及 `plats` 内价格，只接受港服 HKD。PS 优先读 `discountedPrice`，Nintendo 优先读 `discountPrice`，没有折扣时用常规价；未标价、币种不符、页面结构无法确认或请求失败时保留旧值，不猜测免费价格。
- 豆瓣没有评分或人数时，不用空或 0 覆盖旧值。
- 评分来源请求错误超过计入来源的一半时，整次失败且不写文件。Steam 错误不计入这个门槛；这只保护评分请求，不是所有外部失败的总开关。
- Metacritic 页面打开了但解析不到分数时记为 `unrated`，不算请求错误。页面改版后旧分数可能一直留着、也没有失败报警，要看日志。来源改版时需更新 `update_scores.py`。

不要再做一套每日更新。机器人提交会和人工提交分叉，推送前先 fetch，需要时 merge。

### 图片检查：`.github/workflows/check-images.yml`

只能手动触发（Actions 页面的「Check displayed images」），运行 `check_data.py --images`，不修改内容。图片检测只能发现疑似失效链接，不能代替浏览器里的视觉检查。

## 10. 月度名单更新（仅用户明确要求时手动执行）

2026-12-02 起取消每月 1 日与 15 日的定时准备和名单整理。2026-12-07 曾通过 Orca 自动化「Release Calendar 每周名单更新」在每周一 08:00（Asia/Shanghai）启动完整流程并发布；2026-12-09 用户决定取消该自动化，恢复为仅在用户明确要求时由 Kimi 手动执行本节流程。没有常规定时名单任务，不修改 `.github/workflows`。每日评分与各平台价格更新不受此限制。常规更新保留上月已发布清单，重新整理本月与下月的游戏和电影（游戏按 §4、电影按 §4A），用户指定的更新范围优先。流程分三步：

1. **手动运行 GitHub Actions 准备**（`.github/workflows/monthly-prep.yml` → `scripts/monthly_prep.py`，仅 `workflow_dispatch`）：把两份 JSON 滚动到新的三个月窗口，去掉过期月份、补空的新下月并保留已有条目。把豆瓣电影候选写入 `candidates/latest.json`，并记录本次 `run_id`。游戏直接合并 Steam 官方即将发行页（按日期最多前 500 条，作为补充）和 Game Informer 年度完整发行表，**2026-12-03 起正式弃用 Wikipedia，不再发起请求**，候选覆盖 Steam、PlayStation 与 Nintendo，不能用空候选冒充成功。500 条只是采集上限，不是收录上限；人工仍须按官方来源补查重点作品。任一来源失败但另一来源有候选时给出明确警告；各来源都无法提供游戏候选时，`check_candidates.py` 和月度准备都会失败。热度过线的影片按 §6 从 TMDB 下载海报，单个来源失败记入 `errors`，其余来源照常收集。收录名单由下一步的 Kimi 决定。
2. **Kimi 手动挑选、记录并提交清单**：读本次生成的 `candidates/latest.json`，按 §4 / §4A 挑选、补查并补齐完整字段，只提交 `candidates/publish.json` 里的本次变化。同步更新同轮 `candidates/review.json`，记录 `preparation_run`、每个新增 / 更新 / 排除 / 暂缓决定、官方来源和理由；旧审核不能掩盖新一轮来源失败。电影发布前必须打开候选海报复核画面，并查看 `poster_source` / `poster_gallery`。不要直接改两份正式 JSON，不要在本地下载或提交电影海报，也不要删除候选海报。常规更新只核对本月和下月，不动上月。清单审阅后运行 `python scripts/refresh_publication_base.py`，把当时两份正式 JSON 的 SHA-256 写入 `base`；这个脚本只能在人工发布前运行，不能放到发布工作流里自动重定基准。
3. **GitHub Actions 统一发布并验收**：`publish-selection.yml` 监听 `main` 上 `candidates/publish.json` 的变化，也可手动 `workflow_dispatch` 重跑。`apply_publication.py` 在实际数据有变化时要求 `base` 与当前正式 JSON 一致，避免旧清单覆盖每日机器人刚更新的评分或价格；无实际变化的幂等重跑不受旧基准影响。随后移动海报、自动清理 `img/` 中不再被引用的旧封面/旧海报及 `candidates/posters/` 中未选用的残留海报、运行确定性回归检查，只用一个提交写入正式数据、必要图片、已清空的清单及文件清理。Pages 构建已存在时不重复请求，最后运行 `verify_live.py` 等待目标提交构建成功并比较线上与本地正式 JSON。任一步失败都不能算发布完成。

每次用户明确要求的名单任务开始后，先同步远端，再在已登录 GitHub 的内置浏览器打开 [准备工作流](https://github.com/torge0414/release-calendar/actions/workflows/monthly-prep.yml)，选择 `main`，留空 `tmdb_test_sids`，用 `Run workflow` 手动触发一次并跟踪到结束。准备完成后，`candidates/latest.json` 的 `generated_at` 须对应本次运行，`window` 须覆盖当时的上月、本月、下月，再开始整理。准备失败或浏览器会话不可用时，报告阻塞和能取得的运行链接，不要使用过期候选猜测名单。

发布工作流声明 `pages: write`。`GITHUB_TOKEN` 推送本身不会触发 legacy Pages，所以工作流会在目标提交没有构建记录时调用 `POST /repos/{owner}/{repo}/pages/builds`；用户推送已触发构建时不重复请求。空清单手动重跑也会执行统一验收。2026-11-12 在工作流提交 `2400589` 上实测：手动发布 run `43166576285` 全部步骤成功（包括 `Request GitHub Pages build`），随后独立 Pages run `43166591814` 成功，`head_sha` 为 `24005893e16d3c952311d337ce635fd278f22cd3`。

仓库里没有能自己判断收录作品的程序，也不要加。挑选由 Kimi 在用户明确要求后完成，确定性合并和发布由 Actions 完成。2026-10-06 曾加过 `.github/workflows/monthly-curate.yml`，用户随即要求回退（`66f63e4` → `0cd00ce`）；不要恢复它。2026-12-07 设置的 Orca 每周任务已于 2026-12-09 按用户要求取消，也不要恢复。除非用户再次明确授权，不新建任何名单定时任务。

### 发布清单格式

`candidates/publish.json` 的顶层是 `version: 1`、`base` 和 `movies`、`games` 两节；每节只有 `upsert` 和 `remove` 两个数组。清单只放本次变化，不复制上次已消费的操作。`upsert` 放完整条目对象，不是字段补丁；`remove` 放主键字符串。电影主键为豆瓣数字 `sid`，游戏沿用现有 `title`。游戏改名用「`remove` 旧标题＋`upsert` 新标题」。

- `base` 含 `releases_sha256` 和 `movies_sha256`，是编辑清单时两份正式 JSON 的 SHA-256。实际数据有变化时两者都必须与发布时的文件一致，缺 `base` 或基准过期会拒绝整次发布。成功后的空清单可以不写 `base`；同一清单在正式数据不变或操作已幂等时可重跑。人工编辑完成后用 `refresh_publication_base.py` 更新基准，发布工作流不得自动刷新它。
- 只允许操作当前三个 `groups` 内的日期；每条 `date/year/month/day` 必须一致。每组按日期稳定排序，顶层 `fetched_at/updated/source` 和未涉及条目保持不变。
- 电影条目的 `poster` 必须是 `img/movie_<sid>.jpg`。目标不存在时，必须有 `candidates/posters/movie_<sid>.jpg` 且是 JPEG；Actions 会将原文件移入 `img/`。目标已存在时只更新条目，不要求候选海报仍在，也不覆盖已有图片。
- 2026-12-14 起，每次发布完成后自动即时删除不再被 `releases.json`、`movies.json` 或 `index.html` 引用的 `img/game_*` / `img/movie_*` 文件，并在清空发布清单时删除 `candidates/posters/` 中未选用的残留候选海报；站点图标等静态资源不受影响。缺图、重复 ID、越界日期、非法路径或最终数据校验失败都会拒绝整次发布，并在异常时回滚。
- 命令行发布成功后会把清单重置为空操作，避免陈旧条目在下次运行时覆盖每日任务刚更新的评分。需要显式验证同一清单的幂等性时使用 `python scripts/apply_publication.py --keep-manifest`。删除不存在的条目和重复 `upsert` 相同对象都属于幂等操作；脚本先在隔离目录验证完整结果，再落盘。工作流不强推，遇到意外外部写入会失败并等待安全重跑。
- `daily-scores.yml`、`monthly-prep.yml`、`publish-selection.yml` 和后备 `publish-movie-poster.yml` 共用 `release-calendar-main-writes` 并发组且 `cancel-in-progress: false`，避免机器人之间分叉或覆盖。

`candidates/review.json` 是同轮人工审核记录，不被页面或发布脚本当作名单输入。顶层含 `version: 1`、`reviewed_at`、`reviewer`、`preparation_run`、三个月 `window`、`games`、`excluded` 和 `movies`。`preparation_run` 必须等于 `latest.json` 的 `run_id`；`games` 记录 `add` / `update`，`excluded` 记录 `exclude` / `defer`，每项都有 `title`、`decision`、`reason` 和 HTTPS `sources`。新增与更新必须有官方来源，待用户决定的暂缓项可以为空。`check_candidates.py` 校验结构及同轮关联。

### 挑选与验收步骤

1. 按 §4 的精选规则和已记录决定过滤游戏，电影按 §4A 筛选，排除旧作换平台再发行，然后从商店和豆瓣的实际条目确认日期、地区、平台、价格与详情链接。不能仅凭商店有页面、知名 IP、售价或评分扩大名单，也不能重新加入已暂不收录的边界作品。缺少可核对条目时不要猜测日期或价格。
2. 上月沿用已发布列表，不重新猜填历史记录；本月与下月按来源重新核对。跨年时检查年份切换。PlayStation 的 UTC 时间换成香港 / 北京时间再写。
3. 原有评分保留可信值，再按每日评分来源复核；来源失效不能把有效评分改为空。按 §6 核对封面；候选海报仍由 monthly-prep 在云端下载。
4. 审阅清单与 `review.json` 后运行 `python scripts/refresh_publication_base.py`，再按 §11 运行全部基础检查。修改发布脚本时必须覆盖 `test_apply_publication.py` 的基准过期与幂等用例；数据检查提示「title font subset lacks …」时按 §11 的字体说明处理，网络允许时再运行 `python scripts/check_data.py --images`。
5. 按 §12 提交。确认发布 Actions 的最终数据提交和 `verify_live.py` 结果，再打开真实桌面与手机页面检查。只凭清单提交、Actions 绿勾或 Pages 的单个状态不能宣布上线。

## 11. 本地开发与验证

使用本机副本时，在仓库根目录运行（本机的 Python 路径和临时目录见 §13）：

```text
python -m http.server 8765 --bind 127.0.0.1
```

浏览器打开 `http://127.0.0.1:8765/`，不要直接双击 HTML。等 `#boot` 消失再看布局，看完关掉服务器进程。

基础检查（每次提交前都要跑）：

```text
python scripts/check_candidates.py
python scripts/check_workflows.py
python scripts/check_data.py
python scripts/test_apply_publication.py
python scripts/test_calendar.py
python scripts/test_game_candidates.py
python scripts/test_workflows.py
python scripts/test_verify_live.py
node scripts/test_month_tabs.js
node scripts/test_game_cover.js
```

Python 脚本通常只用标准库，建议 Python 3.12（与 Actions 一致）；月度电影海报缩放及其测试额外需要 Pillow，由 `monthly-prep.yml` 自动安装。`check_workflows.py` 需要 `scripts/requirements-workflows.txt` 中固定版本的 PyYAML。本机校验时隔离安装，不改全局环境（`$projectPython` 见 §13）：

```powershell
& $projectPython -m pip install --target 'H:\Release Calendar\qa-temp\workflow-deps' -r scripts/requirements-workflows.txt
$env:PYTHONPATH = 'H:\Release Calendar\qa-temp\workflow-deps'
```

Node 检查不需要 npm 或第三方包。

按改动范围追加：

- 图片变化：`python scripts/check_data.py --images`。
- 候选来源或月度准备变化：`python scripts/test_game_candidates.py`；只运行模拟测试，不为了测试而更新正式名单。
- 工作流变化：安装校验依赖后运行 `python scripts/check_workflows.py` 和 `python scripts/test_workflows.py`，并在对应的 Actions 中确认真实运行。
- 发布验收：`python scripts/verify_live.py --commit <完整提交SHA>`，等待 Pages 成功并比较线上 JSON。
- 评分采集变化：`python scripts/update_scores.py --dry-run`，只访问来源并打印差异，不写文件。要实际写入就去掉 `--dry-run`，之后再跑 `check_data.py`，确认差异只涉及评分、人数、Steam / PS / Nintendo 价格和更新时间。
- 月度电影海报匹配、筛选或缩放变化：`python scripts/test_movie_posters.py`，使用模拟响应。需要核对实际下载时，再按 §6 手动试跑工作流。
- 图片检查与评分采集要联网。网络阻断或源站拦截要逐条复核，不要把网络失败当成图片坏了，也不要因此删条目。普通界面调整不需要刷新评分。

样式和交互至少看 1280px 桌面和 390px 手机，必要时补 320px；两个类别、三个月份都要看。重点看长标题、未评分、链接点击范围、快速切换、刷新后偏好恢复、页面高度和减弱动画设置。

## 12. 提交与发布

- Kimi 的远端写入方式（2026-11-12 核实）：账号的 Authorized OAuth Apps 中是 MoonshotAI 的 `Kimi GitHub Plugin`，不是 Installed GitHub Apps；现有权限为仓库和用户资料，没有 `workflow`。普通文本文件通过 Kimi GitHub 插件读写；不要回退到本机 GitHub CLI 的个人 OAuth / PAT 或个人 SSH 凭据。此要求不改变现有 Actions 的授权方式。
- 远端仓库为发布基准。Kimi 可以通过 GitHub 插件完成普通文本的读取、提交和验证。使用本机副本时，按 §2 同步后再操作。
- 使用本机副本时，只暂存任务相关的文件，不要 `git add .`。
- 从本机副本推送前 `git fetch origin`，看远端有没有每日机器人或另一位 agent 的新提交；有就 `git merge` 接上，解决冲突后再推。
- 不要强推、`reset --hard`，也不要用旧 JSON 覆盖机器人刚写入的数据。需要旧实现时用 git 历史查看。
- 没有实际变化不做空提交，也不为了留痕改 `updated`。
- 发布算完成的标准：`verify_live.py` 确认目标 commit 的 Pages 为 `built`，且线上两份 JSON 与该 commit 的正式数据一致；随后在线上 `index.html`（加查询参数避开缓存）检查实际内容。只看推送成功或 Actions 绿勾不能说已经上线；没在真实页面上看过，不能说视觉已经验收。
- 2026-11-11 实测，Kimi GitHub 插件的 `push_files` 会把 Base64 当成普通文本写入，不能用于 JPG / PNG 等二进制文件。正常电影发布只提交 `candidates/publish.json`，由 `publish-selection.yml` 在云端把候选 JPEG 和正式 JSON 作为一个提交落库。后备手动工作流 `publish-movie-poster.yml` 仍可输入数字 `sid`，单独把候选海报移入 `img/`；使用后备通道时，只有海报移动成功后才能发布引用它的清单。
- 修改 `.github/workflows/` 下的文件必须每次先取得用户明确授权，不当成常规发布内容顺带提交。Kimi GitHub 插件没有 `workflow` 权限，不能写入；通过已登录 GitHub 网页上传工作流也要每次先取得用户授权，不当成常规发布通道。

仓库本地 git 配置（不要改用户的全局配置）：`user.name = torge0414`，`user.email = 56673045+torge0414@users.noreply.github.com`，`pull.rebase = false`。

## 13. 本机环境（仅适用于 Torge 的 Windows 电脑）

- 工作仓库：`H:\Release Calendar\release-calendar`，供 Kimi 使用。`C:\Users\Torge\release-calendar` 是旧副本，不在上面工作。
- 外层 `H:\Release Calendar` 不是 Git 仓库，放着本机辅助脚本和检查产物：
  - `qa-safari-serif.cjs`、`qa-view-switch.cjs`、`qa-month-glider.cjs`、`qa-digit-font.cjs` 等是浏览器检查脚本；
  - `score-review/` 是历史截图和测量结果，不能当成当前版本的验收证据；
  - `browser-qa/` 是本机浏览器文件（含 WebKit）；
  - `build-*`、`style-*`、`fix-*`、`publish-*` 等是历史操作脚本，先读再判断用途，不要当成标准构建或发布命令直接运行；
  - `qa-temp/` 是可写临时目录。
- 本机 `python` 指向不可运行的 WindowsApps 别名。2026-12-02 核实当前使用 Python 3.13；旧的 Codex 运行时路径已不存在：

  ```powershell
  $projectPython = 'C:\Users\Torge\AppData\Local\Programs\Python\Python313\python.exe'
  Set-Location 'H:\Release Calendar\release-calendar'
  $env:PYTHONUTF8 = '1'
  & $projectPython -m http.server 8765 --bind 127.0.0.1
  ```

- Python 的 `tempfile` 若命中不可写的沙箱临时目录，先把本进程的 `TEMP`、`TMP` 指向 `H:\Release Calendar\qa-temp` 再跑检查，不需要改测试代码或系统全局设置。
- Windows 控制台默认 GBK，跑会打印中文的 Python 时加 `PYTHONUTF8=1`。PowerShell 不支持 `&&` 和 bash heredoc。
- 这台机器到 `github.com:443` 会间歇断开几分钟到二十分钟，`api.github.com` 和 Pages 通常还能访问。推送失败就隔 40 秒以上再试，不要高频连打。`git fetch` 成功但随后的 pull 断了，可以用已有的 `origin/main` 执行 `git merge origin/main --no-edit`。
- GitHub 直连超时后的代理后备（2026-11-11 实测）：Windows 用户代理是 `127.0.0.1:7890`，Clash for Windows 正在运行，但命令行没有继承 `HTTP_PROXY` / `HTTPS_PROXY`。直连 `raw.githubusercontent.com` 超时，同一文件通过 `http://127.0.0.1:7890` 约 1 秒返回 HTTP 200。直连失败后，先确认 Clash 和该本地代理仍可用，再只在单次命令中指定代理，例如 `git -c http.proxy=http://127.0.0.1:7890 fetch origin`，随后用 `git merge origin/main --no-edit` 接上；下载文件可用 `curl --proxy http://127.0.0.1:7890 -L --fail <URL>`。不需要打开 Windows 系统代理，只需让 Clash 常驻并保留本地 7890 端口；如果关闭 Clash 或该端口不可用，此后备方案也会失效，GitHub 直连失败时应停止发布并报告。GitHub Actions 在云端运行，不受本机代理影响；GitHub App 接口可用也不代表本机 `git fetch` 或 Raw 下载直连正常。不要修改系统代理或全局 Git 配置，不要把凭据写进命令或文档；代理也不可用时停止并报告，不要高频重试。

## 14. 和当前页面对得上的提交

| 提交 | 内容 |
| --- | --- |
| `1b00919` | 改成月份目录式页头；游戏封面统一 460×215；有中文名时只显示中文名。更早的衬线刊头、海报墙、平台色块、悬停上浮都被它替换，不要用旧提交把页面改回去 |
| `7745d52` | 第一次尝试评分按位等宽（flex + `1ch`），手机上无效，不要退回 |
| `1ee509c` | 评分改为按位格子（当时 `0.74em`，2026-10-12 收紧为现在的 `0.56em`） |
| `4e5f39d` | 游戏列表不再显示开发商 |
| `3944245` | 剔除 Hellraiser: Revival |
| `66f63e4` → `0cd00ce` | 月度 Actions 加过，用户要求回退 |
| `250f437` / `25f816a` / `b0f52f5` | 三个月窗口、剔除旧作移植、龙之信条封面和精选口径 |
| `dc7c271` | 月份保持、触摸范围和隐藏导航 |
| `638ab97` | 修复 Safari 主题变色延迟 |
| `feda0e1` | 桌面信息区与封面等高 |
| `91cb65d` | 电影评分移到标题行 |
| `51ac3bd` | 类别切换改用下划线，评分交互改为颜色反馈 |
| `12b65d1` | 类别下划线直接定位，不再滑动 |
| `bb6939a` | 固定手机月份宽度 |
| `a9a7541` | 手机月份改用齐线衬线数字 |
| `64957a4` | 页头不显示年份 |
| `4a53124` / `1d1c751` / `93006d4` | 引入发布清单、确定性合并脚本和统一发布工作流；四个写 `main` 的工作流共用互斥组；发布后自动清空清单，避免陈旧条目覆盖每日评分 |
| `28083d1` | 《笑傲江湖2：东方不败》真实全流程验收的数据提交：同一提交写正式条目、移动候选海报并清空清单 |
| `2400589` | 发布工作流增加 `pages: write`，推送后显式请求 legacy Pages 构建；手动发布 run `43166576285` 和独立 Pages run `43166591814` 均成功 |

需要某处的历史原因时，查看对应提交的 diff。

## 15. 安全

- 不索要、不提交密码、Cookie、token，不把第三方登录凭据写进仓库。
- 不绕过验证码，不使用私人 Cookie 抓取。

## 16. 可直接转发给新 agent 的开场说明

> 请参与维护 Release Calendar：https://github.com/torge0414/release-calendar ，线上 https://torge0414.github.io/release-calendar/ 。先读仓库里的 `HANDOVER.md`（唯一的维护、协作与收录说明），再核对实际 HEAD 和远端。
>
> 网站是原生单页加两份 JSON，没有 npm 构建，只维护上月、本月、下月的游戏精选和内地院线电影。保持当前的月份目录页头、860px 共用栏宽、460×215 游戏封面、齐线衬线评分，以及手机触摸和可访问性规则。不要恢复旧视觉。
>
> 2026-12-02 起由 Kimi 完全负责，包括改动、验收和发布。月度名单仅在用户明确要求时手动更新；2026-12-07 曾设置的 Orca 每周任务已于 2026-12-09 按用户要求取消，不要恢复或新建名单定时任务，除非用户再次明确授权。每次任务由 Kimi 手动触发 `monthly-prep.yml`；游戏候选直接合并 Steam 和 Game Informer，Wikipedia 已弃用，各来源均失败必须显式报错。Kimi 核对候选，更新同轮 `review.json` 和 `publish.json`，人工刷新 `base` 后再提交，避免旧清单覆盖每日新数据。Actions 统一合并正式 JSON 和电影海报，检查基准、避免重复 Pages 构建，并用 `verify_live.py` 核对线上数据。Kimi 使用本机副本，发布前同步远端；样式改动看真实桌面和手机，配色或字体改动补移动端 WebKit。每日 Actions 会继续更新评分和各平台价格，所有写 `main` 的工作流共用互斥组，禁止强推和覆盖新数据。
