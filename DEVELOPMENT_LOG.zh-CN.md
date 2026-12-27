# 项目开发日志

[English](DEVELOPMENT_LOG.md) | **简体中文**

本日志仅属于 **Open Campus: UO 下游项目**。每次项目改动同步记录目的、结果、验证和发布状态，按新到旧排列。历史条目保留，纠正另记；不补写未经核实的历史。英文为主，中文同步维护。

上游仅记录可复用的方法、算法、接口和验证实践，见[方法论日志](https://github.com/williamQ96/open-geospatial-to-3d-reconstruction-pipeline/blob/main/METHODOLOGY_LOG.zh-CN.md)，本地文件位于相邻上游仓库。下游开发日志、校园专属更新记录不复制进上游。发布与部署状态见下方最新记录。

## 2026-12-27 - 首批 L5 工作成果的 Pages 验证

[Pages 已部署 ccc4cf7](https://github.com/williamQ96/open-campus-uo/actions/runs/52079226880)。线上 HTML 与校园脚本的 SHA-256 均与本地构建一致。Chrome 实测 611 个建筑无回退，170 组场地和 110 块景观全部就绪，78 个立面目标共应用 10,370 项改动。此次彩色总览为 903 毫秒，完整加载为 20.985 秒。

自动巡览、Psychology 首选 Straub Hall、45° 环绕、触摸中断、取消待选终点、西门模型接近点和 Eugene 时钟诊断均通过。未观察到页面错误或站内请求失败。验证时独立下游浏览器套件仍在运行，原绘制调用预算问题待修复。

## 2026-12-27 - 首批已验收改动准备发布至 Pages

本次包括 Straub 西门室外接近点、取消导航待选终点、Eugene 时钟诊断、台账修正和新增 3,347 项外观细化。保留原 7,023 项。受限室内资料、97 项隔离候选和两项已被替代的旧面不进入发布包。共用教室和资产等级保持不变。

重新通过追踪范围、覆盖摘要、格式、226 项单元测试和生产构建。关闭普通活动后的绘制调用在原发布包和候选包中均为 929 次，原有预算测试仍待修复。Pages 结果待部署后核对。

## 2026-12-26 - 启动获批的 L5 总计划

- [首批执行记录](docs/zh-CN/l5-execution-01.md)和[84 栋追踪清单](docs/zh-CN/l5-scope-01.csv)已建立。核对 611 个运行 ID，其中 84 个可选，527 个保留为背景。修正共用教室漏计，补记 Education Annex 未评级室内计划，所有等级不变。
- 本地核对 Straub 五层资料。公共通路、垂直连接和复用许可待补证。本地查看器现可引导至估算的西门接近点，Esc 可取消待选导航终点。实走约 17.95 米，现有共用教室继续保留。室内外诊断新增 Eugene 时钟及夏令时测试。
- [本地外观复核](apps/web-preview/data/exterior-review-1226.json)保留原 7,023 项，67 栋新增 3,347 项。排除 Johnson 两项已被替代的旧面，隔离 97 项缺整批验收凭证的候选。启动 96 张匿名步道交汇研究卡，144 张边界研究卡等待 Go 前批通过独立验收。研究卡不能据此改变通行规则。
- 覆盖摘要、格式、226 项单元测试及构建通过。新本地包 5 次冷启动均加载 611 个建筑、78 个立面目标和 110 块景观，无模型回退。浏览器定向回归 14 项通过 13 项，关闭普通活动后仍有 929 次绘制，超过原用例的 180 次上限，旧发布包亦可复现。最终巡览、搜索和导航 5 项专项通过。手机真机待测。改动仅在本地，未提交、推送或部署。

## 2026-12-26 - L5 总计划与任务卡待审阅

新建[总计划草案](docs/zh-CN/l5-master-plan.md)，用于拆分建筑、室内、景观、室外及 NPC 任务卡。已选定 Straub Hall 样板与全校逐级细化并行。首个里程碑覆盖首层和地下室全部已核实公共通路及临廊墙面、门和编号，分开检查完整往返和逐段覆盖。

首版允许外门短暂过渡，楼内连续步行，后续分阶段实现无缝进出。已核对追踪 ID、楼层数量、模型入口、场景切换和资源释放逻辑。本地草案未改变运行行为、任务派发、资产评级或发布状态。

长期目标已确定为完整的虚构校园生活模拟。[校园生活任务卡](docs/zh-CN/l5-campus-life.md)覆盖持续身份、课表、出行、场地活动、社交与人流测试。规划采用 Eugene 当地时间，支持手动选时和加速预览。已核查当前角色 ID、时钟、天空动画和密度切换机制。草案还提议分开核验资料覆盖范围、公开许可与通行条件。

[资产任务卡](docs/zh-CN/l5-assets.md)记录如何标注合理推断、用新资料替换并复测受影响区域。已对照资产类别、地面照片样本覆盖和室外到达判定，规划中导航与资产评级分别验收。

房间级导航的目标已确定为已核实房门的公共侧。已核查现有搜索只返回建筑 ID、室外距离判定和场景切换方式。拟议测试区分正确到达、隔墙、错层和部分路线。未发布导航代码或房间数据。

[性能方案](docs/zh-CN/l5-performance.md)采用自动调档并允许手动选择，桌面目标 60 FPS，手机目标 30 FPS。[CSV 索引](docs/zh-CN/l5-cards.csv)收录总计划与三份附表中的 80 张可复用任务卡。已核对卡号唯一、交付和验收文字一致、77 个本地链接有效，明确引用的卡片依赖没有循环。本次只验证规划文档。真机测量和实施留到执行阶段。计划保存在本地，未提交。

## 2026-12-26 - 校园巡览与专业搜索的 Pages 部署验证

- [Pages 已从 main 部署 a0faeb5](https://github.com/williamQ96/open-campus-uo/actions/runs/51937081369)。线上 HTML 和校园 JavaScript 与本地生产构建逐字节一致。核验时，独立下游检查仍在运行。
- 全新 Chrome 会话中，彩色总览在 882 毫秒出现，场景在 21.68 秒完成加载。查看器报告 611 栋建筑、170 个已完成的场地审查项、110 个景观分块和 78 个精修目标，未出现建筑回退或页面错误。
- 实测通过自动巡览、标签选楼、Psychology 首选 Straub Hall、45° 斜上方环绕、Straub 的三个专业链接，以及鼠标、键盘、滚轮与触摸中断。手机尺寸下搜索 Linguistics 也可定位 Straub Hall。

## 2026-12-26 - 校园巡览与 UO 专业搜索

- 校园载入完成后，未操作过的总览以每秒 1.6° 缓慢环绕。通过标签或搜索选楼会切至斜上方 45° 视角，再以每秒 4° 环绕。鼠标移动、触摸、滚轮和键盘等输入可中断过渡或环绕。导航选点仍由路线界面控制。从室内返回保留进入时的镜头。启用减少动态效果时跳过动画与自动旋转。
- [专业目录](apps/web-preview/data/academic-programs.json)以 70 条关联连接 64 个教学和研究条目及 32 栋追踪建筑。每条附 UO 来源，包括[心理学目录](https://catalog.uoregon.edu/arts-sciences/natural-sciences/psychology/)和[神经科学联系方式](https://naturalsciences.uoregon.edu/neuroscience/contact-us)。关联涵盖项目联系点、设施及工作室，不能据此确定课程上课地点。搜索与卡片共用建筑 ID，搜索结果标明匹配专业。聚焦后桌面卡片停靠侧边，手机卡片移至主体下方。
- 本地通过 222 项 Node 测试、格式检查、生产构建和下游覆盖文件哈希核验。分批运行无头 Chrome，共 19 个不同的 Playwright 用例通过，涵盖全部专业映射、静止鼠标下回车选择、中断旋转、键盘焦点、手机滚动、平移缩放和室内返回。步行搜索回归已按新行为核对切换至总览及切回步行时的标签恢复，复测通过。
- 前批步道中段与交汇点各 1,000 张通过本地终验，各追加 1,000 张去重研究卡，均已通过离线预检并启动。室内队列保持双并发。研究候选未并入公开场景。查看器改动保留在本地 codex/scooter 工作树，未提交、未发布，上游基线不变。

## 2026-12-24 - 合并立面层的 Pages 部署验证

- [Pages 已部署 1e13406](https://github.com/williamQ96/open-campus-uo/actions/runs/51674596595)。两次线上 Chrome 测试确认 611 个建筑、78 栋立面和 7,023 项生效细化，170 组场地与 110 个景观块加载完成。补丁摘要与发布包一致，无建筑回退或页面错误。两次彩色总览分别在 945 和 798 毫秒出现。
- 验证滑板车移动、切换镜头、触屏上下车及建筑模型库，并按长度与 SHA-256 核对全部 633 个近景和远景文件。验证时独立的下游浏览器工作流仍在运行。

## 2026-12-24 - 整合已复核的室外几何

- 按原始三角面与导出 GLB 复核固定快照中的 3,440 张已交付卡，72 栋本地研究模型覆盖 11,156 个面板。在既有 3,600 项基础上，正式立面新增 DeepSeek 2,837 项、OpenRouter 393 项和 Gemini 193 项。另有 17 张卡对应 Johnson Hall 经审查的铺装切割已经移除的旧面，只保留摘要，不恢复旧几何。
- [发布记录](apps/web-preview/data/exterior-release-1224.json)关联前后版本与已替代的几何，[逐卡核查表](apps/web-preview/data/finish-audit.csv)记录 7,023 项生效改动。保留旧补丁供缓存客户端加载。未引入室内资料、停止追踪的建筑、在途产物或新的实测认定。
- 格式检查、222 项单元测试与生产构建通过。本地 Chrome 实测加载 611 个建筑，无回退，78 栋立面、170 组场地和 110 个景观块全部就绪。滑板车快捷键、移动、切换视角及触屏操作通过。此提交时已完成本地验证，待 Pages 线上复核。

## 2026-12-23 - 线上滑板车与室外成果验证

- [Pages 已部署 2eab171](https://github.com/williamQ96/open-campus-uo/actions/runs/51310210399)。Chrome 实测 G 键上车、移动速度超过每秒 10 米、切换镜头、触屏上下车及返回总览。线上加载 611 个建筑、78 栋立面、170 组场地与 110 个环境块，无建筑回退。第二次测试核验 Gerlinger 模型库，并按大小和 SHA-256 验证全部 333 个主模型与 300 个远景文件。
- 本地开发模式滑板车测试通过。两项旧检查在 2eab171 与未改动的父版本 d2cc67d 上都失败。旧图书馆楼梯测试在碰撞边界使用严格不等式，视觉试点测试仍预期旧有的批处理与树木计数。记录时完整下游浏览器 CI 仍在运行。

## 2026-12-23 - 滑板车与室外立面发布

- 将下列滑板车改动纳入主线发布。逐项复核并接入 78 栋追踪建筑的 3,600 项室外细化，包括 2,000 组不透明立面浮雕、771 组窗面和 829 组材质。压缩补丁绑定原始 GLB 摘要，在 Johnson Hall 铺装切割后应用，并覆盖 Cascade Hall 独立加载流程。补丁缺失或不匹配时保留原模型。
- 另将 144 张验收通过的收边卡整合到 83 个既有近景模型。保留 12 月 21 日历史记录及全部远景模型。详见[发布记录](apps/web-preview/data/exterior-release-1223.json)和[逐卡核查表](apps/web-preview/data/finish-audit.csv)。本批为推断细节，排除 5 项待核照片校色、未确认产物、室内资料与新队列在途任务。
- 本地通过 221 项单元测试、格式检查、下游摘要校验和生产构建。Chrome 加载 611 个建筑且无回退，立面 78/78、场地 170/170、景观 110/110。G 键、骑行、切换镜头及触屏上下车通过。此提交时待 Pages 发布及线上复核。

## 2026-12-22 - 室外校园滑板车骑行

- 在跟随和第一人称视角加入圆形滑板车按钮。鼠标点击、触屏点按或 G 键均可上下车。键盘与触屏摇杆支持加速，最高 16 米/秒，沿用角色移动碰撞检测。进入总览、重置、进入室内或角色死亡时自动下车，骑行期间停用跳跃、跑步与脚步声。
- 按玩家比例调整原有校园滑板车。四肢采用可恢复的双关节逆向运动学姿势，第一人称保留双手和车把。简化角色切换为完整骨骼人物后保持骑行。分别采样前后轮位置的地形与路面标线高度，让车辆与人物一起贴坡。
- 220 项单元测试、7 项 Chrome 浏览器测试、改动文件格式检查、下游哈希校验和生产构建通过。另在本地生产预览中确认校园完整加载后可上车、切换第一人称查看双手并触屏下车，未观察到页面错误或 HTTP 错误。手机交互使用浏览器模拟，未使用实体手机。
- 本地改动位于基于 d2cc67d 创建的 codex/scooter 工作树。未提交、推送或部署。共享查看器版本锁保持不变。

## 2026-12-21 - 线上验证立面和远景层

- [Pages 已发布 b693170](https://github.com/williamQ96/open-campus-uo/actions/runs/50954223245)。线上 Chrome 按字节长度和 SHA-256 核对了 333 个主模型及 300 个远景模型。Gerlinger Hall 建筑卡、专属构件筛选、两种文件下载和 390 像素窄屏布局均通过。地图注册近景位置 254 个，其中 249 个有远景版本。
- 线上 611 栋完整载入，零回退，170/170 个站点任务、110/110 个景观块全部完成，无页面错误。这次网络实测的彩色总览为 771 毫秒，步行开放为 1.166 秒，全部完成为 16.233 秒。本地通过 217 个单测、23 个浏览器专项回归、格式、生产构建及下游哈希校验。保留太平洋时间 18:15:24 的发布截止点，后续候选未计入本次发布。

## 2026-12-21 - 整合截至本轮的立面成果

- 太平洋时间 18:15:24 截止，汇总收边、材质、远景和此前未合并的装配成果 4,600 份。独立验收通过 4,594 份，包含仍在运行的 ScaleDown 队列中已完成的 655 张。原队列继续使用原始输入。6 份有实体交叠的装配保留隔离。只纳入快照内逐件通过的成果，不把在途或暂停的队列计作整批完成。
- 更新 72 栋追踪建筑的 305 个构件，原位替换 7,984 个矩形实体，保留玻璃几何并应用 227 份石材或金属表面。300 份轮廓与 300 份接触阴影合成 300 个可下载的远景模型。[发布来源及哈希](apps/web-preview/data/facade-release-1221.json) 记录各项贡献。
- 校园地图现有 66 栋建筑的 254 个代表性安装位置，其中 249 个带远景版本。其余构件可从构件库查看。安装位置按模型推断，不参与碰撞或导航，不提升整栋建筑的验证等级。补充文件及内嵌纹理校验。本地 Chrome 核对 633 个 GLB、6 个位置的 18 个远中近视角、两种下载方式和手机布局。发布另记。

## 2026-12-19 - 线上核验正式立面更新

- [Pages 已部署 ce6c766](https://github.com/williamQ96/open-campus-uo/actions/runs/50475346416)。Chrome 核对了线上目录和 333 份 GLB 的字节数及 SHA-256。建筑专属链接可访问全部 184 个更新构件，地图近景层注册 173 个位置。已验证 Gerlinger Hall 建筑卡、对应构件筛选、窄屏布局和文件下载。
- 本次线上实测加载全部 611 栋建筑，没有建筑回退。170 个站点任务、110 个景观块全部完成，无失败块或页面异常。本次彩色总览在 651 毫秒显示，步行在 897 毫秒开放。安装位置属于模型推断，未变更导航路网。

## 2026-12-19 - 整合 200 项已验收立面更新

- 本地发布构建整合 60 栋追踪建筑的 157 项门窗装配和 43 项拉手安装。其中 16 个构件同时更新两项，只移除旧拉手三角面，保留门框材质并装回已核准的分区拉手。最终 184 个 GLB 沿用原有 ID。五份隔离的框体没有采用，其中两个入口仅更新合格拉手。[来源哈希和安装锚点](apps/web-preview/data/approved-facades.json) 可追溯原件和已验收版本。
- 室外场景完成加载后按距离和视角加载 173 个匹配当前站点版本的推断位置。入口沿用已有门槛数据，窗户依据对应立面窗格和间距选取代表位置。8 个与入口冲突、2 个窗面配对不完整、1 个对应开放式入口的构件仅保留在构件库。建筑卡可直达对应模型。近景层不改变路线、碰撞、拾取或追踪范围。
- 本地通过 216 项单元测试、23 项 Chrome 专项测试、格式检查、生产构建与全部 333 个构件的哈希核验。校园保留 611 栋建筑、170 个站点任务和 110 个景观块。浏览器对照抽查了门、窗和双窗。部署核验另记。

## 2026-12-18 - GitHub Pages 快速总览验收

- [Pages 已发布 d6fba77](https://github.com/williamQ96/open-campus-uo/actions/runs/50287962267)。在 RTX 5090 上以 1920 × 990 运行 Chrome，禁用缓存，三次独立测量均核对了新版脚本。彩色校园代理层分别在 662、691、704 毫秒就位，步行分别在 1,246、647、658 毫秒开放。独立操作实测在 635 毫秒确认视角旋转，在 911 毫秒确认人物移动。
- 对比 bdeab92 的三次冷启动，中位数变化为首次总览 515 至 595 毫秒，首栋精模 711 至 816 毫秒，场景接管 9.670 至 7.206 秒，全部加载 13.121 至 8.741 秒。新版全程耗时范围为 8.459 至 15.018 秒。下载量由 108.01 增至 108.94 MB，结果受测试设备和网络影响。
- 三次均完整加载 611 栋建筑，零建筑回退，170/170 站点任务、110/110 景观块全部完成，导航开放，无页面异常。第三秒后最长帧间隔为 58.1 毫秒。本地检查通过格式、构建、下游哈希、215 项单元测试和 14 项浏览器专项回归，含 HTTP 503 模拟恢复。高精 GLB 及建模队列未改动。

## 2026-12-18 - 避免单次站点服务错误使景观分块失效

- [Pages 已部署 ddb0a63](https://github.com/williamQ96/open-campus-uo/actions/runs/50287383353)。三次冷启动分别在 786、678、718 毫秒显示彩色总览。首次 ZIRC 站点文件返回 HTTP 503，景观回退到原有加载路径。之后两次均完成 110 个景观块。14 项本地浏览器回归通过。
- 建筑站点 GLB 或描述文件遇到 HTTP 502、503 或 504 时，在原任务内重试一次。遵守三秒以内的 Retry-After，更长的等待直接跳过重试。保留哈希检查和永久失败回退，浏览器回归新增步行期间模拟 ZIRC 503。此修正的线上结果另记。

## 2026-12-18 - 避免首屏提前编译精细人物着色器

- [Pages 已部署 57e2ffe](https://github.com/williamQ96/open-campus-uo/actions/runs/50286537321)。三次冷启动分别在 699、707、712 毫秒显示彩色校园，但场景组装阶段都有一帧耗时 142 至 158 毫秒，全部加载中位数为 18.47 秒。三次均载入 611 栋建筑和 110 个景观块。本地该版本通过 14 项浏览器专项回归。
- CPU 采样定位到精细人物载入后的首次渲染。预览继续显示简化人物，在最终场景中预热精细人物并在接管时传递姿态。场景清单首字节等待达到 45 毫秒时，允许最多八个站点任务并行，快速链路保留四个。两次本地总览测试在第三秒后均未出现超过 70 毫秒的帧。第一人称测试在景观加载阶段仍有一次 125 毫秒间隔。本次修正的 Pages 结果另记。

## 2026-12-18 - 首屏显示可交互的彩色校园

- 室外页预加载 234,130 字节的建筑、立面和树冠数据，以及 320,094 字节的正射地表图。611 栋建筑采用按面积提取的颜色、共享的 KTX2 RGBA8 窗格及法线贴图和 Meshopt 压缩几何。5,987 个树冠分片采用实例绘制，同一棵树可能包含多个分片。减淡启动迷雾，按景观块独立接替对应树冠。高精资源、视角优先规则及建模队列保留。
- 经校验的独立碰撞包为 436,174 字节，允许精模组装前步行。导航继续等待正式路网。资源过期或损坏时保留原回退路径。进度跟随实际工作量，取消十秒下限。在 apps/web-preview 启动 Vite 开发服务器后运行 `node scripts/bake-fast-campus.mjs http://127.0.0.1:5173/` 可重新导出，发布前复核数据并更新下游哈希。
- 旧版 Pages 三次冷启动中位数为白模总览 515 毫秒、精模接管 9.67 秒、全部完成 13.12 秒。本地生产构建在 Chrome 中一秒内显示彩色校园及树木，170 项任务、110 个景观块全部完成，建筑齐全。格式、生产构建、下游哈希和 215 项 Node 测试通过。发布与线上结果另记。

## 2026-12-16 - 线上核验配乐和地图加载

- [Pages 已部署 389c9a1](https://github.com/williamQ96/open-campus-uo/actions/runs/49867954377)。同一台 RTX 5090 桌面设备上，Chrome 冷缓存总览 565 毫秒，首个精模 1.17 秒，完整呈现 20.30 秒。中间进度最长停留从 6.74 秒降至 433 毫秒。第 3 秒后最长帧间隔为 39.4 毫秒，没有超过 100 毫秒的帧间隔。实测依赖网络条件。
- 线上 611 栋建筑全部加载，无模型回退，170/170 个任务结束，110/110 个分块显示。FLAC 仅请求一次，96 秒立体声循环、静音和恢复均通过。脚本重新生成的配乐与发布文件 SHA-256 一致。核验时独立的全量浏览器测试仍在运行。

## 2026-12-16 - 并行下载立面细节和环境分块

- [Pages 已部署 8d7a4a0](https://github.com/williamQ96/open-campus-uo/actions/runs/49866263776)。线上 Chrome 确认音乐仅请求一次，循环为 96 秒，静音与恢复正常，FLAC 哈希相符。611 栋建筑、170 个细节任务与 110 个分块齐全。两次冷启动耗时 33.95 和 33.97 秒。渲染仍流畅，但第二次记录中，串行下载立面文件时进度停在 47.8% 达 6.74 秒。
- 在场地任务进行时并行下载最多 4 个小型立面文件，随后按原顺序分帧安装，保留原始字节。首个景观分块独占优先，之后用原有的 3 个缓冲位并行下载，保留每帧上传上限、失败重试和哈希检查。
- 本地 Chrome 冷启动用时 10.60 秒。每次请求增加 85 毫秒延迟后耗时 17.93 秒，中间进度最长停留 465 毫秒。构建、格式、213 项单测、覆盖哈希与 11 个相关 Chrome 场景通过，覆盖延迟文件、镜头移动和单块失败。待 Pages 验证。

## 2026-12-16 - 《A Walk Down 13th》与地图分帧加载

- 用[原创的 40 小节配乐](scripts/generate-campus-score.py)替换默认的 Overworld。钟声、木管与小铜管组在轻快的行进节拍中轮流演奏主题。96 秒的 16 位立体声 FLAC 包含上一轮的尾音。Web Audio 解码后按音频时钟循环。低优先级下载不阻塞场景。静音或切到后台时同步暂停音乐和脚步声。
- 合并下方记录的启动优化。搭配最终版音乐，本地生产构建在桌面 Chrome（RTX 5090，1920 × 990）冷启动，总览 397 毫秒，首个精模 572 毫秒，完整呈现 10.63 秒。第 3 秒后最长帧间隔为 48.4 毫秒。611 栋建筑、170 个细节任务和 110 个环境分块全部完成，无模型回退。
- 构建、格式、213 项单测、686 个资产校验、查看器哈希和 5 个相关 Chrome 场景通过。延迟音乐响应后复测了静音和恢复步行，试听了循环接缝。本地候选版本，待发布到 Pages。下方记录的绘制调用数测试限制仍存在。

## 2026-12-16 - 校园启动分帧与画面过渡（本地）

- 对照录屏 3 秒以后的停顿，Chrome 性能采样定位到导航图反复重建、入口射线检测和 GPU 首次绘制。减少图与地形索引复制，分帧完成地形调整、路线连接、活动对象和入口准备。在总览仍可操作时分批预热着色器和顶点缓冲。静止视角交接时短暂淡出总览，交互或镜头变化时立即撤掉覆盖。
- 进度条和雾效按实际完成工作共同推进，正常帧率以约 10 秒为节奏，慢帧与减少动态效果另行处理。完整场景、相机、碰撞和导航范围保持不变。未改变输出资产或上游版本。
- 本地生产构建，桌面 Chrome、RTX 5090、1920 × 990、禁用缓存，原版与新版各三次。第 3 秒至景观和雾效完成期间，每轮最长动画帧间隔的中位数由 955 ms 降至 36 ms，超过 100 ms 的间隔合计由 14 次降至零。首帧中位数 395 → 401 ms，完整加载中位数 8.42 → 10.63 秒。611 栋建筑、170 项细节和 110 个景观块均已加载。390 × 800 视口通过，强制软件渲染仍慢，约 37.5 秒。
- 构建、格式检查、213 项单测通过。12 项浏览器用例通过 11 项。关闭活动后的绘制调用断言要求小于 180，原版和修改版均为 863，原断言保留。仅本地验证，尚未提交、推送或部署。

## 2026-12-16 - 线上验收七栋建筑停追

- [Pages 已部署 c13fcbc](https://github.com/williamQ96/open-campus-uo/actions/runs/49756208615)。线上 Chrome 与发布前对照，611 栋建筑的 ID 和名称保持一致。84 个标签与可选 ID 完全一致，527 栋仅作背景。170 项精细任务与 110 个景观块全部加载，未出现模型回退。
- 七项逐一搜索并回车均未打开建筑卡片，Straub Hall 对照仍能选中。抽测的旧室内链接返回校园，模型研究页的旧片段链接没有请求已停追的模型，页面显示 314 项。公开资产文件无改动。

## 2026-12-16 - 七栋建筑停止追踪

- 将下方七个稳定 ID 加入[背景名单](apps/web-preview/data/building-scope.json)，停止后续细化与室内工作。保留外观模型和碰撞，移除标签、搜索、选择、建筑卡片和室内入口。611 栋建筑中 84 栋可选，527 栋作为背景。
- 模型研究页复用同一名单。相关 19 个条目从浏览、搜索和链接定位中隐藏，原有 333 份 GLB 均保留，展示 314 项。
- 发布前完成格式、208 项单测、生产构建及桌面浏览器复核。逐项对照发布前后的外观名称和 ID，七项搜索并回车均未触发选择，标签与可选名单准确减少七项。用实际名单另测独立与合批网格的命中判定，Straub Hall 仍可选。

| 建筑 ID | 名称 |
| --- | --- |
| `alder-gopuran` | Gopuran Building · Webfoot Bar & Grill |
| `roof-2cbfcd06` | Pi Kappa Alpha House |
| `roof-5f1a5ce2` | The Lewis |
| `roof-e3c224a3` | Millrace Gardens North Building |
| `garden-detached-170532` | Unnumbered building west of 1805 Garden |
| `roof-f0cd697a` | Zebrafish International Resource Center |
| `roof-8826f960` | Millrace 3 |

## 2026-12-15 - 线上验收模型研究页

- [Pages 已部署 bff17e0](https://github.com/williamQ96/open-campus-uo/actions/runs/49747896385)。线上 Chrome 验证了 [333 个模型](https://williamq96.github.io/open-campus-uo/studies/) 的清单摘要和每个 GLB 的字节数及 SHA-256。桌面和 390 像素宽手机布局、筛选、切换视角与下载均通过。
- 从校园 About 页签可打开研究页。校园本身未请求研究页的 GLB，611 栋建筑（91 栋追踪、520 栋背景）加载完成，170 项精细任务完成，110 个景观块显示完毕。未发现回退模型、失败的景观块或页面错误。

## 2026-12-15 - 发布校园构件试装展示页

- 新增[模型研究页](https://williamq96.github.io/open-campus-uo/studies/)，可从 Settings / About 的 About 页签进入。支持按建筑和类型筛选、旋转、预设视角及单件 GLB 下载。校园首页不请求展示页模型。
- 共 333 个条目，涉及 76 栋追踪建筑及校园公共设施，包括 95 组入口、75 组双窗、103 个单窗、32 项细部与设施、28 件独立门扇和外框。优先展示通过局部配合检查的组合，未重复上架其中的单件。未完成的试装、后台任务和未通过项不在本次范围内。
- 采用经过本地几何检查和目视复核的模型。局部尺寸、构件比例与材质含推断，场地位置未经实测。正式场景、碰撞、导航和追踪名单未改。记录下游构建入口和资料文件的覆盖，保留原有上游版本。
- 发布前验证通过，包括格式检查、208 项单元测试、生产构建、桌面与手机布局、筛选和下载，以及 333 件 GLB 的文件大小和 SHA-256。线上验收另记。

## 2026-12-14 - 验证步行覆盖修复上线

- [Pages 已部署 8ef33b2](https://github.com/williamQ96/open-campus-uo/actions/runs/49359489101)。线上抽查的 11 个文件（含实际校园主脚本）与本地正式构建的 SHA-256 全部一致。
- 线上 Chrome 加载 611 栋建筑（91 追踪、520 背景），170 项精细任务全部结束，110 个景观块全部显示。无建筑回退、请求失败或页面错误。本地桌面与手机测试确认暂缓的北侧院落连接带未纳入场景。
- 发布版沿用 38 个覆盖包。107 包研究表和本地派发工具未纳入公开构建。

## 2026-12-14 - 修复步行覆盖舍入后的非法环

- 修复 Friendly–Collier–McKenzie 和 Bean–Moss 的非法环，包括 Bean–Moss 严格吸附范围。保留发布版 38 条记录及顺序。舍入后无法可靠表示的覆盖将报错。
- 前后两版浏览器构建均加载 611 个模型，20 条路线与 196 次有向吸附结果完全一致。[北侧院落连接带继续暂缓](docs/yard-link-decision-2026-12-14.md)。216 个临街候选段仍待逐项裁决。
- 发布前本地验证，未改查看器与管线锁定版本。

## 2026-12-13 - 复验 GitHub Pages 景观版本

- [Pages 已部署 c67bf7c](https://github.com/williamQ96/open-campus-uo/actions/runs/49237432832)。线上首页、场景配置、首屏概览、景观分块目录和九个场景描述文件与本地生产构建的 SHA-256 一致。更新网格探针，复核灌木替换前后 Knight 的八处保护带和 Johnson 的五处开放区域，22 个不同的定向浏览器用例全部通过。
- 全新 Chrome 会话加载 611 个外模（91 栋追踪、520 栋背景），170 个精细任务全部结束，110 个景观分块全部显示。请求失败、页面异常和低模回退均为零。Dorris 和 Kelley 的可见碎石路面与行走支撑高差低于 1 毫米，Science Walk 的铺面采样与站立高度相符。此处记录的是本次发布验证，独立的全仓浏览器检查当时仍在运行。

## 2026-12-13 - 更新纪念广场、Science Walk 与校园纪念树

- 调整先驱公墓纪念广场、GAR 区域、墓碑、Kelley Drive 和 Risdon Lane。只裁切核对一致的草地三角面，分开处理可见铺面和隐藏的行走支撑。更新内部网格及 Rankin 的前置哈希。加入 Agate Green 旁的 Science Walk、Deschutes 连廊、五块树牌及纪念树种植区。保留发布版渐进加载与首屏雾效。
- [发布说明和沿街筛查表](docs/campus-landscape-2026-12-13.md) 收录 495 段研究快照。已逐项核对 611 个建筑 ID 及每段 25 米范围的去重邻接集合。91 栋追踪、520 栋背景的名单不变。待实测的院落连接带、East 17th 补段、Glenwood 延伸及 Millrace 提案暂缓。研究候选表不控制线上通行。
- 七套模型与描述文件逐字节复建一致。38 条导航覆盖记录与独立重建相符，110 个景观分块文件未变。通过 685 项资产校验、查看器哈希、校园范围、语义活动及地表检查。格式、207 项单测及生产构建通过。浏览器覆盖场景加载、升级时移动、单包失败及路面和支撑检查。旧灌木预期比已归档场景多两株。Dorris 保持原采样坐标并分别核对新可见网格与脚下支撑。
- 在下游发布树准备 Pages 版本，保持上游模板锁定不变。部署和线上复验另行记录。

## 2026-12-03 - 发布首屏退雾

- Overview 首帧以初始焦点为中心，保留半径 110 米的清晰区。清晰范围随建筑精模、地面和景观分块逐步扩大，最后恢复地理边缘雾。镜头移动和场景切换时，退雾焦点固定在校园坐标。
- Pages 发布工作树通过 207 项单测、四项 Playwright 定向回归、格式检查、查看器哈希、677 项归档资产检查和生产构建。浏览器回归覆盖手机首帧、建筑和地面渐进加载、景观加载期间旋转镜头、单块景观失败和启动重试面板。查看器改动推送到 main 后触发 Pages 部署。[桌面同视角对比](D:/github/opencampus-interior-research-20261116/exterior-l2/startup-fog-20261201/tuned/desktop-loading-haze.jpg)。
- GitHub Pages 已成功部署 `b8d6529`。线上总览数据和查看器脚本的 SHA-256 与发布构建一致。桌面 Chrome 冷缓存实测，清晰半径从 110 米扩大到建筑升级阶段约 364 米、景观加载前约 734 米，随后恢复最终地理边缘雾。611 个建筑外模、166 项精细任务和 110 个景观分块全部完成。场景切换时镜头和焦点保持稳定，最终雾效开关有效，测试未记录 HTTP 错误或浏览器错误。[Pages 部署记录](https://github.com/williamQ96/open-campus-uo/actions/runs/47063211567) · [线上浏览器记录](D:/github/opencampus-interior-research-20261116/exterior-l2/startup-fog-20261201/pages-b8d6529/desktop.json)。

## 2026-12-01 - 校园首屏从中心向外退雾

- 首屏沿用既有雾色，以 Overview 初始焦点为清晰区中心。清晰范围随建筑精模、地面和景观分块进度平滑向外扩张。焦点固定在校园坐标，精模切换沿用同一退雾状态，完成后回到既有地理边缘雾。启用减少动态效果时，首帧直接采用最终雾效。

- 冷缓存桌面和手机视口 Chrome 均验证清晰半径从 110 米开始，随两阶段加载增长，镜头和雾效焦点在切换时保持稳定。两种视口均完成 611 个建筑外模、166 项精细加载和 110 个景观块。最终雾效开关、减少动态效果、207 项单测、格式、归档资产、查看器哈希和生产构建均通过。总览和精细场景共用雾效配置，总览仍包含全部 611 个建筑轮廓。退雾改动保留在 Pages 发布工作树，待提交。[浏览器记录](D:/github/opencampus-interior-research-20261116/exterior-l2/startup-fog-20261201/tuned/verification.json)。
- 三项 Playwright 回归在本地通过，覆盖手机首帧清晰焦点、建筑精模加载期间向外退雾，以及旋转 Overview 视角、景观块两次返回 404 后仍能完成退雾。[桌面同视角对比](D:/github/opencampus-interior-research-20261116/exterior-l2/startup-fog-20261201/tuned/desktop-loading-haze.jpg)。
- 12 月 2 日复跑上述三项回归和启动重试用例，全部通过。精细场景清单返回 503 时，总览仍可交互，并显示重试面板。生产构建在桌面冷缓存下加载了 611 个建筑外模和 110 个景观块，退雾正常完成，网络请求和浏览器均无错误。启用减少动态效果时，首帧直接采用最终雾效。[桌面浏览器记录](D:/github/opencampus-interior-research-20261116/exterior-l2/startup-fog-20261201/recheck-20261202/desktop.json) · [减少动态效果的浏览器记录](D:/github/opencampus-interior-research-20261116/exterior-l2/startup-fog-20261201/recheck-20261202/reduced.json)。

## 2026-12-01 - 接通 Moss Street 至实际东 17 街路口

- 完成东 15 街路口、Moss 双侧步道、校园横向步道、南侧停车场过街、Kalapuya Ilihi 东步道和东 17 街路口，四个场地包共新增 263 条室外步行边。东 17 街路口复建市府编号 435、3144 的两处标线过街、八处坡口、两条无标线接驳、路侧停车与植床。2025 年 TIGER 道路中心线表明，实际车行路口在校园横向步道以南约 118 米。更正前两段的场地标题和台账地名，保留原证据锚点。模型按注明日期的航片和街景重建。[场地复核](docs/glenn-starlin-courtyard-2026-11-28.md#moss-street-and-the-verified-east-17th-avenue-junction)。

- 研究预览的冷缓存桌面与手机 Chrome 均加载 611 个建筑外模。东 17 街路口通过 2,192 个新增路线采样、854 个前置路线采样、36 个条纹检查、18 个彩色圆点检查及 40 个坡口检查。10 次键盘步行和两次模拟 404 回退均通过。[研究验证](D:/github/opencampus-interior-research-20261116/exterior-l2/moss-east17-junction-20261201/verification.json)。

- 发布工作树中四个场地包各重建两次，产物逐字节一致，保留 33 条既有路线覆盖记录。重导出景观索引，110 个景观块的 GLB 逐字节一致。677 项归档资产、查看器哈希、206 项单元测试、生产构建、格式检查和 Ruff 检查通过。本批通过下游 GitHub Pages 工作流发布。

## 2026-12-01 - 发布 Bean Hall 南侧步道、楼梯与自行车棚

- 本次 Pages 发布接通 Bean Hall 两处南侧入口，并将东 15 街北侧步道延伸至 Bean East 自行车棚与 Moss Street 西北角坡口。四套场地各重复导出两次，模型和描述文件均按字节一致。保留既有 30 项路线覆盖，新增三项。110 个景观块模型与上一版逐字节一致，重新生成的目录校验当前场景配置和已安装场地描述。Glenn Starlin 作为前置场地时也按其配置校验 10 条路径。
- 206 项单元测试、669 项归档资产、查看器哈希、格式、Ruff、生产构建以及地形、场景活动和校园扩展检查均通过。已在 Pages 发布工作树验证。推送到 main 后触发 Pages 部署。

## 2026-12-01 - 接通东 15 街步道、Bean East 车棚与 Moss Street

- 配准 545.128 平方米铺面、48.618 平方米种植地、两座自行车棚和 14 个代表性车架。74 条室外步行边连接东 15 街北侧步道、Moss Street 西侧、车棚和两个坡口。补建触感铺装、路缘、路灯、消防栓、路桩和尽头牌。设施与棚顶断面采用影像估算。[场地复核](docs/glenn-starlin-courtyard-2026-11-28.md#bean-east-shelters-and-moss-street-west-approach)。
- 桌面和手机冷缓存均加载 611 个建筑外观，并通过 2,342 个新路线点、530 个周边点、18 个棚顶检查点、26 个车架与立柱碰撞点、6 个设施检查和两处触感铺装检查。12 次键盘实走、两次 GLB 404 回退、83 项既有路线覆盖、六个保留的南入口网格、两套场地重复导出、五项服务哈希、685 项归档资产、203 项单元测试、构建、格式、Ruff 和查看器哈希均通过。研究工作树验证通过，纳入本次发布。[前后对照](D:/github/opencampus-interior-research-20261116/exterior-l2/bean-moss-walk-20261201/bean-moss-comparison.jpg) · [验证](D:/github/opencampus-interior-research-20261116/exterior-l2/bean-moss-walk-20261201/verification.json)。

## 2026-12-01 - 接通 Bean Hall 南入口楼梯和斜向步道

- 补建西侧斜向步道、两段楼梯、中层走道、东 15 街延伸段、四处花坛和一盏绿杆球灯。新增 323.286 平方米铺面与 64 条室外步行边，按 2023 年地面剖面校准南侧门槛和平台。踏步的单级尺寸及植株形态采用影像估算。[场地复核](docs/glenn-starlin-courtyard-2026-11-28.md#bean-hall-south-commons-approach)。
- 桌面和手机冷缓存均加载 611 个建筑外观，并通过 2,172 个新路线采样、616 个邻近路线采样、24 个踏步核验点、扶手与墙体碰撞和四处花坛检查。最大落脚面偏差为 4.00 毫米。六次键盘实走及两次 GLB 404 回退通过。82 项既有路线覆盖、四组对照资产、219 个地形接缝点、七项已服务资源哈希、683 个归档资产、203 项单元测试、构建、Ruff、格式和查看器哈希通过。研究工作树验证通过，纳入本次发布。[前后对照](D:/github/opencampus-interior-research-20261116/exterior-l2/bean-south-walk-20261201/bean-south-commons-comparison.jpg) · [验证](D:/github/opencampus-interior-research-20261116/exterior-l2/bean-south-walk-20261201/verification.json)。

## 2026-12-01 - 复建 Bean Hall 南侧室外楼梯

- 配准下行楼梯、两侧挡墙与扶手、闭合栅门、6 个地形网格和 24.989 平方米接驳、踏步及平台。9 条步行边将东 15 街北侧步道接至门前。9 级踏步总落差约 1.36 米，单级尺寸、扶手和墙体断面参考影像估算。[场地复核](docs/glenn-starlin-courtyard-2026-11-28.md#bean-hall-south-exterior-stair-and-gated-landing)。
- 桌面和手机冷缓存均加载 611 个建筑外观，并通过 27 个落脚点、6 个扶手、10 个挡墙、228 个楼梯路线采样及 3,962 个周边采样。键盘实走通过上下楼，并在闭合栅门前停住。两次模拟 GLB 404 均恢复原地形并保留全部建筑外观。两次导出一致，343 个接缝标高、81 个既有路线覆盖项目、681 个归档资产、203 项单元测试、生产构建、Ruff、格式及查看器哈希均通过。研究工作树验证通过，纳入本次发布。[前后对照](D:/github/opencampus-interior-research-20261116/exterior-l2/bean-south-stair-20261201/bean-south-stair-comparison.jpg) · [验证](D:/github/opencampus-interior-research-20261116/exterior-l2/bean-south-stair-20261201/verification.json)。

## 2026-12-01 - 发布博物馆过街线与东 15 街北侧步道

- 本次 Pages 发布纳入 Glenn Starlin 北门廊设施、博物馆过街线与名牌，以及东 15 街北侧步道和 Unthank 接驳。发布工作树两次导出的几何和描述文件均与已验证的研究成果按字节一致。其余 29 项路线覆盖和全部 110 个景观块 GLB 与上一版一致。206 项单元测试、663 项归档资产、查看器哈希、格式、Ruff 与生产构建通过。冷缓存发布预览核对了 611 个建筑外观几何 ID，并通过 10 个新路线方向的 3,398 个采样点。键盘双向实走通过北侧步道和东侧接驳。模拟场地 GLB 404 时保留全部 611 个模型并恢复原地形。Bean Hall 南侧楼梯仍在核对现场资料。

## 2026-12-01 - 接通东 15 街北侧步道与 Unthank 南庭院

- 补建 1,066.564 平方米人行道与室外前场铺面、两条 Unthank 南侧斜道及 Bean 楼间通道。五条支路共 74 条导航边接入博物馆过街点。补建 286.607 平方米植床、20 组代表性灌木和四盏灯，按 DOGAMI 2023 年地形数据配准 60 格局部地形。构件尺寸、道路剖面和植被为估算。[场地复核](docs/glenn-starlin-courtyard-2026-11-28.md#east-15th-north-sidewalk-and-the-unthank-approaches)。
- 桌面和手机冷缓存各加载 611 个建筑外部模型，通过 3,398 个新路线采样、1,046 个邻近路线采样、四个灯具和五个坡面检查。桌面键盘在人行道和东侧坡道双向实走通过。强制 GLB 404 恢复既有地形并保留全部 611 个外部模型。重复导出、12 个既有网格、6,740 个既有铺装三角面、340 个地形边界控制点、Knight Museum 楼梯按字节复现、六项服务资源、203 项单测、679 项归档校验、查看器哈希、Ruff、格式及生产构建通过。改动留在研究工作树验证通过，纳入本次发布。[前后对照](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-fifteenth-north-walk-20261201/north-sidewalk-comparison.jpg) · [验收记录](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-fifteenth-north-walk-20261201/verification.json)。

## 2026-12-01 - 复建博物馆过街线与路边名牌

- 按三期航片与 2024 年 7 月街景配准 12 道过街标线、两侧接驳和双面博物馆名牌。加入 15.530 米过街路线及十条导航边，替换一条偏移的步行边。牌高、路缘与接驳高程为估算。[场地复核](docs/glenn-starlin-courtyard-2026-11-28.md#east-15th-crossing-and-museum-wayfinding)。
- 桌面和手机 Chrome 冷缓存各加载 611 个外部建筑模型，通过 336 个过街采样、1,044 个附近路线采样、标线及名牌检查。桌面键盘双向各实走 14.95 米。强制场地 GLB 404 仍保留 611 个外部模型及 1,020 个可用路线采样。重复导出、十个既有网格、3,676 个既有步道三角面、其余 80 项路线覆盖、五项服务资源、203 项单测、679 项归档校验、查看器哈希、格式、Ruff 和生产构建通过。改动留在研究工作树验证通过，纳入本次发布。[同视角对照](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-north-sign-20261201/museum-frontage-comparison.jpg) · [验收记录](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-north-sign-20261201/verification.json)。

## 2026-12-01 - 细化 Glenn Starlin 庭院北门廊和座椅

- 按三期航片、博物馆近照和开放许可庭院照片配准三盏球灯和一张木长椅，为四根圆木柱补建金属护套。清除与座椅重叠的两块推断石件。具体落点及构件尺寸为影像估算。[场地复核](docs/glenn-starlin-courtyard-2026-11-28.md#north-gateway-lamps-bench-and-post-sleeves)。
- 桌面和手机 Chrome 冷缓存各加载 611 个室外建筑模型，通过三盏球灯、四个柱脚护套、六根坐面木条、八个通行点及八个方向的 1,040 个步行采样。强制 GLB 404 仍保留 611 个外部模型，并通过 1,020 个可用线路采样。两次导出、八个既有网格、路线覆盖、五项服务资源、203 项单测、679 项归档校验、查看器哈希、格式、Ruff 和生产构建通过。改动在研究工作树验证通过，纳入本次发布。[同视角前后对照](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-basalt-courtyard-20261201/north-entry-comparison.jpg) · [验收记录](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-basalt-courtyard-20261201/verification.json)。

## 2026-12-01 - 发布 SRC 北门廊与 Mays 日晷细节

- 本次纳入 SRC 北门廊、Mays 晷面、时差表和镶嵌，以及 Science Walk 东侧长椅与前场。两个场地的模型与描述文件均按字节复现研究版本。西侧 Science Green 描述文件更新东侧依赖。导航覆盖保留其余 28 项。重建环境块索引，110 个块模型按字节一致。206 项单元测试、663 个归档资产校验、查看器哈希、格式、Ruff 和生产构建通过。

## 2026-12-01 - 细化 Mays 日晷刻字与西侧时差表

- 按 2025 年 11 月校方实拍复建绿锈盘面、两圈拉丁铭文、纪念字样、方位玫瑰、透空晷针和十二月时差表。补建 1.382 平方米近旁镶嵌铺面。字体、拼缝和小构件尺寸为估算。[场地复核](docs/science-green-sundial-2026-11-27.md#mays-sundial-face-and-equation-table)。
- 桌面与手机冷缓存各核对 611 个外部建筑、34 次刻字探测、12 次牌面探测、49 次镶嵌铺面探测和 2,170 个既有路线采样。强制 GLB 404 提供既有地面和外部建筑回退。重复导出、九个既有网格、六个依赖包重建、七项资源哈希、路线覆盖、203 项单测、679 项归档校验、查看器哈希、格式、Ruff 和生产构建通过。经逐字节比对更新两个 Franklin 导出器的旧 Onyx 来源哈希。改动留在研究工作树。[同视角前后对照](D:/github/opencampus-interior-research-20261116/exterior-l2/mays-sundial-engraving-20261201/mays-sundial-comparison.jpg) · [验收记录](D:/github/opencampus-interior-research-20261116/exterior-l2/mays-sundial-engraving-20261201/verification.json)。

## 2026-12-01 - 接通 SRC 北入口前场与门廊

- 按校方图纸和多期影像复建三组双扇门、玻璃塔、弧形金属雨棚及 18.833 平方米门前铺装。局部调低两格地形，新增三条步行边接至室外门口。坡度、门槛和雨棚剖面为估算。[场地复核](docs/east-fifteenth-hayward-review-2026-11-27.md#student-recreation-center-north-entrance-porch)。
- 桌面与手机 Chrome 各核对 611 个建筑外部模型和六个方向的 972 个路线采样。第一人称键盘进出验证通过，强制场地 GLB 404 后仍加载全部建筑。两次导出、14 个既有网格、3,528 个既有地形三角面、103 条既有步行边、416 个铺装探测、五项资源哈希、679 项归档校验、203 项单元测试、查看器哈希、格式检查、Ruff 和生产构建通过。改动留在研究工作树。[同视角前后对照](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-porch-20261201/src-north-porch-comparison.jpg) · [验收记录](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-porch-20261201/verification.json)。

## 2026-11-28 - 补建 Science Walk 东侧长椅和前场

- 按 2018 年地面影像与 2023、2025 年航片配准四张木长椅、33.700 米花坛墙、49.716 平方米植床及 55.957 平方米混凝土铺面。用七条导航边将建模步道向东延伸 21.449 米，接到有顶通道西侧。材质、构件尺寸及九处低植为影像估算。本地改动尚未提交。[场地复核](docs/science-green-sundial-2026-11-27.md#science-walk-east-forecourt-bench-row)。
- 桌面和手机冷缓存均加载 611 个室外模型和 541 项资源，各通过六个东侧路线方向、1,590 个落脚点、42 个铺面与接缝检查、100 个坐面探点、四处椅背及碰撞和 20 个矮墙探点。497 个东段路线探点命中新铺面，接缝最大高差 5.88 毫米。桌面键盘实走 12.84 米。既有八个路线方向和 2,920 个采样点一致。缺件时保留 East 13th 铺面和 611 个室外模型。五个既有网格、1,611 个旧铺面三角面、西环道模型、3,938 次静态射线、重复导出、七个服务哈希、655 项资产归档、查看器校验、202 项单测和构建均通过。[前后对照](D:/github/opencampus-interior-research-20261116/exterior-l2/science-green-fixtures-20261128/science-walk-east-forecourt-comparison.jpg) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/science-green-fixtures-20261128/comparison.json)。

## 2026-12-01 - 发布 SRC 北入口接驳和自行车停车区

- 本次发布包含北入口楼梯与前场、西侧缓坡与花坛、两座车棚和东梯花坛。SRC 场地描述可登记 16 条路径。发布工作树复建的 GLB、描述文件和路线覆盖数据逐字节一致，206 项单元测试、663 项归档校验、查看器哈希、格式检查、Ruff 和生产构建均通过。
- 桌面 Chrome 冷缓存核对 611 个外部建筑几何 ID、110 个环境块、159 项细化任务、16 处踏步、18 处车棚屋面及 10 个方向的 1,216 个路线采样。三段楼梯均通过第一人称键盘双向实走，强制场地 GLB 404 后仍载入 611 个外部模型。

## 2026-12-01 - 配准 SRC 东梯花坛与分层挡墙

- 按多期地面照与航片复原三块分层花坛、折返砖墙、东侧楼名牌、观赏树与梯旁铺装。沿新铺装范围裁掉旧广场重叠面。墙高、冠幅及植株尺寸为估算。[场地复核](docs/east-fifteenth-hayward-review-2026-11-27.md#student-recreation-center-east-stair-garden)。
- 桌面与手机冷缓存各加载 611 个外部模型，通过 7 处墙体、3 处牌面和 426 个既有路线采样。第一人称键盘双向走通三段梯，强制场地 GLB 404 后仍载入全部外部模型。重复导出、11 个既有网格、裁剪范围外的既有植栽网格、16 处既有踏步、103 条路线边、516 处单层铺装采样、五项本地资源哈希、679 项归档校验、203 项单元测试、格式检查、Ruff 和生产构建通过。已在研究工作树验收并纳入本次发布。[同视角前后对照](D:/github/opencampus-interior-research-20261116/exterior-l2/src-east-stair-garden-20261201/src-east-garden-comparison.jpg) · [验收记录](D:/github/opencampus-interior-research-20261116/exterior-l2/src-east-stair-garden-20261201/verification.json)。

## 2026-12-01 - 复原 SRC 北侧自行车停车区

- 按航片和街景配准两座桶形车棚、四根立柱、15 个代表性车架及停车区铺装。新增 12 条导航边接两座棚的通道。将既有过街和人行道的两段连续路径合为一个描述记录，保留已登记 91 条路线边。[场地复核](docs/east-fifteenth-hayward-review-2026-11-27.md#student-recreation-center-north-bicycle-parking)。
- 桌面与手机冷缓存各加载 611 个外部模型，核对 18 处屋面、四根立柱、15 处车架碰撞、15 处棚间净空和 432 个路线采样。第一人称键盘通过两个车棚的进出实走，强制场地 GLB 404 仍载入全部外部模型。重复导出、九个既有网格、262 处棚下净高、111 处旧人行道控制点、五个本地资源哈希、679 项归档校验、203 项单元测试、查看器哈希、格式检查、Ruff 和生产构建通过。已在研究工作树验收并纳入本次发布。[同视角前后对照](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-bike-shelters-20261201/src-bicycle-parking-comparison.jpg) · [验收记录](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-bike-shelters-20261201/verification.json)。

## 2026-12-01 - 配准 SRC 西侧缓坡与入口花坛

- 按三期航片和地面照片补建连续缓坡、弧形花坛、砖边、两座柱灯、七根短柱及链条、花木和绿色楼名牌。增加 12 条路线边，经标线过街和南侧人行道接既有前场。坡道高程、植株尺寸和标牌剖面为估算。[场地复核](docs/east-fifteenth-hayward-review-2026-11-27.md#student-recreation-center-west-sloped-approach-and-entrance-garden)。
- 桌面和手机各加载 611 个外部模型，通过 137 个铺装点、358 个计算路线采样、45 处既有人行道控制点及花坛和构件探测。键盘实走双向通过，强制场地 GLB 404 仍载入全部外部模型。两次复建、16 处既有踏步、七个既有网格、182 处坡度采样、79 条既有路线边、五项本地资源哈希、679 项归档校验、203 项单元测试、查看器哈希、格式检查、Ruff 和生产构建通过。已在研究工作树验收并纳入本次发布。[同视角对照](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-ramp-20261201/src-west-walk-comparison.jpg) · [验收记录](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-ramp-20261201/verification.json)。

## 2026-12-01 - 重建 SRC 北入口楼梯与前场

- 按地面影像和县航片复原三段梯、九道扶手、三座砖柱灯、东侧中间平台和共用高位前场。增加 25 条步行边，接上东 15 街南侧人行道和标线过街点。台阶高程和东侧上段级数为估算。[场地复核](docs/east-fifteenth-hayward-review-2026-11-27.md#student-recreation-center-north-stairs-and-terrace)。
- 桌面和手机冷缓存各加载 611 个外部模型，核对 16 处踏步、6 处碰撞、404 个新接驳采样和 904 个旧路径控制点。第一人称键盘实走通过三段楼梯的双向测试。强制场地 GLB 404 仍加载 611 个外部模型，匹配既有 954 个回退采样。两次导出、六个既有网格、117 处接驳外铺装控制点、五项本地资源哈希、679 项归档校验、203 项单元测试、查看器哈希、Ruff、格式检查和生产构建通过。已在研究工作树验收并纳入本次发布。[前后对照](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-stairs-20261201/src-north-stair-comparison.jpg) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/src-north-stairs-20261201/verification.json)。

## 2026-12-01 - 发布 Student Recreation Center 喷泉及 Outdoor Program Barn 临街景观

- 本次发布纳入已验收的喷泉、Barn 南梯植床、东 18 街路侧细节。发布工作树复建两个场景包及三个下游包，结果逐字节一致。路线覆盖一致，206 项单元测试、663 项归档校验、查看器哈希、格式检查、Ruff 和生产构建通过。桌面 Chrome 冷缓存核对全部 611 个建筑几何 ID，完成 110 个环境块和 159 项精细任务，并核验喷泉、Barn 台阶、植床、路缘、停车标线、标牌及既有路线。

## 2026-12-01 - 重建 Student Recreation Center 北侧玄武岩喷泉

- 按多期航片和地面影像补建 12.029 平方米下沉水池、19 件代表性玄武岩、11.600 米两翼砖墙和两座柱灯。用四个来源锁定的地形网格暴露池底。水景以静态几何表现照片中的运行状态。[场地复核](docs/east-fifteenth-hayward-review-2026-11-27.md#student-recreation-center-basalt-fountain)。
- 桌面与手机冷缓存各载入 611 个外部模型，核对 43 处人行道净空及八个方向的 904 个路线采样点。强制模拟 GLB 404 后恢复既有地形与回退路线。两次导出、85 处静态地面控制点、五项本地资源哈希、679 项归档校验、203 项单元测试、格式检查、Ruff 和生产构建通过。已在研究工作树验收，纳入本次发布。[同视角对照](D:/github/opencampus-interior-research-20261116/exterior-l2/src-basalt-fountain-20261201/src-fountain-comparison.jpg) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/src-basalt-fountain-20261201/verification.json)。

## 2026-12-01 - 配准 Barn 沿东 18 街的路缘和停车标牌

- 校正延伸到路侧的沥青，补建约 52.75 米路缘、85.16 平方米路侧种植带、三处车位标线及 2024 年停车标牌。牌杆由三个街景视角定位。路缘剖面和标牌高度为估算。[场地复核](docs/hayward-square-track-review-2026-11-27.md#east-18th-verge-curb-and-parking-panel)。
- 桌面与手机冷缓存各载入 611 个外部模型。床土、路缘、标线、标牌碰撞和净空核对通过，八个方向各端合计 944 处路线采样与基线一致。场景 GLB 404 回退、两次导出、66 个带外地面控制点、三个下游包复建、九项本地服务哈希、679 项归档校验、203 项单元测试、格式检查、Ruff 和生产构建通过。已在研究工作树验收，纳入本次发布。[前后对照](D:/github/opencampus-interior-research-20261116/exterior-l2/barn-entry-sign-20261201/east-18th-verge-comparison.jpg) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/barn-entry-sign-20261201/verification.json)。

## 2026-12-01 - 配准 Outdoor Program Barn 南梯两侧植床

- 按县航片和 2024 年街景配准两处共 65.016 平方米的植床，补建 11 组代表性灌木。沿用台阶、前场、道路、步行面和原有乔木。品种、冠幅和实际株数采用估算。[场地复核](docs/hayward-square-track-review-2026-11-27.md#outdoor-program-barn-south-planting-beds)。
- 桌面与手机冷缓存各载入 611 个外部模型，核对 11 组灌木、6 处床土、12 处通行净空，并匹配原来八个方向的 944 次路线采样。强制模拟 GLB 404 后仍载入全部外部模型，回退路线与旧版一致。两次导出、三个下游包复建、本地预览服务的九项哈希、679 项归档校验、203 项单元测试、格式检查、Ruff 和生产构建通过。已在研究工作树验收，纳入本次发布。[前后对照](D:/github/opencampus-interior-research-20261116/exterior-l2/barn-south-planting-20261201/barn-planting-comparison.jpg) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/barn-south-planting-20261201/verification.json)。

## 2026-12-01 - 在线验收 E 171、E 170 墓区及 Barn 南梯

- GitHub Pages 已部署 `c2d2697`。桌面 Chrome 和手机视口冷缓存各核对 611 个外部模型 ID，并加载完 110 个环境块和 159 项精细任务。每端通过 12 处 E 171 墓碑、14 次 E 170 横杆命中、8 根立柱、4 处碑顶、18 处 Barn 踏步、6 处扶手碰撞，以及 Barn 双向 6.264 米路线。墓园路线通过 2,797 个采样。线上 130 个文件的哈希与发布构建一致。[Pages run](https://github.com/williamQ96/open-campus-uo/actions/runs/46646325770) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/uo-bike-repair-l2-20261201/pages-online/release-verification.json).

## 2026-12-01 - 发布 E 171、E 170 墓区与 Barn 南梯

- 本批次包含三个已验收的室外细化。发布工作树通过 206 项单元测试、663 项归档校验、两个场景包复建、路线覆盖重建、六项资源哈希检查、格式检查和生产构建。

## 2026-12-01 - 重建 Outdoor Program Barn 南侧台阶

- 按街景、县航片和 DOGAMI 地形重建南侧接驳，加入六级代表性踏步、双侧绿扶手和 18.627 平方米低位前场，并接入东 18 街人行道。高差 0.86 米，双向路线均为 6.264 米。踏步实数待现场核对。[场地复核](docs/hayward-square-track-review-2026-11-27.md#outdoor-program-barn-south-stair-and-apron)。
- 桌面与手机冷缓存各载入 611 个外部模型，通过 18 处踏步、6 处扶手碰撞和新支路双向 56 次探测。既有六个方向的路线长度与原版一致，键盘实走可双向通过，强制模拟场地 GLB 404 仍载入全部外部模型。重复导出、三个下游包复建、203 项单元测试、679 项归档校验、查看器校验、格式检查和生产构建通过。已在研究工作树验证，纳入本次发布。[前后截图](D:/github/opencampus-interior-research-20261116/exterior-l2/uo-bike-repair-l2-20261201/barn-approach-comparison.jpg) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/uo-bike-repair-l2-20261201/verification.json)。

## 2026-12-01 - 复原 Griffin E 170 铁栏与碑顶

- 按 2016 年地面照片和现有边石配准东、北两侧共 12.150 米双横杆及八根立柱，加入两条窄碰撞带。细化阶梯基座与带四面小拱的圆顶，碑柱总高仍为 2.14 米。横杆和碑顶尺寸与表面颜色采用估算，门位和其余栏段待现场核对。[场地复核](docs/pioneer-cemetery-inner-grid-2026-11-27.md#griffin-e-170-ironwork-and-monument-cap)。
- 桌面 Chrome 和手机模拟冷缓存各加载 611 个室外模型，命中 14 处横杆、八根柱顶和四处拱顶，匹配邻近 E 171 的 12 个碑形及八个路线方向的 2,797 个支撑与碰撞探点。模拟细节 GLB 返回 404 时保留 611 个模型、四个基础方向及 1,612 个探点。两次导出、38 组保留网格、五个服务文件哈希、203 项单测、679 个归档核对、查看器哈希、Ruff、格式检查及生产构建通过。改动在纳入本次发布。[同视角对照](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-griffin-ironwork-20261201/griffin-comparison.jpg) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-griffin-ironwork-20261201/verification.json)。

## 2026-12-01 - 细化 Pioneer Cemetery 的 E 171 退伍军人墓区

- 按 1930 年编号图、墓园名录、地面照片及历史点云配准八块立碑和四块低碑，沿现有可见地表贴地放置，为八块立碑加入碰撞。碑形、尺寸和位置为估算，逐碑身份及碑文待现场确认。[场地复核](docs/pioneer-cemetery-inner-grid-2026-11-27.md#spanish-american-war-veterans-plot-e-171)。
- 桌面 Chrome 和手机模拟均以冷缓存加载 611 个室外模型，通过 12 个碑形探点，并与前版匹配八个路线方向共 2,797 个支撑及碰撞探点。细节 GLB 强制返回 404 时保留 611 个模型、四个基础路线方向和 1,612 个探点。重复导出、保留的 37 组网格、60 条静态射线、五个服务文件哈希、生产构建、203 项单测、679 个归档文件、查看器校验、格式检查和 Ruff 均通过。改动在纳入本次发布。[同视角对照](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-veterans-e171-20261201/e171-comparison.jpg) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-veterans-e171-20261201/verification.json)。
- 将 E 171 与 Walton 西段共用点云的采集时间更正为 2013–2015 年。点云文件头的 2017 年为文件创建时间。2017 年航片保留原日期。[NOAA 采集记录](https://www.fisheries.noaa.gov/inport/item/57407)。

## 2026-12-01 - 线上验证 Spangler 庭院、Walton 西段和 GAR 墓区

- GitHub Pages 已部署 `cf4e757`。桌面 Chrome 和手机模拟均以冷缓存核对 611 个室外模型 ID、110 个景观分块、159 项细化任务、12 个座椅和八个植床探点、55 个 Walton 探点、25 个 GAR 探点、15 个 Hayward 地表命中和 1,720 个路线探点。128 个线上文件的 SHA-256 与发布构建一致。包含资源缺失回退的 12 项定向浏览器检查在本地通过。 [GitHub Pages](https://github.com/williamQ96/open-campus-uo/actions/runs/46638925706) · [Verification](D:/github/opencampus-interior-research-20261116/exterior-l2/spangler-walton-gar-pages-20261201/online/release-verification.json).

## 2026-12-01 - 发布 Spangler 庭院、Walton 西段与 GAR 墓区

- 本批次含 Spangler 庭院座椅与植床、西 Walton 草地与墓碑边石、GAR 墓区铺装与纪念牌，以及 Hayward 地形与铺装诊断。参见下方本地证据及墓园的[西段墓碑](docs/pioneer-cemetery-inner-grid-2026-11-27.md#walton-avenue-west-plot-stones)和 [GAR 墓区](docs/pioneer-cemetery-landscape-review-2026-11-26.md#gar-plot-paving-and-the-2007-rededication-tablet)复核。
- 发布工作树重建两套场景资源后逐字节一致，29 项路线记录一致。生产构建、206 项单测、格式检查、663 个归档文件、查看器哈希和 128 个本地服务文件哈希通过。仅为墓园场景放行第九个步行地面范围，以覆盖 GAR 铺装。场景分块索引更新为两套新版描述文件的哈希。

## 2026-12-01 - 恢复景观地形与铺装的独立诊断

- 对采用独立地形与可行走网格的场地，按名称分别报告两层。Hayward 南侧平台可独立核对铺装和替换地形。按已锁定的植被裁切校准浏览器台账，包括美术馆挡墙旁的 230 号程序树。[Hayward 复核](docs/hayward-midblock-review-2026-11-27.md#hayward-pavement-and-terrain-diagnostics)。
- 桌面 Chrome 和手机模拟各在 12 处位置核对 15 个独立网格探点。两次模拟 GLB 返回 404 均保留 611 个室外模型。Hayward 回退恢复十株周边树，美术馆回退恢复一株程序树。生产构建、203 项单测、五个服务文件哈希、679 项归档、查看器哈希与格式检查均通过。改动保留在研究工作树。[验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/hayward-landscape-diagnostics-20261201/verification.json)。
- 历史景观与周边树木两组浏览器回归共 12 项通过。此前的两项历史景观失败已通过复测。[完整浏览器日志](D:/github/opencampus-interior-research-20261116/exterior-l2/hayward-landscape-diagnostics-20261201/dev-suite.log)。

## 2026-12-01 - 细化 Knight Library 南侧 Spangler 庭院

- 按县航片和艺术家的现场照片配准四张木长椅和两处嵌入式植床，恢复长椅下的铺装凹位，并调整 48.591 米庭院支路以绕开植床和灯杆。座椅尺寸、植床边框和植物形态为估算。三件雕塑灯的实际锚点及作品几何仍待核实。[场地复核](docs/southwest-campus-green-review-2026-11-27.md#spangler-south-garden-seating-and-inset-planting)。
- 桌面 Chrome 和手机模拟冷缓存各加载 611 个室外模型，均通过 12 个长椅探点、8 个植床碰撞探点、2,020 个登记路线探点和 2,112 个导航探点。模拟 GLB 返回 404 后，新旧版本均回退到 610 个室外模型。两次导出、六个字节一致的相邻资产包、80 项路径覆盖、15 个服务文件哈希、203 项单测、679 项归档检查、查看器哈希、格式检查、Ruff 和生产构建均通过。改动保留在研究工作树。[验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/spangler-south-garden-20261201/verification.json)。
- 整体历史景观浏览器测试的 Hayward 中段地表和示范树数量与断言有差异。用改动前的庭院文件复测后复现相同读数，座椅和植床碰撞以外的状态字段一致。[测试日志](D:/github/opencampus-interior-research-20261116/exterior-l2/spangler-south-garden-20261201/historic-landscape.log) · [基线对照](D:/github/opencampus-interior-research-20261116/exterior-l2/spangler-south-garden-20261201/historic-control.json)。

## 2026-12-01 - 接合 Walton Avenue 西段可核实的草地

- 依据多期 Lane County 航片与 2017 年点云的 65 个地面回波，补齐中央草地缺口并延伸靠 Kelley 的草地边缘。新增 49.961 平方米草地沿用既有坡面，草地宽度采用估算。其余树冠遮挡段的贯通仍待近期地面证据。[场地复核](docs/pioneer-cemetery-inner-grid-2026-11-27.md#walton-avenue-west-grass-continuity)。
- 桌面 Chrome 和手机模拟冷缓存各加载 611 个室外模型，均通过 27 个新增草地探点、13 个对照探点及 2,338 个支撑和碰撞探点。八条方向的路线与基线一致，西段仍绕行 293.037 米。模拟 GLB 返回 404 后仍加载 611 个室外模型，1,374 个路线探点通过。两次导出一致，1,590 个坡面探点、36 个保留网格、七个服务文件哈希、203 项单测、679 项归档、查看器哈希、格式检查及生产构建均通过。改动保留在研究工作树。[同视角对照](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-walton-west-continuity-20261201/walton-west-continuity-comparison.jpg) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-walton-west-continuity-20261201/verification.json)。

## 2026-12-01 - 发布 McKenzie 庭院南梯与 Dads’ Gates 接驳

- GitHub Pages 已部署 `fbd5e54`。桌面 Chrome 和手机模拟均以冷缓存核对 611 个室外模型 ID，加载完 110 个环境分块和 159 项细化任务，各通过 58.301 米路线双向共 668 个探点、36 个踏面探点、5 个立石碰撞点、4 个树干碰撞点和 9 个横道标线探点。126 个线上文件哈希与发布构建一致。本地两次注入 404 均保留 611 个模型。[部署](https://github.com/williamQ96/open-campus-uo/actions/runs/46630945618) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/mckenzie-approach-pages-20261201/online/release-verification.json)。

## 2026-12-01 - 接通 McKenzie 庭院南梯与 Dads’ Gates 轴线

- 按县航片、校方地图及点云配准南侧转折步道，补建 52.529 平方米混凝土、三条横道标线、10.280 平方米植床和四株登记树。新增 30.495 米接驳至现有轴线路网。树冠遮挡下的宽度、坡度和树冠形态为估算。[场地复核](docs/friendly-collier-mckenzie-exterior-review-2026-11-24.md#upper-approach-to-dads-gates-axis)。
- 桌面 Chrome 和手机模拟冷缓存各加载 611 个室外模型。两端各通过 58.301 米庭院至轴线双向路线的 668 个采样、四处树干碰撞、九个标线探点及 1,540 个周边路线采样。邻近草地路线绕开 119 号雪松后双向各增加 6.442 米。两次模拟 GLB 返回 404 均保留 611 个模型。两次导出一致，80 项路线记录、七个服务文件哈希、格式检查、Ruff、203 项单测、679 项归档、查看器哈希和生产构建均通过。已在研究工作树验证，纳入本次发布。[验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/mckenzie-campus-approach-20261201/verification.json)。

## 2026-12-01 - 重建 McKenzie 下沉庭院南侧下段楼梯

- 依据原始平面图、历史与现状照片及 2017 年点云定位南侧楼梯。补建 12 级踏步、双侧栏杆、混凝土平台及 25.153 米的庭院至平台步行路线。修正六块地形网格及 25 个覆盖踏步的旧草地三角面，路线端点沿实建接驳范围接入。尺寸和上段通往校园步道的走线仍待核实。[场地复核](docs/friendly-collier-mckenzie-exterior-review-2026-11-24.md#south-stair-and-landing)。
- 桌面 Chrome 和手机模拟各加载 611 个室外模型，各通过 36 个可见踏步探点、24 个栏杆碰撞探点、338 个双向楼梯路线采样和 1,500 个周边路线采样。第一人称键盘双向实走通过。模拟 GLB 返回 404 时保留 611 个模型，1,486 个路线采样通过。两次导出一致，两个相依场地可重现。79 项路线记录、格式检查、Ruff、203 项单测、三栋建筑的浏览器回归、677 项资产归档、查看器哈希和生产构建均通过。已在研究工作树验证，纳入本次发布。[验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/mckenzie-east-stairs-20261201/verification.json)。

## 2026-12-01 - 补建 McKenzie 下沉庭院立石

- 依据 2023 年县航片和校方 2024 至 2025 年照片，把立石配准到南侧长椅旁，建模为折面石体并设置碰撞。立石与 Steve Gillman 1979 年作品《Keeper》的对应关系为推定，1.50 米高度和剖面为估算。[场地复核](docs/friendly-collier-mckenzie-exterior-review-2026-11-24.md#standing-stone-beside-the-south-seat)。
- 桌面 Chrome 和手机模拟冷缓存各加载 611 个室外模型，各通过五个立石碰撞探点、三个净空对照点、144 个庭院步行采样和 1,500 个周边路线采样。模拟 GLB 返回 404 时保留 611 个室外模型，1,486 个可用路线采样通过。两次导出一致，七个原网格、两个相依场地和 79 项路线记录通过比对。格式检查、Ruff、202 项单测、677 项归档、查看器哈希和生产构建均通过。已在研究工作树验证，纳入本次发布。[验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/mckenzie-keeper-20261201/keeper-verification.json)。

## 2026-12-01 - 补建 McKenzie Hall 东侧下沉庭院

- 按建成照片补建砾石、排水带、铺面、三处植床、两株代表性针叶树和约 14.66 米木座椅，庭院内加入 14.35 米步道。材质、植栽尺寸为视觉估计，外部台阶连接和石方尖碑待现场复核。[场地复核](docs/friendly-collier-mckenzie-exterior-review-2026-11-24.md#east-sunken-garden-timber-seating-and-walk)。
- 桌面和手机冷缓存各加载 611 个室外模型，各通过 144 个庭院内步行采样和 1,500 个周边路线采样。键盘实走 10.43 米，模拟 GLB 返回 404 时保留 611 个室外模型。两次导出一致，四个原有网格缓冲区一致。已在研究工作树验证，纳入本次发布。[同视角对照](D:/github/opencampus-interior-research-20261116/exterior-l2/mckenzie-east-garden-20261201/mckenzie-garden-comparison.jpg) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/mckenzie-east-garden-20261201/garden-verification.json)。

## 2026-12-01 - 配准 EMU 圆形广场九根部落旗杆

- 按两期县航片、校方资料和地面影像配准九根旗杆。重建渐缩杆体、圆形混凝土基座、牌座、杆圈与升旗绳。7.62 米杆体高度与设施剖面为估计。旗面和单件铭牌图案仍待核对。[场地复核](docs/pilot-hardscape-l2-2026-11-26.md#many-nations-flag-project-at-the-emu-amphitheater)。
- 桌面和手机冷缓存各加载 611 个室外模型，通过九个杆顶、45 个基座碰撞探点、九个牌座探点和 2,468 个步行采样。五条双向路线与基线一致，另一条绕开基座后双向各增加 0.201 米。第一人称键盘实走在西侧基座前停下。模拟 GLB 返回 404 时恢复六条原路线，保留 611 个室外模型。两个原网格、三个相依场地重导、78 项路线覆盖、九个服务文件哈希、677 项归档、202 项单测及生产构建均通过。已在研究工作树验证，纳入本次发布。[同视角对照](D:/github/opencampus-interior-research-20261116/exterior-l2/emu-tribal-flagpoles-20261201/emu-plaza-comparison.jpg) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/emu-tribal-flagpoles-20261201/flagpole-verification.json)。

## 2026-12-01 - 细化 Duck Dunes 三片沙排球场

- 按场地平面、2026 年开幕照片和 USA Volleyball 尺寸补建 5 厘米边带、深色包边、黄色织字的开孔网面、立柱护垫及条纹天线杆。设施剖面和字样尺寸为估算。沙地标高、通行开口和碰撞边界与基线一致。[场地复核](docs/hamilton-great-lawn-duck-dunes-2026-11-26.md#court-boundary-tapes-and-net-hardware)。
- 桌面和手机冷缓存预览各加载 611 个室外模型，通过 72 个边带探点、12 个立柱与天线探点和 852 个路线采样。俯视图的 72 个边带像素探点均可辨。模拟 GLB 返回 404 时恢复原有建筑，保留两条双向入口路线，通过 248 个采样。两次导出、四个相依场地重导、78 项路线覆盖、七个服务文件哈希、677 项归档、查看器哈希、格式检查、202 项单测和生产构建均通过。已在研究工作树验证，纳入本次发布。[同视角对照](D:/github/opencampus-interior-research-20261116/exterior-l2/duck-dunes-court-fixtures-20261201/duck-dunes-net-comparison.jpg) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/duck-dunes-court-fixtures-20261201/court-verification.json)。

## 2026-12-01 - 补齐美术馆北阶低回墙与墙脚铺面

- 重建 3.809 米低弧墙、圆形矮柱、一道通缝、两道浅凹槽和矩形壁面设施的可见部分，补齐墙脚 5.381 平方米铺面。2021 年县航片及两组 2011 年地面影像支持点位与约 1.16 米外露柱高。墙体截面和设施深度为估计，南端树冠下的墙体延伸仍待核实。[场地复核](docs/gerlinger-field-green-review-2026-11-26.md#low-return-at-the-museum-north-stair)。
- 桌面和手机冷缓存预览各加载 611 个室外模型，通过 287 个铺面探点、13 个墙帽探点、一处矮柱、七处开口与设施探点及 853 个路线采样。北阶接近路线双向各缩短 1.23 米，另外两条双向路线与基线一致。模拟 GLB 返回 404 后，保留全部外部模型和可用绕行路线，1,207 个地面采样通过。两次导出、Annex 文件、77 项原路线覆盖、七个服务文件哈希、677 项归档、查看器哈希、202 项单测及生产构建均已核对。已在研究工作树验证，纳入本次 Pages 发布。[同视角对照](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-low-return-20261201/low-return-comparison.jpg) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/museum-low-return-20261201/low-return-verification.json)。

## 2026-12-01 - 细化 Moon、Baby Warnock 与 East 18th 白玫瑰

- 以协会导览、墓籍和县航片估算 Moon（F 247）与 Baby Warnock（A 490A）的根部位置。用照片中的灌木形态替换 Baby Warnock 位置已消失的旧树冠。按点云、航片和有日期的地面影像重建 East 18th 的历史白花灌木。其与 Wellborn 导览点的对应仍待核实。H 597 刊物另有记录的 Charles Lawson 保留。[场地复核](docs/pioneer-cemetery-landscape-review-2026-11-26.md#moon-baby-warnock-and-the-east-18th-white-rose)。
- 桌面和手机冷缓存预览各加载 611 个室外模型，五条双向路线共 2,912 个探点与基线一致，三株冠部分别命中 40、57、36 次。模拟墓园 GLB 返回 404 后，保留其余 610 个模型，1,310 个路线探点通过。十个已有网格和 78 项路线覆盖保留。两次一致导出、七个服务文件哈希、202 项单测、677 项归档、查看器哈希及生产构建通过。已在研究工作树验证，纳入本次 Pages 发布。[同视角对照](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-three-roses-20261201/rose-comparison.jpg) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/pioneer-three-roses-20261201/rose-verification.json)。

## 2026-12-01 - 准备发布 Hayward Field 3 和 University Hall 西侧步道

- 发布 Hayward Field 3 北侧七级台阶、20.299 米曲坡道、护栏和种植岛。复原 University Hall 西侧及 McKenzie 前庭共 1,112.680 平方米铺装、19 株花旗松和四块纪年刻字。台阶高差、材质和种植细节为估计。Hayward 练习场之间的另一处台阶、1906 年刻字和步道西端历史台阶待现场确认。[景观台账](docs/landscape-l2-inventory.md)。
- 在发布工作树重新导出两处模型，核对树木位置，并将 University Hall 步道接入已发布的 Dads’ Gates 和 Hello Walk。重导 110 个环境分块目录，其中三个分块更新，保留原有 26 项路线覆盖。格式、205 项单测、生产构建、661 项归档哈希、查看器哈希及场景扩展、活动和地表审计通过。推送 main 后由 [GitHub Pages](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml) 部署。
- GitHub Pages 已部署 `951a75d`。桌面 Chrome 和手机模拟视口冷加载均匹配全部 611 个外部模型，完成 110 个环境分块与 158 项细化任务，外部模型无降级。核对 145 个线上文件哈希。两个视口各通过两处新景观的三条双向路线共 1,604 个采样点，以及 35 个踏面探点、六处栏杆碰撞、19 株花旗松和四块刻字的检查。[部署记录](https://github.com/williamQ96/open-campus-uo/actions/runs/46608249378) · [验证记录](D:/github/opencampus-interior-research-20261116/exterior-l2/landscape-two-pages-20261201/viewer-pages-951a75d-receipt.json)。

## 2026-11-30 - 发布四处校园 L2 景观细化

- 细化 Pioneer Cemetery 的 Carter 和 A. J. Niles 遗产玫瑰、Hayward 练习场间的挡球网与场灯，以及 Old Campus Quad 的 Condon Oak 和 1897 届纪念牌。补建 Glenn Starlin 庭院的步道、种植床、木门廊、Tomanowos 展示、冰川漂砾、硅化木和解说牌。模型参考航片及地面照片，部分位置及尺寸为估计。[景观台账](docs/landscape-l2-inventory.md)。
- 四个场地包均在发布工作树重导一致。保留原有 25 个路线覆盖范围，新增庭院覆盖。用新场地哈希重导环境目录，110 个环境分块网格与上一版逐字节一致。格式、205 项单测、生产构建、查看器哈希和 659 项归档检查通过。推送 main 后由 [GitHub Pages](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml) 部署。
- GitHub Pages 已部署 `94b19a6`。桌面与手机视口冷加载均匹配 611 个室外模型、110 个环境分块、157 项细化任务及 141 个线上文件哈希。两个视口各通过四处景观的五条双向路线共 2,130 个步行探点，以及墓园西入口的 1,310 个探点。[部署记录](https://github.com/williamQ96/open-campus-uo/actions/runs/46600813480) · [桌面验证](D:/github/opencampus-interior-research-20261116/exterior-l2/landscape-four-pages-20261130/viewer-pages-94b19a6-desktop-receipt.json) · [手机验证](D:/github/opencampus-interior-research-20261116/exterior-l2/landscape-four-pages-20261130/viewer-pages-94b19a6-phone-receipt.json)。

## 2026-11-29 - 准备发布 Pioneer Cemetery 西侧步行入口

- 补建 Lot 20 至 Dorris Avenue 的 34.041 米步道，包括 87.341 平方米沥青面、24.260 平方米碎石面及 14 条步行边。树冠下的弯道、宽度及面层分界采用估算。研究预览实测两端入口之间为 33.53 米，模拟 GLB 缺失时恢复原绕行。[场地复核](docs/pioneer-cemetery-landscape-review-2026-11-26.md#lot-20-and-the-west-pedestrian-entry)。
- 在发布工作树重建场地文件并逐字节核对。更新环境分块台账以纳入该场地，110 个分块 GLB 逐字节一致，原有 24 条路径覆盖记录一致。格式、205 项单元测试、生产构建、657 项归档和查看器哈希通过。此版本由 main 的 [GitHub Pages 工作流](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)发布。
- GitHub Pages 已部署 `af24179`。线上桌面 Chrome 和手机模拟均在冷缓存下核对 135 个文件，加载 611 个室外模型、110 个环境分块及全部 156 项精细任务。两种视口各通过 1,310 个西口路线探点，两组双向路线分别为 33.53 米和 95.30 米。[部署记录](https://github.com/williamQ96/open-campus-uo/actions/runs/46326546926)。

## 2026-11-29 - 按空间网格加载环境模型

- 将主树木层、灌木、蕨类、植床、长椅和场地设施拆成 70 个 120 米网格内的 110 个 GLB。密集网格进一步分包。一次下载和解析一个文件，最多缓存三个待显示分块，每帧上传预算 265 kB。按当前镜头的占屏面积重排等待项，已开始的请求继续完成。分块约 260 毫秒淡入，镜头外的分块也分批上传一次。单块失败重试一次，其余队列继续。
- 台账校验来源和每个分块的哈希，应用场地复核的树木清除及 Bailey 橡树替换。完整场景接入时步行数据和设施碰撞已就绪。台账不可用或场地依赖变化时沿用原环境层。来源变更后，可启动 Vite 开发服务并执行 `node scripts/export-scenery-blocks.mjs <新目录>` 重建分块。此版本由 main 的 Pages 工作流发布。
- 桌面 Chrome 冷缓存软件渲染实测加载全部 110 个分块，请求并发为一。四个旧环境 GLB 共 5.68 MB，新分块共 4.47 MB，最大单块 152.5 kB。完整场景接入从 14.19 秒降至 12.20 秒，最后一个环境分块在 67.52 秒接入。软件渲染下，完整场景切换仍可见约 1.8 秒的最长帧间隔。三项浏览器回归通过，覆盖挂起首块、转动镜头、单块 404 重试及队列结束。格式、205 项单元测试、生产构建、655 项归档和查看器校验通过。

- GitHub Pages 已部署 `e6f00be`。线上桌面 Chrome 和 Chrome 手机模拟均在冷缓存下核对 133 个文件，并加载完 110 个环境分块、611 个室外模型和 155 项精细任务。两种视口都核对了环境三角形计数、八株 Bailey 橡树，各通过 1,265 个路线探点。[部署记录](https://github.com/williamQ96/open-campus-uo/actions/runs/46268425767)。

## 2026-11-29 - 发布美术馆花园西缘与先锋公墓内部细化

- 补建美术馆花园西侧两段挡土墙、石压顶和北端墙柱，配准五株已登记的葡萄牙月桂。保留 Gerlinger Annex 步道并发布复核后的前置资源引用。[美术馆花园复核](docs/knight-north-plaza-review-2026-11-27.md#south-continuation-of-the-museum-retaining-wall)。
- 更新 Pioneer Cemetery 的 Covell 雕塑、Garrett 墓区、园内有资料可核对的墓碑和边石，以及东北片区地被。Walton Avenue 东段补建 399.59 平方米草地和 94.24 米步行连线，西段配准三处合计 203.85 平方米可见草地。西段步行沿用现有绕行路线。[墓园景观复核](docs/pioneer-cemetery-landscape-review-2026-11-26.md) · [内部墓区复核](docs/pioneer-cemetery-inner-grid-2026-11-27.md)。
- 重新生成五套场地包，含 Rankin 临街段的依赖更新，模型和描述文件哈希一致。路线覆盖也按原哈希重建。本地生产版本在浏览器中核对 611 个室外模型，155 项精细任务全部结束，无回退。合并后的发布候选通过生产构建、格式检查、205 项单元测试和 544 个归档文件校验。由 main 的 [GitHub Pages 工作流](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)发布。

- GitHub Pages 已部署 `f6ef109`。Chrome 冷缓存桌面和手机模拟均核对全部 611 个模型 ID，含 520 栋背景建筑，无模型回退。两端均完成 155 项精细任务，并显示全部 100 个地面块和 34 组植被。首栋精模分别在 1.01 秒和 1.26 秒可见。两端各通过 1,265 个路线采样点，并核对美术馆挡土墙、五株月桂、Walton 草地及 Rankin 临街段几何。[Pages 部署](https://github.com/williamQ96/open-campus-uo/actions/runs/46265703600)。

## 2026-11-29 - 应用九张建筑截图并分块显示地面与景观

- 将截图中确认的 49 个 ID 改为背景。目录剩余 91 栋追踪建筑，背景建筑共 520 栋，场景保留全部 611 个室外模型及碰撞。新增背景建筑关闭标签、卡片、搜索和室内入口，后续建筑细化跳过这些 ID。[截图与建筑 ID 对照](docs/building-scope-screenshots-2026-11-29.md)。
- 建筑队列运行时提前读取校验过的 L2 地面，按镜头优先级在总览中淡入 200 米地面块。切换时保留临时地面，直到对应的正式地块显示。地面、树木、林下植物和种植区按帧耗时每批显示两个至八个空间块，移开镜头后队列仍会继续。每个源网格的区块出齐后恢复原合批绘制。地面仍下载一个经校验的 GLB，标高、场地挖补和导航继续使用同一份正式数据。
- 本地桌面 Chrome 冷缓存软件渲染测得首块精细地面在 2.09 秒出现，旧版在 15.32 秒首次显示精细地面。新版在 15.01 秒切换到完整场景，100 个地块和 34 组植被在 30.83 秒显示完毕。切换附近最长主线程任务从 2.44 秒缩短至 2.00 秒，采样到的最长帧间隔仍约 1.8 秒。155 个精细任务全部结束，无建筑回退。已纳入本次 Pages 发布候选。
- 生产构建在浏览器中匹配了全部 611 个室外 ID 的几何。Alderwood Manor 保留碰撞，点击屋顶无卡片。三条双向路线通过 1,265 个地面支撑与碰撞采样点。五项生产构建浏览器回归通过，覆盖主动挂起资源、镜头操作和停追踪建筑的室内入口。生产构建、205 项单元测试、格式、查看器哈希和 544 个归档资源校验通过。

## 2026-11-29 - 应用编辑后的建筑名单并逐栋升级精模

- 按稳定 ID 应用 CSV 全部 468 条决定。328 栋新增停追踪，背景建筑共 471 栋，目录保留 140 栋，场景仍有 611 个外部模型。背景建筑保留现有外观和碰撞，标签、搜索、选择和入口以追踪名单为准。直接打开已排除建筑的室内链接会返回校园，后续建筑和室内细化也以同一名单为准。[建筑范围](docs/building-scope-2026-11-28.md#november-29-csv-decisions)。
- 地面和道路先显示，批量白模在 200 毫秒内淡入。队列按各资源包中当前占屏面积最大的建筑排序，移动镜头只重排等待中的任务。通过校验的几何与顶点色材质就绪后，逐栋以互补的屏幕抖动遮罩过渡 300 毫秒。现有建筑包和基础建筑模型均无图像纹理。切换过程中保留镜头，个别资源失败时沿用较早的模型或白模。
- 本地 Chrome 软件渲染冷缓存测试中，旧版桌面和手机的首个精细画面分别出现在 6.91 秒和 6.69 秒。候选版本两端第一栋精模都约在 0.70 秒可见，并处理完 155 个队列任务，场景共有 611 个外部模型。线上结果在部署后记录。

- GitHub Pages 已部署 `5fd6076`。以冷缓存桌面和手机模拟配置实测，从打开页面到首栋精模可见分别由旧版的 19.30/19.19 秒降至 2.14/2.12 秒。总览首帧此次为 1.34/1.33 秒，旧版为 1.00/1.01 秒。完整步行和导航就绪此次为 23.99/22.49 秒，旧版为 19.30/19.19 秒。两端核对全部 611 个模型及对应几何，无回退模型，155 个队列任务全部完成。线上目录精确匹配 140 个追踪 ID。直接访问已排除 ID 的室内地址返回总览，未加载室内模块。生产构建、205 项单元测试、重点浏览器用例和资源校验通过。[Pages 部署](https://github.com/williamQ96/open-campus-uo/actions/runs/46257747791)。

## 2026-11-29 - 整理 Knight 露台、两段弧梯和 Gerlinger 南侧步道发布

- 登记北露台楼梯、入口、青铜构件、喷泉细部和东花园铺装及家具。东花园经两段弧梯接到 Gerlinger Annex 西侧步道。26 号停车场车道接入既有球场南侧步道和 University Street 西侧人行道。Annex 西侧与停车场车道在围栏附近继续分开。[Knight 复核](docs/knight-north-plaza-review-2026-11-27.md) · [Gerlinger 复核](docs/gerlinger-field-green-review-2026-11-26.md#west-annex-walk-and-lot-26-lane)。
- 本地生产候选匹配全部 611 个建筑外部模型和 155 个精细加载任务。Chrome 核对三条双向路线，长度分别为 70.496 米、25.410 米和 209.516 米。四个场地导出、24 条覆盖记录、544 个归档文件、查看器哈希、格式检查、204 项单元测试和生产构建均通过。GitHub Pages 结果待发布工作流验证。

- GitHub Pages 已部署 `27ea199`。桌面和手机 Chrome 冷缓存均核对全部 611 个外部模型 ID 及对应几何（含 143 个背景模型），155 个精细加载任务全部结束，430 个资源加载成功，无模型回退。两端分别检查三条新路线的双向通行，1,265 个采样点有支撑且无碰撞，一个既有边界锚点单列。26 号停车场围栏处仍保留路线断点。[Pages 部署](https://github.com/williamQ96/open-campus-uo/actions/runs/46254761995)。

## 2026-11-29 - 让 Overview 沿水平面平移

- 连续沿屏幕纵向拖动可使旋转中心从 5.0 米降至 −184.5 米，再放大时摄像机降至地面下方的 −7.3 米。右键平移改为沿水平面移动，保持旋转中心高度。Chrome 重走同一套操作，旋转中心保持在 5.0 米，缩放距离减至 269.5 米时，摄像机高度为 183.7 米。左下角持续显示摄像机坐标、朝向和俯仰角，以及总览的旋转中心和距离。
- 生产构建、格式、查看器哈希和 204 项单元测试通过。五项 Chrome 浏览器用例通过，其中标签上滚轮缩放用例将固定延时改为检查镜头稳定后重跑通过。用例覆盖连续纵向拖动、建筑标签上的滚轮和右键操作、左键旋转、触屏平移和捏合，以及切换完整场景。
- GitHub Pages 已部署 `8c000a0`。桌面和手机冷缓存均核对到 611 个室外模型 ID 及其几何，分别完成 152 个精细任务，加载 424 个资源，无回退模型。[Pages 部署](https://github.com/williamQ96/open-campus-uo/actions/runs/46246063739)。

## 2026-11-28 - 显示镜头读数并应用三张补充圈选图

- 左下角增加小字，显示镜头的本地东、北、高度坐标、朝向和俯仰角。Overview 同时显示旋转中心和距离。轻量首帧即显示读数，切换至精细场景或步行视角后持续跟随镜头。
- 将 105 个稳定 ID 加入可逆的背景名单。143 个背景模型及碰撞保留，停用它们的标签、卡片、建筑目录和入口交互，并停止后续建筑细化。1864 Moss Street 的屋顶在东侧圈选线外，列为待确认。[建筑 ID 和镜头读数](docs/building-scope-2026-11-28.md)。
- 生产构建、格式检查、204 项单元测试及 513 项查看器哈希校验通过。三项总览浏览器用例通过，其中摄像机输入用例曾超时，单独重跑后通过。生产版完成六轮摄像机手势测试。用户报告的接近卡住状态仍待复现。
- GitHub Pages 已部署 `590c118`。桌面和手机以冷缓存核对了全部 611 个室外模型 ID 及对应几何，152 个精细任务全部完成，无建筑回退。点击保留碰撞的 Fire Station 13 屋顶没有弹出建筑卡片。[Pages 部署](https://github.com/williamQ96/open-campus-uo/actions/runs/46137268094)。

## 2026-11-28 - 补齐截图标出的三处校园草地边缘

- 根据 Lane County 的 2023 和 2025 年航片，在 Collier House、Old Campus Quad 和 Memorial Quad 增补五个确认有植被的区域，覆盖 Fenton Hall 旁草地、Friendly Hall 步道分叉北面的植被带和美术馆前草地等。生产版 Chrome 在同一视角有 3,955 个像素变化。八处铺装、道路、停车场和植被带样本逐像素一致，54,084 像素的实时阴影掩膜也一致。生产构建、204 项单元测试和查看器哈希校验通过。推送到 main 后由工作流部署 GitHub Pages。[对照和来源](docs/overview-release-2026-11-27.md#additional-verified-lawn-edges)。

## 2026-11-27 - 修正三处校园草地余留的灰斑

- 依据两期 Lane County 航片，在 Collier House、Old Campus Quad 和 Memorial Quad 周边补齐 L2 基础地面的颜色修正。新增十个边界，覆盖步道和路缘旁已确认的植被地面。最右侧箭头指向现有的 University District 铺装停车场。Chrome 同视角有 8,950 个像素发生变化。道路、步道、停车场及植被带的八处样本逐像素一致，高于九级色差阈值的 52,793 个实时阴影像素也一致。生产构建、204 项单元测试、格式检查和查看器哈希校验通过。推送到 main 后由工作流部署 GitHub Pages。[地面对照和来源](docs/overview-release-2026-11-27.md#remaining-ground-color-patches-from-the-annotated-screenshot)。

## 2026-11-27 - 恢复 University District 停车场的铺装

- Lane County 2023 和 2025 年航片都显示，总览截图标出的校园西侧停车场内部为连续铺装。移除推测草坪覆盖层的 181 个三角面，露出既有 L2 沥青。浏览器同视角对照中，7,533 个变化像素集中在场内。既有沥青、植被带、道路及铺装的五处对照区域逐像素一致，两版的 54,083 像素实时阴影掩膜也一致。204 项单元测试、格式检查、生产构建和查看器哈希检查均通过。推送到 main 后由工作流部署 GitHub Pages。[地面对照和来源](docs/overview-release-2026-11-27.md#university-district-parking-follow-up)。

## 2026-11-27 - 保留重试按钮和总览操作

- 精细场景清单加载失败时继续提供重试。总览已绘制时，把重试面板移出主要交互区域。浏览器分别报告精细建筑数量和可碰撞的回退轮廓，回退轮廓不生成推测入口。生产版浏览器覆盖清单返回 503 和 Education Annex 回退。本次补丁随 main 分支的 Pages 工作流发布。[验证记录](docs/overview-release-2026-11-27.md)。

## 2026-11-27 - 仅在精细包里新增的建筑也能保留回退轮廓

- 191 KB 的轻量总览记录稳定建筑 ID。精细包失败且底层场景无对应模型时，保留可碰撞的低模轮廓。若原有建筑已覆盖同一轮廓，由原有模型承担回退。生产版浏览器对 Education Annex 和 Old Campus Quad 注入 404 后保留全部 611 个 ID，并跑完 152 个精细任务。首帧和首次平移响应中位数为 0.50 秒和 0.58 秒。204 项单元测试、生产构建、538 项归档资产检查及查看器哈希校验通过。本次补丁随 main 分支的 Pages 工作流发布。[验证记录](docs/overview-release-2026-11-27.md)。

## 2026-11-27 - 先显示可操作的校园总览，再加载精细场景

- 先绘制 180 KB 的地形、道路和建筑轮廓，按镜头优先级继续加载精细场景，切换时沿用当前镜头。38 个已核对的周边建筑 ID 隐藏目录交互，保留外观和碰撞。纠正 Collier House、Old Campus Quad 和 Memorial Quad 已核实草地的底图颜色。视口统一接收右键平移与滚轮事件，覆盖标签区域。[发布记录与浏览器验证](docs/overview-release-2026-11-27.md)。
- 本地生产版冷缓存首帧和首次平移响应中位数由 130.50 秒和 133.96 秒降至 0.49 秒和 0.59 秒。移开镜头并注入一个网格加载失败后，152 个精细任务全部结束。浏览器从几何中核对了全部 611 个 ID。三个缩放级别的操作回归、五项建筑卡片用例、两项搜索用例、格式检查、203 项单元测试、生产构建、538 项归档资产检查和查看器哈希校验均通过。本次改动由 main 分支的 GitHub Pages 工作流发布。

## 2026-11-27 - 发布 Onyx Bridge 桥下步道、Science Green 西侧与 Old Campus Quad

- 本次纳入下列三个已复核的室外景观 L2 包。三个场地共新增 94 条步行导航边，室外模型台账保留全部 611 个 ID。发布工作树已通过格式检查、201 项单元测试、生产构建、537 项归档资产检查和查看器哈希校验。推送 main 会触发 GitHub Pages 部署。

## 2026-11-27 - 配准 Old Campus Quad 步道与 1893 届纪念石

- 按 2022 年 Villard 近照建模纪念石和铭文。参考 2007 年校方图配准位置，平面误差估计约两米。补建 441.27 平方米步道、北草坪及东侧共六株登记树。五段步道新增 37 条导航边，Hello Walk 接面纳入铺装约束后消除西北接点穿过草坪的捷径。[场地复核](docs/old-campus-quad-landscape-2026-11-27.md)。
- 本地桌面和手机预览各加载 611 个室外模型 ID，414 个资源响应成功，抽检 93 个文件哈希一致。四条路线每端各通过 1,670 个站立高度和碰撞采样。5 项专项浏览器检查、201 项单元测试、537 项归档检查、查看器校验、生产构建和重复导出均通过。

## 2026-11-27 - 接通 Science Green 椭圆步道并建模玻璃楼梯亭

- 配准环道西弧、北弧、三处植床、11 株登记树及地面玻璃楼梯亭。修复旧铺面侵入草坪的问题，恢复围合 968.74 平方米的椭圆草坪边界。新增 214.22 平方米铺面和 30 条步行导航边，接通 East 13th、Huestis 侧短支路和日晷。亭体高度、种植和草坪中央构件面层为估算。[场地复核](docs/science-green-west-2026-11-27.md)。
- 桌面及手机生产预览各匹配 611 个室外模型 ID、412 个成功响应及 91 个文件哈希。四条路线每端各 1,839 个路面和碰撞采样通过。East 13th 至北侧前场的路线长 72.898 米，全程沿配准铺面。5 项专项浏览器检查、201 项单元测试、生产构建、535 项归档资产、查看器校验及重复导出通过。

## 2026-11-27 - 接通 Onyx Bridge 桥下步道与北侧导览站

- 用四期县航片、校方通行图和 2023 年地形拟合 203.28 平方米铺面及北花园环线，新增 27 条步行导航边、三处种植床和两株登记树。桥下标高、路缘及种植细部采用估算。[场地复核](docs/onyx-bridge-underpass-2026-11-27.md)。
- 本地桌面及手机各匹配 611 个室外模型 ID、410 个成功响应和 89 个文件哈希。三条路线每端各 1,133 个站立高度与碰撞采样全部通过。桥下通行路线长 54.025 米，三条路线到建模障碍的最小间距为 0.857 米，五处桥下采样的最低模型净高为 3.804 米。三项浏览器检查、201 项单元测试、生产构建、533 项归档资产检查、查看器校验和重复导出均通过。

## 2026-11-27 - 发布 Cascade、Science Walk、Onyx Green 与 Price 庭院室外 L2

- 发布 Volcanology、Pacific Hall 与 Cascade 庭院连通步道及台阶、Cascade Charley 干池、Science Walk 下层步道及登记水杉、Onyx Green 两处种植岛、Price Science Commons 下沉花园和公共观景露台。四个固定版本的场景包增加 130 条步行导航边。砖拱下方步道标高、庭院小品及植被包含估算。[Cascade 入口](docs/cascade-courtyard-access-2026-11-27.md) · [Science Walk 东段](docs/science-walk-east-2026-11-27.md) · [Onyx Green](docs/onyx-green-walks-2026-11-27.md) · [Price 庭院](docs/price-courtyard-2026-11-27.md)。
- 候选版本的桌面及手机预览均逐一匹配 611 个室外模型 ID，包含此前 610 个。两端各验证 609 个独立模型、共享几何中的两个 ID、458 个入口及 408 个成功的资源响应。抽检的 87 个文件与本地构建一致。201 项单元测试、格式检查、生产构建、531 个归档资产检查及查看器校验均通过。本提交用于触发 GitHub Pages 部署。

## 2026-11-27 - 建模 Price Science Commons 西侧下沉庭院与观景露台

- 用 DOGAMI 2023 年 7 月地形和竣工资料定位 144.09 平方米下沉庭院、72.64 平方米露台、63.45 平方米种植床和 37.61 米玻璃栏杆。从 Onyx Green 新增四条观景连边。座椅、植物及庭院侧玻璃立面为代表性建模。早期 Cascade 与 Onyx 条目的 NOAA 来源年份订正为 2013–2015 年采集，2017 年为文件生成日期。[场地复核](docs/price-courtyard-2026-11-27.md) · [早期 NOAA 采集记录](https://www.fisheries.noaa.gov/inport/item/57407)。
- 桌面和手机生产预览各匹配 611 个外部模型 ID、408 项成功资源响应与 87 个文件哈希。六条抽检路线均在铺面容差内，1,432 个密集探测点通过。观景路由为 15.531 米，终点与庭院中央抽检高差 4.072 米。5 项浏览器检查、201 项单元测试、生产构建、531 项归档校验和重复导出通过。改动保存在研究工作树。

## 2026-11-27 - 接通 Onyx Green 步行环线并建模两处种植岛

- 从 Cascade 接面接通 East 13th 人行道、西侧广场轴线、图书馆南侧和 Willamette 北侧通道。新增 706.18 平方米铺面、309.90 平方米地面过渡、41 条导航边和 121.14 平方米种植岛，含 75 组代表性植被。遮挡边缘标高与植物品种采用估算。[场地复核](docs/onyx-green-walks-2026-11-27.md)。
- 桌面及手机生产预览各匹配 611 个外部模型 ID、406 项成功资源响应及 85 个服务文件哈希。五条抽检路线均在 0.13 米铺面容差内，1,346 个密集探测点全部通过。接 East 13th 的路由为 73.413 米，广场西侧轴线路由为 42.442 米。7 项浏览器检查、201 项单元测试、生产构建、529 项归档校验、查看器哈希及重复导出通过。Onyx Green 改动保存在研究工作树。

## 2026-11-27 - 将 Science Walk 下层接至 Onyx Green 西侧

- 根据校方博物馆指南配准下层向东步道，并用点云区分桥面与地面。沿 31.77 米线形补齐 100.12 平方米铺面、205.22 平方米地面过渡、13 条导航边和树木台账中的水杉 2448。桥下标高及树冠形态采用估算。[场地复核](docs/science-walk-east-2026-11-27.md)。
- 桌面及手机生产预览各匹配 611 个外部模型 ID、404 项成功资源响应和 83 个文件哈希。庭院至东端接面实测路由 43.777 米，桥底抽检最小净高 3.897 米，1,977 个密集探测点通过。8 项浏览器检查、200 项单元测试、生产构建、527 项归档校验、查看器哈希及重复导出通过。改动保存在研究工作树。

## 2026-11-27 - 建模 Cascade Charley 干池

- 结合四期县航片和 2017 年点云定位 18.47 平方米下池。池底到池沿高差为 0.239 米，参考 2026 年干池照片补建阶梯混凝土、凹槽出水口、蓝砖和八块代表性岩石。上部水路、精细镶嵌铺面和聆听标记继续核对。[干池复核](docs/cascade-charley-fountain-2026-11-27.md)。
- 桌面及手机生产预览均匹配同一组 611 个外部模型 ID、404 项成功资源响应和 83 个文件哈希。七条抽检路线保持原线形，均在注册铺面容差内，离庭院碰撞范围至少 0.680 米。1,467 个密集抽样点均通过。8 项浏览器检查、200 项单元测试、构建、527 项归档校验、查看器哈希及重复导出通过。喷泉和庭院改动保存在研究工作树。

## 2026-11-27 - 配准 Pacific Hall 东侧步道和 Cascade 庭院北侧入口

- 用十个建筑转角配准 2026 年校方通行图，均方根残差 0.151 米。接通 Columbia Hall 背面、Pacific Hall 东侧与 Cascade 庭院，补建通往砖拱的三级踏步与照片中可见一侧的扶手。北侧场景覆盖 322.12 平方米铺面、101.80 平方米植被衔接坡面和 44 条导航边。桥下遮挡处标高和扶手尺寸采用估算。[场地复核](docs/cascade-courtyard-north-2026-11-27.md)。
- 桌面及手机生产预览各匹配 611 个外部模型 ID、404 项成功资源响应及 83 个文件哈希。七条南北抽检路线均在 0.13 米铺面容差内，距碰撞设施至少 0.680 米。1,467 个密集探测点通过，砖拱下三处抽检最小模型净高为 2.932 米。8 项浏览器检查、200 项单元测试、构建、527 项归档资产、查看器哈希及重复导出通过。改动保存在研究工作树。

## 2026-11-27 - 配准 Volcanology 西侧步道和 Cascade 庭院西南台阶

- 用校方博物馆步行指南、四期航片及 2017 年点云中的 51,123 个点校准 229.70 平方米步道与庭院铺面。补建七级踏步、两侧扶手、44.66 平方米植带及七组代表性灌木。28 条导航边接入 East 13th，并为已定位的喷泉水池预留碰撞范围。踏步高差、扶手剖面与遮挡边线采用估算。[场地复核](docs/cascade-courtyard-access-2026-11-27.md)。
- 桌面及手机生产预览均匹配 611 个外部模型 ID、402 项成功资源响应与 81 个服务文件哈希。三条路线均在 0.13 米铺面容差内，距水池预留范围或扶手至少 0.595 米。920 个抽样点均与新铺面站立高度一致，路线畅通。6 项浏览器检查、200 项单元测试、生产构建、525 项归档资产、查看器哈希及重复导出通过。改动保存在研究工作树。Pages 继续提供 `feb3fdf` 的 Oregon Hall 与 Science Green。

## 2026-11-27 - 线上复核 Oregon Hall 与 Science Green 并配准 Cascade Charley 证据

- GitHub Pages 已发布 `feb3fdf`。全新桌面和手机会话各匹配同一组 611 个外部模型 ID，覆盖原有 610 个。两端均核对了 609 个独立模型、两项使用共享几何的模型 ID、458 处入口和 400 项成功资源响应。79 个线上文件哈希均与构建一致。Science Green 两条路线与 Oregon Hall 三条路线均在 0.13 米铺面容差内。8 项发布浏览器测试、200 项单元测试、查看器哈希与 523 项归档资产核对通过。[发布提交](https://github.com/williamQ96/open-campus-uo/commit/feb3fdf90a53092c6e875dd8831f87a4742d8ce3) · [Pages 工作流](https://github.com/williamQ96/open-campus-uo/actions/runs/46074118812)。
- 后续本地工作使用 Volcanology 场地图、四期县航片和 2026 年地面照片，配准 Cascade Charley 水池及台阶候选。四期影像估计的水池中心位于场景东向 −245.93 米、北向 62.97 米，现有导航图在庭院核查范围内缺少节点。台阶、铺面和艺术品几何待处理。[Cascade Charley 证据](docs/cascade-charley-science-walk-screen-2026-11-27.md)。

## 2026-11-27 - 发布 Oregon Hall 东南景观与 Science Green 东侧步道

- 配准 Oregon Hall 校园图站、两盏行人路灯、停车让行标志、三张长椅、一个垃圾桶及十三组灌木。新增 105.96 平方米墙脚植床、26.56 平方米图站铺面及 35.61 平方米座椅铺面，通过九条导航边接驳。图站采用项目自绘示意图，设施尺寸与部分遮挡的植床边缘使用估算。[Oregon Hall 复核](docs/oregon-hall-southeast-landscape-2026-11-27.md)。
- 配准 1912 年 Mays 纪念日晷、409.89 平方米 Science Green 铺面、33.55 平方米北侧植床、七组灌木和三株校方登记树，替换落在东侧步道上的推断树。25 条导航边接入 East 13th 北侧人行道。晷面准确文字和现存铭牌状况待核对。[Science Green 复核](docs/science-green-sundial-2026-11-27.md)。
- 研究工作树的桌面与手机生产预览匹配全部 611 个外部模型 ID。Oregon Hall 两条座椅路线分别长 7.738 米和 8.660 米，Science Green 两条路线分别长 98.905 米和 89.204 米，均落在配准铺面内。独立 Pages 工作树的构建、格式检查、200 项单元测试、523 项归档资产、查看器哈希和重复导出通过。本次改动使用 main 分支现有的 GitHub Pages 工作流。

## 2026-11-27 - 发布 Education Annex 与西侧入口景观 L2

- 将校方 B0048 登记为可选的 L2 外部模型，保留原有 610 个外部模型 ID。补建西门廊、7.39 米坡道、四级外梯、楼名牌与植床。8 条导航边将入口接入 Kendall Plaza 绕行步道。坡道高差和门槛标高采用影像估算。[Annex 复核](docs/education-annex-landscape-review-2026-11-27.md)。
- Annex 包或其接驳场地加载失败时，仍可使用原有 610 模型场景。生产构建、格式检查、200 项单元测试、519 项资产归档核对、查看器哈希以及模型与步行覆盖的重复导出均通过。桌面与手机生产预览均匹配全部 611 个外部模型 ID，加载 458 个出入口和 396 项受检资源。抽检的 75 个文件与构建文件哈希一致。本次从 `main` 部署到 GitHub Pages。[Pages 工作流](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-27 - 发布 Frohnmayer 东侧车道、Pioneer Cemetery 西缘植被与 HEDCO 庭院 L2

- 配准 Frohnmayer 东侧车道、两条步道及 Lot 20 至 East 18th 的连接。新增 46 条导航边，新铺面成功加载时替换 30 条推断旧边。抽检的端到端路线长 218.729 米。[车道复核](docs/frohnmayer-east-drive-2026-11-27.md)。
- 在 Pioneer Cemetery 西缘配准 18 株成年乔木、4 株藤槭和 6 组低植。16 处树干加入碰撞，草地补覆 181.98 平方米旧路肩。Conger Lane 旁 4444 和 4446 号树的树干点位仍待实地确认。[西缘植被复核](docs/pioneer-west-tree-belt-2026-11-27.md)。
- 补建 HEDCO 露天庭院草坪、铺面、两座抬高花池、南侧植床和西缘矮墙。加入三张长椅、三盏灯、一株登记海棠和九处设施碰撞。新增地表沿用现有场景高程，西侧门槛与庭院精确高程仍待测量。[庭院复核](docs/hedco-courtyard-landscape-2026-11-27.md)。
- 部署前，桌面与手机生产预览均匹配 610 个外部模型 ID，其中 608 个有独立几何，2 个由共享几何支持。两端均加载 457 个出入口和 394 项受检资源。构建、格式、200 项单元测试、9 项浏览器测试、517 项资产归档核对、查看器哈希、73 个服务文件比对及重复导出均通过。本次从 `main` 部署到 GitHub Pages。Education Annex 保留在研究工作树。[Pages 工作流](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-27 - 发布 Pioneer Cemetery 南部墓区、PLC 东庭院与东北校园导览 L2

- 在 Cherry Avenue 和 Rankin Lane 之间加入 12 组共 103.09 米外露边石和 36 处无名碑形。七处较高碑形加入碰撞。增加 11 条导航边，将 Cherry Avenue 东段及 Risdon Lane 南段接入既有砂石路网。[墓区复核](docs/pioneer-cemetery-inner-grid-2026-11-27.md#cherry-avenue-to-rankin-lane)。
- 更新 PLC 东庭院《Vigil》收分底座、两侧楼梯扶手、5.72 米护栏和七组代表性冬季玫瑰。补建 Agate–Franklin 校门牌、步道和过街线，以及 Onyx Bridge 北侧导览图站、入口铺面、植箱和五株登记树。导览场地增加 17 条导航边。部分小型设施和植物尺寸采用估算。[PLC 场地复核](docs/plc-east-court-review-2026-11-27.md#plinth-railing-and-rose-bed-refit) · [导览场地复核](docs/northeast-campus-wayfinding-2026-11-27.md)。
- 部署前，桌面和手机生产预览各匹配全部 610 个外部模型 ID，其中 608 个有独立几何，2 个由共享几何支持。两端均加载 457 个出入口和 388 项受检资源，无页面错误或场景回退。抽检的 65 个文件通过 SHA-256 比对。三个场地导出均逐字节复现，重新生成的步行覆盖与研究工作树中此次发布的场地一致。构建、格式、199 项单元测试、5 项浏览器测试、511 项资产归档核对和查看器哈希检查均通过。本次从 `main` 部署到 GitHub Pages。Education Annex 保留在研究工作树。[Pages 工作流](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-27 - 发布 East 18th Avenue、Rankin 沿线与 Southgate 室外 L2

- 重建 East 18th Avenue 西段 203.5 米道路及两侧人行道，补建 Kincaid 两处过街线、Clinical Services 南侧停车区、两处植床和 62 条步行导航边。Rankin 沿线接入 University Street，步行高度与可见铺面贴合。[西段复核](docs/east-18th-west-approach-2026-11-27.md) · [Rankin 沿线复核](docs/rankin-frontage-2026-11-27.md)。
- 配准 Southgate 两处过街、四处路缘坡道、两处南侧人行道接合、自行车导引线及停止线，补建西北角信号杆和 University Street 街名牌。Rankin 最终有 65 条导航边。坡度和部分杆件尺寸采用估算。[Southgate 路口复核](docs/southgate-junction-2026-11-27.md)。
- 部署前，桌面和手机生产预览各匹配全部 610 个外部模型 ID，加载 457 个出入口和 386 项受检资源，并核对西段六条、沿线及路口七条路线。抽检的 63 个文件通过 SHA-256 比对。三个景观包和路线覆盖文件均可逐字节复现。构建、格式、199 项单元测试、509 项资产归档核对和查看器哈希检查均通过。发布从 `main` 部署到 GitHub Pages。[Pages 工作流](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-27 - Pioneer Cemetery 墓区、HEDCO 落客区和 Memorial Quad 路灯

- 补建 Pioneer Cemetery 的 15 组外露边石、40 处无名碑形、三段草径和两处低植，九处较高碑形加入碰撞。[墓区复核](docs/pioneer-cemetery-inner-grid-2026-11-27.md)。
- 补建 HEDCO 南落客区、Lot 19、四处路缘种植岛和两处条纹过街，新增 26 条步行导航边，连通 Kendall Plaza、过街设施及 Clinical Services 北侧步道。[落客区复核](docs/clinical-dropoff-landscape-2026-11-27.md)。
- 配准 Memorial Quad 至 Knight Library 前广场的六盏行人灯，替换四个推估灯位。灯具尺寸、局部坡度和植物种类采用估算。[灯位复核](docs/memorial-quad-lamps-2026-11-27.md)。
- 本次 GitHub Pages 发布沿用 610 个有效外观 ID。部署前的桌面和手机生产预览均逐一匹配 610 个 ID 与加载的几何，分别记录 382 项成功响应。抽检的 59 份资源与构建文件的 SHA-256 一致。两组新增场地、墓园基础模型、室外家具及步行覆盖均可按相同字节重新导出。格式检查、生产构建、199 项单元测试、查看器校验和 505 条资产归档检查通过。

## 2026-11-27 - 校正 610 模型发布版的西南景观回退测试

- 发布版中，Southwest Campus Green、Kincaid 或 Kendall 景观资源加载失败时均保留 610 个可选外观。修正三条沿用研究版 Annex 数量的断言。其余 19 项针对性浏览器测试通过，修正后的三项已重跑通过。本次更新测试断言。

## 2026-11-27 - 发布 Memorial Quadrangle 步道、Bailey 橡树、铭牌及 PLC 东庭院

- 校正南端交叉步道、东侧步道和圆环北侧交叉斜道，两侧直行道接入 Knight Library 北广场。导航落点沿已配准铺面接入。按校方登记补建八株 Bailey 橡树和共 26.45 平方米的根区。树冠和树干细节为估算。[步道复核](docs/paving-corridors-l2-2026-11-26.md#memorial-quadrangle-south-walks-and-knight-library-apron) · [橡树复核](docs/memorial-quad-bailey-oaks-2026-11-27.md)。
- 补建 PLC 东庭院 497.51 平方米铺装、四级台阶、三处植床、两株登记树和估放的《Vigil》底座。14 条导航边接入纪念广场和两个既有入口。纪念广场增设两块 Gilbert 嵌地铭牌和 Kincaid Field 标记。雕塑本体及铭牌现场尺寸待核对。[庭院复核](docs/plc-east-court-review-2026-11-27.md) · [铭牌复核](docs/memorial-quad-plaques-2026-11-27.md)。
- 桌面和手机生产预览逐项匹配 610 个外观 ID 与实际网格。608 个独立网格和两个采用共享几何的 ID 均加载，各端共加载 378 项资源和 457 处入口。抽查 54 项响应，与构建字节一致。构建、格式检查、199 项单测、501 项资产归档、查看器哈希、活动语义、校园扩展、地表分类和路线覆盖重建均通过。本次发布面向 GitHub Pages。Education Annex 及其入口留在研究工作树。[Pages 工作流](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-27 - 发布 Knight Library 北广场与 Kendall Plaza 南草坪

- 发布 Knight Library 北广场、Bailey 喷泉、铸石凳和三处种植台地。新增 14 条导航边绕开水池并接通既有两侧楼梯。喷泉运行状态、樱花补植点位和楼梯新灯仍待现场核对。[广场复核](docs/knight-north-plaza-review-2026-11-27.md)。
- 发布 Kendall Plaza 南草坪、步道、带收边砾石场地、三处植床、七株登记树、两盏灯和 21 条导航边。作品位置已配准，单件雕塑几何仍待补充证据。[南草坪复核](docs/kendall-plaza-landscape-review-2026-11-27.md#south-lawn-paths-and-gravel-setting)。
- 两个场地及路线覆盖文件重复导出字节一致。生产构建、格式检查、198 项单测、497 项资产归档、查看器哈希及活动语义检查均通过。桌面和手机生产预览逐项匹配 610 个在用外观 ID 与实际网格，各加载 457 处入口和 374 项资源。48 项抽查响应与生产构建字节一致。本次发布面向 GitHub Pages。Education Annex 与西侧入口场地随新增外观留在研究工作树。[Pages 工作流](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-27 - 发布校园西南侧步道、庭院与阶台

- 发布墓园和 Southwest Campus Green 的铺面导航接入修正、Kincaid Green 与 Lokey 庭院、Education South 南亭与台阶，以及 Kendall Plaza 的阶台、花池、乔木和步道。[景观台账](docs/landscape-l2-inventory.md)。
- 本版包含 610 个在用外部模型 ID 和 457 处入口。桌面和手机生产预览均逐项核对 610 个模型的网格，各加载 372 项受跟踪资源。格式检查、198 项单测、495 项资产归档校验和查看器哈希通过。本版由 `main` 触发 GitHub Pages 发布。[Pages 工作流](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-27 - Kendall Plaza 阶台与 Education South 南亭（本地）

- 用多期航片、地面激光点和校园照片配准下层砖铺广场、东侧三道阶台及架高花池。新增 25 株登记树、四张长凳、三根灯杆和 30 条导航边，串联广场、南侧步道及东侧绕行线路。Southwest Campus Green 的接驳改走下层广场，净增两条边。[Kendall Plaza 复核](docs/kendall-plaza-landscape-review-2026-11-27.md)。
- 恢复 Lokey 庭院南亭、四根柱、抬高平台和两段合计 19 级的代表性台阶。上门槛与台阶数为估算。校方调查将现有南北向有顶走廊识别为通往 Education South 的南侧廊道。[南亭复核](docs/kincaid-education-landscape-review-2026-11-27.md#south-pavilion-and-staircase)。
- 桌面及手机生产预览各核对 610 个外部网格、372 项资源和 27 个 Kendall 路径点。四条路线避开东阶台，控制在铺面边缘 0.13 米的容差内。重复导出、构建、格式检查、198 项单测、十项相关浏览器检查、495 项资产归档及查看器哈希均通过。改动保存在本地，Pages 仍为 `c2020b7`。

## 2026-11-27 - Kincaid Green 与 Lokey Education 庭院（本地）

- 恢复马蹄形步道和砖铺庭院。补建 841.57 平方米混凝土铺面、408.76 平方米砖铺、3,990.33 平方米草坪、七处种植区和 52 株登记树，含五株历史道格拉斯杉。补建四张长凳、三根灯杆及 31.40 米的 Scholar’s Walk 有顶廊道。[场地复核](docs/kincaid-education-landscape-review-2026-11-27.md)。
- 增加 45 条导航边并核对 43 个路径点。查看器先依次登记墓园和 Southwest Campus Green 的路径包，再装载相连场地。两端生产预览均通过五处铺面及四处碰撞探针。一条抽检路线在转弯处距离铺面边缘最远 0.133 米。
- 两次导出逐字节一致。四组前后对比、两端的 610 个外部网格和各 370 项资源、198 项单测、十项相关浏览器检查、493 项资产归档和查看器哈希通过。改动保存在本地，Pages 仍为 `c2020b7`。

## 2026-11-27 - 校正墓园与 Southwest Campus Green 的步行接入（本地）

- 当落点位于已配准铺面时，按步道、平台、墓园东梯及 Rankin Lane 人行道约束导航端点连线。场地网格哈希匹配、路径成功载入后启用对应边界。铺面外落点仍可近似接入，Lot 20 行车通道不纳入步行铺面。[场地复核](docs/southwest-campus-green-review-2026-11-27.md#paved-route-access)。
- 桌面和手机各验证 610 个外部模型网格及 368 项资源。五条原有捷径和一条北段 Risdon Lane 对照路线均在铺面边界 0.13 米容差内，五组偏移落点的双向路线也通过。墓园至停车场的样本由 116.91 米增至 250.87 米。一条路径有 1.025 米沿铺面边缘行进，偏移仍在配准容差内。
- 两个场地包与线上版本逐字节一致，新铺面边界文件重复导出一致。生产构建、格式检查、198 项单元测试、九项相关浏览器测试、491 项资产归档和查看器哈希通过。导航改动保存在本地，Pages 当前为 `c2020b7`。

## 2026-11-27 - 发布 Southwest Campus Green 与 Spangler South Garden

- 补建 5,490.41 平方米草坪、1,293.48 平方米平台和步道、11 处种植区，并按校园树籍配准 29 株乔木。补建三张长椅、四根灯杆和代表性 Lot 20 标识，恢复停车场的两段斜线通道、四处无障碍图标及可辨树池路缘。[场地复核](docs/southwest-campus-green-review-2026-11-27.md)。
- 增加 40 条导航边，核对 39 个路径点。西南场地通过哈希锁定的墓园描述文件验证共用接点。浏览器抽检中的端点捷径仍会离开建模铺面。已在台账标注 Wayne Chabre 的《Trees of Knowledge》作品群，单件底座和可再发布的造型仍待核对。
- 两次导出逐字节一致。六组对比图及八处铺面探针核对了平台、草坪、停车场和墓园接驳。桌面和手机均加载 610 个模型网格与 368 项资源。生产构建、格式检查、197 项单元测试、12 项相关浏览器测试、491 项归档及查看器哈希通过。改动纳入 11 月 27 日室外 L2 发布。

## 2026-11-27 - 发布 Pioneer Cemetery 西北侧与 Knight Library 接驳

- 配准 Knight Library 侧 197.42 平方米铺面，校正 Conger Lane 的可见走线及 Dorris、Walton 和 Cherry 三处横向接点。补建 30.75 米草径、两处常春藤地被、七组边石和 14 处无名碑形。树冠下的路宽和小构件剖面仍用估算。[墓园西北侧复核](docs/pioneer-cemetery-landscape-review-2026-11-26.md#conger-lane-shelley-lane-and-the-library-approach)。
- 增加 50 条导航边。桌面和手机均配准 48 个路径点，并在建模道路上找到从图书馆接驳处至北段 Risdon Lane 的 244.03 米路线。另两条查询路径的端点捷径分别经过 31.35 米和 9.34 米未铺面草地。登记的导航边沿建模路面布置。
- 留存六组对比图，两次导出一致，方形跑道和 University Street 对照导出逐字节一致。桌面和手机生产预览各核对 610 个模型网格、366 项资源及七处西北侧铺面和净空。构建、格式检查、197 项单元测试、11 项相关浏览器测试及 489 项归档校验通过。改动纳入 11 月 27 日室外 L2 发布。

## 2026-11-27 - 发布 Pioneer Cemetery 东侧与南侧周界

- 在 University Street 与 Rankin Lane 一带补建 1,839.82 平方米草坡、四处低矮种植、16 组外露边石、22 处无名碑形和东南角 13.05 米分级矮墙。可见位置按多期影像配准，墙体尺寸、碑形和植物形态采用估算。短矮墙为视觉几何。[墓园周界复核](docs/pioneer-cemetery-landscape-review-2026-11-26.md#university-street-and-rankin-lane-perimeter)。
- 校正 Southgate 西侧人行道，将 University Street 的两处路径点移到改正后的铺面上。墓园原有三角面全部保留。University Street 的网格及 Hayward 中段与 East 15th 的对照导出逐字节一致。墓园、方形跑道与 University Street 三处改动均通过重复导出。[Southgate 复核](docs/hayward-square-track-review-2026-11-27.md#southgate-west-approach-at-pioneer-cemetery)。
- 桌面和手机生产预览各核对了 610 个外部模型 ID 与网格，并加载 366 项受跟踪资源。到 Memorial Square 和 Southgate 至 Agate 的路线分别为 113.62 米和 409.09 米。七组前后对比、15 处墙顶探针、生产构建、格式检查、197 项单元测试、11 项相关浏览器测试、489 项归档及查看器哈希均通过。改动纳入 11 月 27 日室外 L2 发布。

## 2026-11-27 - 发布 Hayward 中段和 East 15th 室外 L2

- 发布 Hayward 南侧通道、Turf Field 1 和 2、Jane Sanders 旗杆步道及 SRC 东侧步道。步道接通 East 15th，练习场恢复标线和围栏，两片球场及其沿线共清除十株推断树。分隔带台阶的踏步与栏杆尺寸仍待近景确认。[Hayward 复核](docs/hayward-midblock-review-2026-11-27.md)。
- 发布 University Street 至 Agate Street 的 East 15th 和 Powell Plaza。西段过街线和东段带花坛的步道接通体育场入口、SRC 和 Agate。场地包增加 54 条导航边、62 株登记树，并补建代表性的广场设施、种植与门栏。[East 15th 复核](docs/east-fifteenth-hayward-review-2026-11-27.md)。
- 两包重复导出均逐字节一致。桌面和手机生产预览各核对了 610 个室外模型 ID 及其网格，并加载 366 项受跟踪资源。两端测得 University Street 至 Agate 路线均为 373.06 米。构建、格式检查、197 项单元测试、11 项浏览器测试、489 项归档校验及查看器哈希均通过。发布通过 main 的 GitHub Pages 工作流执行。[部署记录](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-27 - East 15th 和 Powell Plaza（本地）

- 接通 University Street、Straub、Onyx、SRC 与 Agate。复原西段沥青铺面和双线过街，补建 Onyx 以东带错列花坛的铺砖步道。使用 62 株校园登记树，并补建八张座椅与九根灯杆。[场地复核](docs/east-fifteenth-hayward-review-2026-11-27.md)。
- 复原 Powell Plaza 三根高旗杆、曲线阶梯低台、三座信息牌和 47.19 米入口门栏。布局依据校方规划、航片和照片。材质颜色、旗帜、构件尺寸和植物形态采用估算。
- 八条分支共增加 54 条导航边。本批改动保存在本地，线上版本为 `4945461`。

## 2026-11-27 - Turf Field 1 与 Student Recreation Center 东侧步道（本地）

- 将 Hayward 场地包向北延伸，补建 5,515.37 平方米 Field 1 人工草坪、两座球门、足球和多用途标线、70.43 米北缘围栏、两张长椅、三根灯杆及三处种植带。移除三株与开敞草坪冲突的推断树。赛事图标注的体育场侧分隔带台阶待近景核对踏步和栏杆。[场地复核](docs/hayward-midblock-review-2026-11-27.md#turf-field-1-and-the-student-recreation-center-approach)。
- 将 Field 2 西侧步道延伸至 East 15th，并接入 SRC 既有东入口前坪。较上一版增加 1,378.25 平方米铺装和 18 条导航边。桌面和手机生产预览均加载 610 个模型的网格及 364 个资源，分别核对 East 15th 至 East 18th 步道的 362.60 米路线，以及 SRC 东入口前坪至南侧通道的 171.51 米路线。
- 两次导出逐字节一致，六组对比图覆盖球场、分隔带、接驳铺面和种植带。构建、格式检查、197 项单元测试、11 项浏览器测试、487 个归档资产和查看器哈希均通过。本批改动保存在本地，线上版本为 `4945461`。

## 2026-11-27 - Hayward 南侧通道、Field 2 与 Jane Sanders 旗杆步道（本地）

- 配准从 Howe Field 广场到 Agate 既有过街线的东西向通道。增加 1,245.65 平方米铺装、八级台阶、两侧扶手、五处种植带、70.95 米围栏，以及沿 Jane Sanders 东侧通向 East 18th 的 22 根代表性旗杆。构件尺寸、台阶高差与旗帜采用估算。赛事期间通行以场馆安排为准。[场地复核](docs/hayward-midblock-review-2026-11-27.md)。
- 重建 5,894.19 平方米 Field 2 人工草坪、白色和黄色标线、分隔带及南侧球门。按地形归档拟合场地高程，移除场内和步道边的七株推断树。
- 两次独立导出逐字节一致，并留存七组对比图。桌面和手机生产预览各加载 610 个模型的网格及 364 个资源，均配准 56 个路径点并沿新通道走完 386.99 米。八级踏步和四处草坪探针与建模高度一致。格式检查、生产构建、197 项单元测试、11 项浏览器测试、487 个归档资产及查看器哈希均通过。场地包保存在本地，线上版本为 `4945461`。

## 2026-11-27 - 发布 Agate Street 南段、Hayward 室外场地和 University Street

- 发布 East 15th 至 East 18th 的四个 L2 场地包。Agate Street 补建两侧步道并接入 Hayward 和 Knight Law。Turf Field 4 与投掷区新增标线、围栏和公共步道。Hayward 方形跑道、Turf Field 3 与六片网球场经 East 18th 步道接到 Southgate 砖铺过街。[Agate Street 南段复核](docs/agate-fifteenth-eighteenth-review-2026-11-27.md) · [练习场复核](docs/hayward-practice-fields-review-2026-11-27.md) · [方形跑道与 Southgate 复核](docs/hayward-square-track-review-2026-11-27.md)。
- 重建 University Street 两侧步道、两处双线过街、八处设施和 24 株登记树，增加 76 条导航边。西侧接 Dorris 台阶及 Rankin Lane，东侧接 Jane Sanders 与 Howe Field。调整西侧路灯旁的导航点，以满足浏览器 0.5 米的避障余量。停车标线、树冠与小型设施尺寸采用估算。[University Street 南段复核](docs/university-south-axis-review-2026-11-27.md)。
- 四包合计增加 217 条导航边。University Street 两次独立导出逐字节一致。桌面与手机生产预览各核对 610 个模型 ID 及其网格，并加载 362 个应用与场景资源。两侧步道抽检路线分别为 340.81 米和 341.01 米。构建、格式检查、197 项单元测试、12 项浏览器测试、485 个归档资产及查看器哈希均通过。发布通过 main 的 GitHub Pages 工作流执行。[部署记录](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-27 - Hayward 方形跑道、Turf Field 3 与 Southgate（本地）

- 重建四道环道、两处编号八道直道、Turf Field 3 和六片室外网球场。补建两组球门、六张球网、风挡、阶梯看台和照明，清除场内八株推断树。高程、器材尺寸和部分标线采用估算。[方形跑道与 Southgate 复核](docs/hayward-square-track-review-2026-11-27.md)。
- 将 East 18th 北侧步道经 Jane Sanders Stadium 接至 University Street，补建 Southgate 砖铺过街、两根灯柱和向北的步道支线。新增 36 条导航边。桌面和手机各加载全部 610 个外部模型网格及 360 项资源，并得到相同的 409.09 米路线。
- 两次导出逐字节一致，Turf Field 4 对照复导一致。七组前后对照、1,386 处网格高程探针、十一处铺面与五处碰撞探针、197 项单测、十项相关浏览器测试、生产构建、格式检查和 483 项归档通过。改动留在本地，Pages 为 `e193eda`。

## 2026-11-27 - Turf Field 4 与 Hayward Field 练习场（本地）

- 补建 5,126.94 平方米人工草坪及足球和多用途标线、球门、相邻投掷草地、投掷圈和围网。沿街增补钢栏、关闭的双扇门、24 根外围网柱、低矮种植和 69 根代表性旗杆。清除场内和围栏带九株推断树。旗面、网高、器材尺寸及高程采用估算。[练习场复核](docs/hayward-practice-fields-review-2026-11-27.md)。
- East 18th 公共步道沿旗杆带向西延伸，新增 19 条导航边。桌面与手机均加载 610 个外部模型网格及 358 项资源。从 Agate 东侧出发的路线为 247.95 米，距关闭的双扇门至少 2.59 米。七处铺面、五处碰撞和 888 处场地网格探针通过。
- 两次独立导出逐字节一致，Agate 前一段复导一致。七组配对视图核对球场、围网、双扇门和步道。构建、格式检查、197 项单测、14 项相关浏览器测试、481 项归档和查看器哈希通过。练习场与 Agate 南段改动留在本地，Pages 为 `e193eda`。

## 2026-11-27 - Agate Street 从 East 15th 至 East 18th（本地）

- 重建道路、两侧步道、Knight Law 和 Hayward Field 临街入口、East 17th 两处过街线和 East 18th 北侧过街线。增补 12 处路侧设施、37 根代表性旗杆和 60 株校方登记树。路缘高程、旗帜用色和种植尺寸采用估算。[Agate Street 南段复核](docs/agate-fifteenth-eighteenth-review-2026-11-27.md)。
- 新增 86 条导航边。桌面和手机生产预览均逐项加载全部 610 个外部模型的三角网格，并核对 83 个路点。三条过街路线分别为 27.25 米、27.77 米和 25.95 米。八处铺面通行探针及四处设施碰撞探针均通过。
- 两次独立导出逐字节一致。七组配对视图核对 East 15th 接点、场馆和法学院临街面、旗杆步道及两处南侧路口。生产构建、格式检查、197 项单测、七项浏览器测试、479 项归档检查和查看器哈希通过。改动留在本地，Pages 为 `e193eda`。

## 2026-11-27 - 发布 Rankin Lane、Great Lawn 与 Agate Street 景观 L2

- 沿 Rankin Lane 扩展 Pioneer Cemetery 景观，新增 322.94 平方米人行道、六组墓区边石、十处无名墓碑、三株阔叶树和 27 条导航边。第五株 Charles Lawson 玫瑰在 597 区块内估放。五组配对视图核对沿街景观，两次独立导出逐字节一致。[Rankin Lane 复核](docs/pioneer-cemetery-landscape-review-2026-11-26.md#rankin-lane-southern-fringe-and-block-597)。
- 发布 Great Lawn 黑橡树庭院与西侧步道，以及 Agate Street 从 East 13th 至 East 15th 的铺面、错位过街、标识和安全岛。三处合计增加 119 条导航边。植株、部分小品尺寸及高程采用照片估算。[Great Lawn 复核](docs/hamilton-great-lawn-duck-dunes-2026-11-26.md#great-lawn-black-oak-court-and-western-routes) · [Agate Street 复核](docs/agate-thirteenth-fifteenth-review-2026-11-27.md)。
- 桌面和手机生产预览分别核对全部 610 个室外 L2 ID 的三角网格，并加载 354 项场景与应用资源。两者均得到 304.87 米的墓园至 Rankin Lane 路线及 25.21 米的 Agate Street 过街路线。构建、格式检查、197 项单测、七项相关浏览器测试、477 项归档检查及查看器哈希通过。本次发布由 main 上的 Pages 工作流部署。[部署历史](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-27 - Agate Street 从 East 13th 至 East 15th（本地）

- 配准 3,255.50 平方米道路、1,975.80 平方米人行道、两段错位过街、安全岛和 Powell Plaza 接点。补建四段链栏、四组标识、自行车道线、十段过街边线和八株登记树。路缘、标识及低矮种植采用估算。[Agate Street 复核](docs/agate-thirteenth-fifteenth-review-2026-11-27.md)。
- 七组路径新增 67 条导航边，接通两侧人行道、错位过街和已有 Great Lawn 入口。桌面与手机生产预览均逐项加载 610 个外部模型的网格，得到相同的 25.21 米过街路线和 38.03 米西侧至树庭路线。
- Agate 两次导出一致，East 13th 对照复导逐字节复现。六组配对视图、构建、格式、197 项单测、七项相关浏览器测试、477 项归档检查和 420 项查看器哈希通过。Agate 和 Great Lawn 留在本地，Pages 为 `0502056`。

## 2026-11-27 - Great Lawn 黑橡树庭院与西侧步道（本地）

- 按校方和建筑师照片补建黑橡树及双支撑木桩、两端降低的开口弧形座墙、碎石地坪和球形灯。新增两处覆盖木屑的种植带，布置草丛和低矮灌木。西南角位置、高程与植被尺寸采用照片估算。[现场与模型复核](docs/hamilton-great-lawn-duck-dunes-2026-11-26.md#great-lawn-black-oak-court-and-western-routes)。
- 将 Agate Street 接到庭院开口、南侧步道和西环道，共新增 25 条导航边。利用原 Hamilton 铺面并补齐 6.56 平方米接缝段。原 Hamilton GLB 和描述文件复导后逐字节一致。
- Great Lawn 两次独立导出一致。四组生产预览对照核对座墙、开口与进场步道。桌面和手机均逐项加载 610 个外部网格并得到 21.75 米的树庭路线。四处铺面通行检查与四处座墙、灯柱及树干碰撞检查通过。生产构建、格式、197 项单测、七项相关浏览器测试、475 项归档检查及 418 项查看器哈希通过。改动留在本地，Pages 为 `0502056`。

## 2026-11-27 - 发布 East 13th Avenue 景观 L2

- 发布 Kincaid 至 Columbia 三段景观，涵盖西入口、Lillis 广场、Heart of Campus 纪念砖、EMU 回转圆场与自行车棚、Agate 路口过街线及 Duck Dunes 步道。三段合计新增 180 条行人导航边。[西入口复核](docs/east-thirteenth-west-gateway-review-2026-11-27.md) · [中段复核](docs/east-thirteenth-central-review-2026-11-27.md) · [东段复核](docs/east-thirteenth-east-review-2026-11-27.md)。
- 使用有日期的航片和照片配准东段路缘、坡道、十一处花坛和八株树。东段沿用 Ford/Arena 地形校正，Columbia 路口铺面高于地形。路缘细节、车棚尺寸和部分 2026 年新建绿带采用估算。
- 东段两次独立导出逐字节一致。桌面和手机生产预览分别逐项加载全部 610 个外部模型的三角网格，各检查 350 项场景与应用资源。两者均得出 918.72 米的 Kincaid 至 Columbia 路线和 13.39 米的 Duck Dunes 东门路线。生产构建、格式检查、197 项单测、473 项归档检查和 416 项查看器哈希检查通过。GitHub Pages 从 main 构建本次发布。[部署历史](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-27 - East 13th Avenue 中段从 Lillis 至 University Street（本地）

- 按三期 Lane County 航片配准中段，补建沥青、两侧步道、Fenton 和 Allen 通道旁过街线、路缘开口及自行车标线。恢复 Heart of Campus 纪念砖铺地、两座自行车棚、路口北侧拱棚和六根路桩。棚体形状、路缘高程及车架数量为估计。[中段复核](docs/east-thirteenth-central-review-2026-11-27.md)。
- 补建七处花坛和六株登记树，撤下 Lawrence 入口铺面内的一株程序树。六组路径增加 43 条导航边，北侧分支止于 Friendly 施工区西边，通过路线走南侧。临时围挡和施工拖车待准确配准。[Friendly Hall 施工公告](https://news.uoregon.edu/content/get-update-construction-activity-around-university-0)。
- 两次独立导出一致。六组配对视图覆盖 Lillis 接缝、车棚、Fenton 过街线、南侧人行道与广场。桌面及手机生产预览均逐项加载 610 个外观网格，并返回相同的 246.63 米南侧路线。构建、格式、197 项单测、9 项浏览器测试、471 项归档及 414 项查看器哈希通过。13th Avenue 西段和中段 改动留在本地，Pages 为 `854a927`。

## 2026-11-27 - East 13th Avenue 西入口与 Lillis 广场（本地）

- 按三期县航片和 2024 年夏季街景配准 Kincaid 路缘、沥青、两处条纹过街线和西侧一处平行过街线。补建两座砖柱、两段铁栏、八根路桩、导览牌和停车标识。六组路径新增 40 条导航边并保留中央通行空间。[西入口与广场复核](docs/east-thirteenth-west-gateway-review-2026-11-27.md)。
- 补建三处花坛和五株登记树，并按现场照片建模《Thinker Duck》的圆形基座、浅色底板和双铭牌。铺装细节、入口构件尺寸和树冠为估计，雕塑本体待可再发布的几何来源。[安装记录](https://news.uoregon.edu/year-review-2024)。
- 两次独立导出一致。五组生产预览对照覆盖过街线、标识与广场。桌面和手机视口均逐项加载 610 个外部模型，并得到相同的三条入口至广场路线。生产构建、格式检查、197 项单测、5 项浏览器测试、469 项归档和 412 项查看器哈希通过。变更在本地，Pages 为 `854a927`。

## 2026-11-27 - 发布 Dads’ Gates、Normal Gate 与 Pioneer Cemetery 景观细节

- 发布 Dads’ Gates 六扇敞开铁门、绿地、路缘、树木及从 East 11th Avenue 延伸至 Lillis 北侧的步道。按校方现状图和修复照片补建迁址后的 Normal Gate 铁拱及绿柱。三期改扩建后航片校正北段车道走向，全段共 65 条导航边。铁件细节、铁拱落位及植被尺寸为估计。[Dads’ Gates 复核](docs/dads-gates-landscape-review-2026-11-27.md) · [Normal Gate 与轴线南段复核](docs/normal-gate-axis-landscape-review-2026-11-27.md)。
- 一并发布四处 Charles Lawson 玫瑰、GAR 纪念碑南侧一组边石和三处航片可辨墓碑。公开墓园图裁掉南缘，597 区块仍待定位。[墓园复核](docs/pioneer-cemetery-landscape-review-2026-11-26.md#charles-lawson-roses-and-the-plot-south-of-the-gar-monument)。
- 两次独立导出一致。桌面与手机生产预览均逐项加载台账中 610 个外观 ID 对应的网格，至 Lillis 的导航路线为 174.87 米。生产构建、格式、197 项单测、8 项浏览器测试、467 项归档校验及 410 项查看器哈希通过。本次通过 main 上的 GitHub Pages 工作流发布。[部署历史](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-27 - Dads’ Gates 铁艺与校园北入口（本地）

- 补建六扇敞开的锻铁门扇、弧形栏杆、两座灯柱、青铜圆章和两侧门楣。补齐弧形车道、剧院入口步道、四处种植带和四株登记树，撤下穿入西侧步道的一株程序背景树。外翼跨度、铁件细节、圆章和植被尺寸按资料估计。[Dads’ Gates 复核](docs/dads-gates-landscape-review-2026-11-27.md)。
- 补建 807.11 平方米沥青、304.96 平方米混凝土及 32 条导航边，两次导出一致。六组配对视图、铺面与门洞检查以及桌面和手机生产预览均通过，两端同时加载 610 个外部模型。构建、格式、197 项单测、467 项归档与 410 项查看器哈希通过。改动在本地，Pages 仍为 `bcb962f`。

## 2026-11-27 - Pioneer Cemetery 的 Charles Lawson 玫瑰与南侧墓区边石（本地）

- 将旧墓园编号图配准到现有路网，在 267、331、467 和 507 区块内估放春季开花的 Charles Lawson 玫瑰。公开底图裁掉南缘，第 597 区块待定位。[墓园复核](docs/pioneer-cemetery-landscape-review-2026-11-26.md#charles-lawson-roses-and-the-plot-south-of-the-gar-monument)。
- 按多期航片补建 GAR 纪念碑南侧一组开放边石和三处无名墓碑。墓园场景共登记 16 组边石和 26 处航片可辨石件。植物落位和构件尺寸采用估计。
- 两次导出一致，既有细节三角面及另五个墓园网格均与发布包一致。桌面和手机生产预览均加载新增四处玫瑰及台账中 610 个模型，墓园路线为 113.62 米。格式、197 项单测、生产构建、465 项归档与 408 项查看器哈希通过。变更在本地，Pages 仍为 `bcb962f`。

## 2026-11-27 - 发布 Heritage 庭院、Howe Field 纪念门与历史场地细节

- Hello Walk 延伸至翻修后的 University Hall 和 Villard Hall 庭院，新增四组路支及 30 条导航边。补建铺装、八处种植床、四株示意幼树、座椅、灯具、University Hall 楼名牌和 Villard 南侧台阶与坡道。移除两株穿入新铺装的程序背景树。高程、尺寸和植物物种采用估计。[Heritage 庭院复核](docs/heritage-courtyard-landscape-review-2026-11-27.md)。
- 一并发布此前核对的 Howe Field 纪念门、Fenton 两处纪念水设施、Hello Walk 南段和 Pioneer Cemetery 的 Smith Vault 及邻近墓区边石。[景观发布范围](docs/landscape-l2-inventory.md)。
- 庭院两次导出逐字节一致。五组固定镜头对比及桌面、手机生产预览核对了步道、标识、阶梯和扶手，两端均加载台账中 610 个外部模型对应的网格。格式、197 项单测、生产构建、465 项归档与 408 项查看器哈希检查通过。发布使用 main 的 GitHub Pages 工作流。[部署历史](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-27 - Howe Field 纪念门入口和 1920 届饮水台（本地）

- 恢复 Howe Field 三段混凝土墙、两扇固定铁门、带铁格的售票窗口、台面及纪念牌。补建 731.96 平方米铺装、161.00 平方米沥青、六处种植小片和椭圆雨水花坛。墙厚、铭牌、植被和尺寸为估计。[Howe Field 景观复核](docs/howe-field-gates-landscape-review-2026-11-27.md)。
- 按校方场地图和照片恢复 Fenton Hall 东侧的 1920 届饮水台，带凸棱立柱、四支弯臂、四个圆碗与喷嘴。位置、比例和材质采用估算。Fenton 外观与 Hello Walk 网格与上次导出一致。[Fenton 饮水台复核](docs/fenton-exterior-review-2026-11-24.md#class-of-1920-drinking-bubbler)。
- 两套资产重复导出一致。五组配对视图和九项浏览器检查覆盖门洞净空、铺装、花坛、饮水台、Fenton 进出门和损坏包回退。桌面与手机生产预览均加载 610 个模型 ID 对应的网格，五条新增导航边接通 University Street 至广场，测试路线均为 49.36 米。格式、构建、197 项单测、465 项归档与 408 项查看器哈希通过。变更在本地，Pages 仍为 `63263a9`。

## 2026-11-27 - Smith Vault、1913 届纪念喷泉和 Hello Walk（本地）

- 补建 Smith Vault 的浅四坡抹灰顶和端面铭牌，配准 Cherry Avenue 附近两组可辨墓区边石。墓室高度和铭牌朝向为估计。既有墓园铺装、台阶、树冠、附属设施及导览亭网格与发布版一致。[墓园复核](docs/pioneer-cemetery-landscape-review-2026-11-26.md#smith-vault-and-adjacent-plot-edges)。
- 在 Fenton Hall 北侧恢复阶形喷泉池和四脚圆碗。Hello Walk 从 E 13th Avenue 接至 University Hall 南侧弯道，增加 242.80 平方米铺装和 17 条路线边。树冠遮挡处的连接及喷泉标高为估计。Fenton 建筑外观网格与发布版一致。[Fenton 景观复核](docs/fenton-exterior-review-2026-11-24.md#class-of-1913-fountain-and-hello-walk)。
- 两处独立重复导出均一致。三组配对视图、10 项浏览器用例、197 项单测、格式检查、生产构建、463 项归档核对和 406 项查看器哈希检查均通过。桌面和手机均实际加载 610 个外观 ID 对应的网格，并得到相同的 105.19 米 Hello Walk 路线。改动在本地，Pages 仍为 `63263a9`。

## 2026-11-27 - 发布室外 L2 景观增补

- 将 Pioneer Cemetery 内部景观与 Memorial Square 导览亭、Gerlinger Field Green、Women’s Memorial Quad、Gerlinger Entrance Green 及 Straub Hall Green 纳入默认室外场景。保留 610 个在用建筑与设施外观 ID、457 个入口和 139 条走廊记录。[景观台账](docs/landscape-l2-inventory.md)。
- 推送前通过格式检查、197 项单测、生产构建和 463 项资产归档检查。发布使用 main 分支的 GitHub Pages 工作流。[部署记录](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-27 - 校园中部绿地与 Memorial Square 导览亭（本地验证）

- 配准 26 段步道、Gerlinger 马蹄形车道、University Street 人行横道、台地墙与楼梯、七张石凳、自行车架及艺术平台。按树籍配置 30 株乔木，移除 54 株冲突的程序树与四株灌木。台阶与小品尺寸为估计。Straub 艺术点位采用平台和说明牌。[校园中部绿地复核](docs/central-campus-greens-review-2026-11-27.md)。
- 按照片和航片补建 Pioneer Cemetery 木结构导览亭及相邻绿牌。公告栏布局和尺寸为估计，两处碰撞范围之外的通道保持开放。[Memorial Square 导览亭](docs/pioneer-cemetery-landscape-review-2026-11-26.md#memorial-square-kiosk-and-sign)。
- 两次导出一致。场地增加 63 条路线边，Women’s Memorial Quad 至 Straub 的测试路线从 310.76 米缩短到 248.58 米。本地生产预览在桌面和手机均加载 610 个模型 ID 对应的网格，保留 457 个入口和 139 条走廊记录。生产构建、197 项单测、15 项相关浏览器用例、463 项归档检查和 406 项查看器哈希检查均通过。新景观保留在本地，线上仍为 `bb23e9b`。[景观台账](docs/landscape-l2-inventory.md)。

## 2026-11-27 - Gerlinger Field Green 与 Pioneer Cemetery 内部景观（本地）

- 恢复 Gerlinger 开敞草坪、六段步道、Annex 停车地坪和混凝土外梯、约 39 米矮墙、停车标识及三处种植带。配准十株边缘乔木，移除与草坪及步道冲突的 42 株程序树和 12 株灌木。外梯踏步估计为 15 级。[Gerlinger Field Green 复核](docs/gerlinger-field-green-review-2026-11-26.md)。
- 配准墓园内可辨的四段草地小巷、13 组墓区边石、维护屋和开放式棚架，撤下一株穿过棚架屋面的程序树。至 Memorial Square 的既有路线仍为 113.61 米。[Pioneer Cemetery 复核](docs/pioneer-cemetery-landscape-review-2026-11-26.md#november-27-inner-plots-and-support-structures)。
- 两份资产均可逐字节复现。六组对照视角及 19 项相关浏览器用例通过，包含植被回退与损坏资源回退。桌面和手机的本地生产预览各核对到 610 个在用模型的实际网格及 457 个入口。生产构建、197 项单测、461 项归档检查和 404 项查看器哈希检查均通过。改动保留在本地，线上为 `bb23e9b`。[景观台账](docs/landscape-l2-inventory.md)。

## 2026-11-26 - 发布 Pioneer Cemetery 首批景观

- 配准八条砂石道、University Street 东入口 11 级台阶、东 18 街挡墙、墓园石牌、GAR 纪念碑、23 处代表性墓碑、六处遗产玫瑰和 121 个估算树冠。默认场景抑制 15 株位置冲突的程序背景树。[场地及资料复核](docs/pioneer-cemetery-landscape-review-2026-11-26.md)。
- 两次导出一致。五组前后视角、113.61 米路线及桌面和手机的站立高度与碰撞核对通过。资产校验失败时恢复旧场景及原树网格。生产构建、197 项单测、八项相关浏览器用例及 459 项资产检查通过。桌面和手机均核对到同一组 610 个可选外观。
- 通过 main 分支的 GitHub Pages 工作流发布。墓园剩余构件和其他景观按地点逐项核对。[部署记录](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml) · [景观覆盖台账](docs/landscape-l2-inventory.md)。

## 2026-11-26 - 发布已完成的室外 L2 场景

- 为默认 GitHub Pages 场景打包已完成的室外内容，包含 610 项在用 L2 建筑及独立室外设施、15 组 L2 室外资产和 54 条历史映射。[室外资产台账](docs/asset-refinement-inventory.md)。
- 发布前在桌面和手机生产预览中逐项核对 610 个在用模型 ID。生产构建、197 项单测、11 项相关浏览器用例和 457 项资产归档检查通过。
- 此次发布通过 main 分支的 GitHub Pages 工作流。准备发布时的线上版本为 c3dc42c。[部署记录](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-26 - 最后六处邻里外观与 Patterson 原 YMCA 地表（本地）

- 重建 Alpha Omega House、Fire Station 13、2200–2210 Birch Lane、1615 Fairmount Boulevard 和 2288 Birch Lane。按照片补全 634–640 East 16th Alley 的外廊及楼梯。移除 Patterson 已拆旧网格，按航片恢复开敞地和剩余铺面。屋面边缘、楼梯尺寸和遮挡的开口为近似。[最后一组外观复核](docs/neighborhood-exterior-closeout-2026-11-26.md)。
- 核对 13 组视角、3,542 条屋顶射线、1,930 处地表探点、3,037 个配对高程点和 7,710 条路线边。四个核对批次移除五段共 1,974 个三角面，保留 127 个相邻网格。生产构建、格式检查、197 项单测、11 项现有浏览器用例、三种注入故障回退和 457 项归档核对通过。26 点路线到达 Alpha Omega House。
- 桌面和手机生产预览均与 610 项在用 L2 外观的台账 ID 完全一致。15 组室外资产也已登记并核对为 L2。室外在用 L1 为零，保留 54 条历史映射。完整结果已在本地验证，线上版本仍为 c3dc42c。

## 2026-11-26 - Franklin 沿线建筑与河滨停车区（本地）

- 细化 959 Franklin、Hayward Inn 的 Franklin 屋翼及 Best Western New Oregon 的两处建筑外部。保留塔楼泳池与水疗池、酒店架空停车、汽车旅馆庭院及有顶车道。两处露天停车区旧网格转入历史记录，恢复可见铺面。屋顶标高、立面开间和标线为近似。[外部核对](docs/franklin-riverfront-closeout-2026-11-26.md)。
- 核对十组前后视角，移除旧批次 2,276 个三角面并保留 44 个相邻网格。桌面和手机验证了四个实体探点、五处净空、两条入口路线和两种故障回退。生产构建、格式检查、197 项单测、七项浏览器用例、可重复导出及 455 项资产归档检查通过。
- 本地台账累计 604 项 L2 外观、6 项在用 L1、53 条历史映射及 15 组室外 L2 资产。本地预览有 610 个可选地点和 461 条入口记录。线上版本仍为 c3dc42c。

## 2026-11-26 - Hamilton Hall 旧址 Great Lawn 和 Duck Dunes（本地）

- 将五段已拆 Hamilton Hall 网格换为三片平整沙场、计分牌、Great Lawn 草坪和环道。1680 East 13th Avenue 配套用房按校方地图独立登记。沙场标高、门槛和部分场地细节为近似。[场地复核](docs/hamilton-great-lawn-duck-dunes-2026-11-26.md)。
- 核对六组前后视角和 160 条地面射线。删除五段共 2,920 个三角面，保留同批 17 个相邻网格。从 Knight Library 到西侧接近点的 163 点路线沿入口铺地到达。桌面及手机验证地面、球网及围栏碰撞、入口净空和两种失败回退。生产构建、197 项单测、七项相关浏览器用例、可重复导出和 453 项归档检查通过。
- 本地台账累计 600 项 L2 外观、11 项在用 L1、51 条历史映射和 15 组室外 L2 资产。生产预览有 611 个可选地点、12 个批次成员、两项独立屋顶调整和 464 条入口记录。线上版本仍为 c3dc42c。

## 2026-11-26 - Alder、Kincaid 与东 16 至 18 街外观（本地）

- 将十一段源网格重建为二十栋外观。Grace Lutheran Church 保留西侧檐廊和 L 形露天庭院。恢复四栋 Alder 外廊公寓、Camelot 北入口与长槽、Talisman 庭院以及 The Arcade 两处屋面开口。616 East 16th 保留研究区内的两块可见屋体。[西侧复核](docs/west-alder-kincaid-exterior-review-2026-11-26.md)。
- 17,588 条有效屋面射线全部命中。11,912 个配对样本的 40 组中值中有 35 组降低。26 组视角及索引复核确认保留 96 段相邻网格。7,710 条路线边与新实体最小间距 3.309 米。桌面和手机各验证二十处选择、七项别名查询、34 个碰撞点和 36 个入口接近点。九个入口均可从 Knight Library 导览。资产损坏及源锚点偏移时均恢复十一段原记录。
- 生产构建、格式、197 项单测、七项浏览器用例、重复导出、451 项归档资产和 394 项查看器哈希验证通过。本地有 615 个可选地点和 468 条入口记录，台账有 599 项 L2 外观、16 项在用 L1、46 条历史映射及 15 组 L2 室外资产。线上仍为 c3dc42c。

## 2026-11-26 - Riverfront Parkway 铁路桥、储冷罐和 Knight Library 草坪（本地）

- 按竣工档案重建 Riverfront Parkway 四跨铁路桥、三座桥墩、栏杆及桥下连续铺面。新增鼠尾草绿色独立储冷罐外观，停用三段历史网格。Knight Library 西侧草坪重新露出已有地面和步道。[室外设施复核](docs/riverfront-plant-infrastructure-exterior-review-2026-11-26.md)。
- 两次导出字节一致。索引核对确认移除 966 个旧三角形并保留 1 段相邻批次网格。检查 7,710 条路线边，距新增实体最小水平间距为 2.154 米。通过六处路面、三座桥墩的碰撞检查，3 点桥下路线及六组配对视角验证。桌面和手机均可选择储冷罐。GLB 损坏及最后一组源锚点偏移时均恢复三段旧记录。
- 构建、格式、197 项单测、七项定向浏览器用例、449 项归档资产及 392 项查看器哈希通过。本地有 606 个可选地点、470 条入口记录、579 项 L2 外观、27 项在用 L1、44 条历史映射及 15 组 L2 室外资产。线上仍为 c3dc42c。

## 2026-11-26 - Villard、Orchard 和 Walnut 外观（本地）

- 七段旧建筑网格重建为十栋可查找建筑。Courtside 和 Skybox 各保留两处露天庭院。Courtside 西侧车库、1530 Orchard Alley 车棚和 1365 Villard 帐篷保留开放净空。Arena 前广场和 Walnut 停车区的两段误识别网格已停用，并在 ENV-05 恢复铺地。[东侧复核](docs/villard-orchard-walnut-exterior-review-2026-11-26.md)。
- 9,454 条有效屋面射线全部命中。4,100 个配对样本中，20 组中值有 16 组降低，1545 Villard 和 1576 Walnut 的四组中值增加。22 组配对视角和索引核对确认保留 57 段邻近网格，7,710 条路线边通过。桌面和手机各验证十栋选择、八个门牌查询、22 个碰撞点和 40 个入口接近点。十处入口均可从 Knight Library 导航。GLB 损坏或源锚点移位时恢复九段旧网格。
- 格式检查、197 项单测、七项定向浏览器用例、重复导出、生产构建、447 项归档资产和 390 项查看器哈希均通过。当前本地有 608 栋可选建筑、473 个入口、578 栋 L2 建筑、30 栋独立 L1、41 条历史映射及 15 组 L2 室外资产。线上仍为 c3dc42c。

## 2026-11-26 - South University 与东 20 至 21 街外观（本地）

- 将八段旧网格重建为十三栋可查找的建筑。完整核对得到十四条市政记录和十三个独立轮廓，其中 2090 Hilyard 的两条记录重复。五栋获独立 ID 并保留间隙。2028 Kincaid 保留凹入门廊和双柱。[南侧外观复核](docs/south-university-east-twentieth-exterior-review-2026-11-26.md)。
- 3,478 条有效屋面射线全部命中，2,860 个配对样本中 26 组中值有 24 组降低。18 组配对视角及索引核对保留 47 段邻近网格，7,710 条路线边通过。桌面和手机各验证十三栋选择、四个门牌搜索、21 个碰撞点和 48 个接近点。十二处入口均可从 Knight Library 导航到达。GLB 损坏或源锚点偏移时恢复八段旧网格。
- 格式、197 项单测、七项定向浏览器测试、重复导出、生产构建、台账、445 项归档资产与 388 项查看器哈希通过。默认查看器现有 607 栋可选建筑和 472 条入口记录。本地共有 568 栋 L2、39 栋独立 L1、39 条历史映射及 15 组 L2 室外资产。线上仍为 c3dc42c。

## 2026-11-26 - Patterson、Hilyard 和东 11 街外观（本地）

- 重建七处外观，保留六处原 ID。967 Patterson 新建 Sigma Phi Epsilon 会所使用新 ID，保留凹入西门、两侧屋翼和露天屋顶平台。已拆旧建筑保留历史映射。新会所按 GMA 方案和已确认门牌建模，竣工材料与尺寸待实测。[外观复核](docs/patterson-hilyard-exterior-review-2026-11-26.md)。
- 两套高程提供 5,300 条命中射线和 3,264 个配对样本，12 个误差中值有六个降低。15 组配对视角及网格检查保留 31 个邻近源范围，7,710 条既有路线边通过碰撞检查。桌面和手机各验证七栋选择、五个门牌别名、十个碰撞点和二十个接近点。校园路线可达四处入口，1009 Patterson 接入的巷道目前与主网络断开。GLB 损坏或源网格锚点偏移均恢复原有七段网格。
- 格式、197 项单测、七项定向浏览器测试、生产构建、重复导出、台账、443 项归档资产及 386 项查看器哈希通过。本地有 555 栋 L2、47 栋独立 L1、39 条历史映射与 15 组 L2 室外资产。本批尚未提交，线上仍为 c3dc42c。

## 2026-11-26 - 东北侧住宅与 Walnut Path 步桥（本地）

- 保留原场景 ID，重建 Bardell、Buckingham、Chevy Chase 和 Merewether 周边 18 栋住宅。连接 3370 Bardell 两段屋面并保留后院空地。592 Merewether 的屋翼跨出东侧地形，东向估算入口超出可步行边界。[住宅与步桥复核](docs/bardell-buckingham-and-walnut-path-review-2026-11-26.md)。
- 将 Canoe Canal 上的旧建筑网格替换为 Walnut Path 桥面、护栏和两端坡道。市政步道接入 48 条导航边，全部通过现有碰撞检查，双向过桥路径均约 235.57 米。16 段栏杆的碰撞采样通过，12 个坡道或桥面采样点高于下方地形。桥面宽度、坡道过渡和栏杆尺寸为估算。
- 两个模型包均可重复导出。22 组住宅视角保留七段同批网格，10,522 条有效屋面射线全部命中，7,362 个配对样本的 36 个中值中有 26 个降低。桌面和手机各验证 18 栋搜索选择和 28 个可通行入口采样点。两组资源损坏和步桥导航锚点偏移均触发对应的回退。格式、197 项单测、七项定向浏览器测试、生产构建、台账、441 项归档哈希及 384 项查看器哈希全部通过。
- 本地现有 548 栋 L2、54 栋独立 L1、38 条历史映射和 15 组 L2 室外资产。查看器有 602 栋可选建筑和 470 条入口记录。这两组改动尚未提交，线上仍为 c3dc42c。

## 2026-11-26 - Alder 和东 12 至 14 街十四栋外观（本地）

- 将五段源网格重建为十四栋可选外观，保留 Alder 的五段店面、Patterson 的开放中庭与低南露台、分别建模的 Chapter at Eugene 和 The Ellis 两栋高楼，以及 751 East 14th 的三栋独立建筑。The Ellis 采用施工期已批准的方案，庭院尺寸、屋顶构件及竣工饰面仍需复核。[外观复核](docs/east-thirteenth-blocks-review-2026-11-26.md)。
- 十二栋有可用高程，3,219 条射线全部命中。1,738 个配对样本的 12 个中值有 11 个降低。751 临街小屋的中值从 0.8193 米升至 0.8880 米。19 组视角保护同批 72 栋邻居，7,710 条路线边通过。桌面和手机验证十四栋选择、七个别名、19 项碰撞、12 项接近探测和三处入口导航。GLB、锚点和邻楼资源故障均触发相应回退。
- 本地台账有 530 栋 L2、73 栋独立 L1、37 条历史映射及 15 组 L2 室外资产。查看器有 603 栋可选建筑和 481 处入口。格式、197 项单测、七项定向浏览器测试、重复导出、生产构建、台账、437 项归档资产及 380 项查看器哈希均通过。本批尚未提交。线上仍为 c3dc42c。

## 2026-11-26 - 东 12 至 15 街周边二十四栋外观（本地）

- 将十六段源网格重建为二十四栋可选外观。保留 Campus Court 的露天缝、独立的 766 East 15th 贯通车道、1360 Alder 两翼间隙，以及 640、745 East 15th 和 812 East 14th 的开放庭院。Campus Court 的第二条旧网格保留历史映射。[外观复核](docs/northwest-blocks-review-2026-11-26.md)。
- 11,010 条屋面内射线全部命中。9,212 个 DOGAMI 配对样本的 24 项误差中值有 22 项降低，670 East 15th 和 812 East 14th 的中值小幅上升。30 组视角保留 53 栋同批邻居，7,710 条路线边通过。桌面和手机可选中二十四栋、搜索六个别名，通过 32 项碰撞和四项接近探测，并可导航至 821 East 15th 的估算入口。两种资源故障均恢复十六个旧网格和入口。
- 本地台账有 516 栋 L2、78 栋独立 L1、37 条历史映射和 15 组 L2 室外资产。查看器有 594 栋可选建筑及 483 处入口。格式、197 项单测、七项定向浏览器测试、重复导出、生产构建、台账、435 项归档资产和 378 项查看器哈希均通过。本批尚未提交。线上仍是 c3dc42c。

## 2026-11-26 - Alder 南段、Harris 和 Kincaid 周边二十九栋外观（本地）

- 将十七个源网格重建为二十九栋可单独选择的外观。保留 1860 Alder 的采光庭、1884 Alder 的架空停车与楼间露天楼梯、1875 Alder 的连通两翼，以及 960 和 980 East 19th 两栋独立建筑。[外观复核](docs/southwest-exterior-review-2026-11-26.md)。
- 17,436 条轮廓内射线均命中。14,670 个配对单元的 58 项中值有 57 项下降。1944 Alder 的 2013–15 年比较误差上升。37 组配对视角保留 38 栋邻居，7,710 条路线边通过。桌面及手机可选中二十九栋并搜索五个别名，验证 38 项碰撞及 12 项入口探测，并可导航到三处估算入口。两种资源故障均恢复十七个旧网格和入口。
- 本地台账有 492 栋 L2、94 栋独立 L1、36 条历史映射及 15 组 L2 室外资产。查看器有 586 栋可选建筑和 498 处入口。格式、197 项单测、七项定向浏览器测试、重复导出、生产构建、台账、433 项归档资产和 376 项查看器哈希均通过。本批尚未提交。线上仍是 c3dc42c。

## 2026-11-26 - Hilyard 与 Alder 周边二十八栋外观（本地）

- 将十六个源网格重建为二十八栋可单独选择的外观。保留 Campus Quads 通廊与车道开口、Delta Gamma 四柱门廊和 648 East 17th 的露天内庭及停车开口。东 15 街巷内两栋改建建筑的屋面按 2025 年航片配准，三层立面按现状街景复建。[外观复核](docs/hilyard-blocks-review-2026-11-26.md)。
- 15,290 条轮廓内射线均命中。12,204 个配对单元的 56 项中值有 53 项下降。三项上升来自 768 / 770 的旧屋面数据和 715 East 16th 的 2013–15 数据。35 组配对视角保留 91 栋邻居，7,710 条路线边通过。桌面及手机可选中二十八栋并搜索四个别名，通过 38 项碰撞、12 项入口探测及三处导航。两种资产故障均恢复十六个旧网格和入口。
- 本地台账有 463 栋 L2、111 栋独立 L1、36 条历史映射及 15 组 L2 室外资产。预览有 574 栋可选建筑、512 处入口。格式、197 项单测、七项定向浏览器测试、重复导出、生产构建、台账、431 项归档资产和 374 项查看器哈希均通过。本批尚未提交。线上仍是 c3dc42c。

## 2026-11-26 - Garden、Franklin 与 Millrace 周边十五栋外观（本地）

- 从十五个旧候选重建十五栋外观，四栋拆分后可独立选择，四个旧 ID 保留历史记录。复建 2125 Franklin 露天庭院及停车甲板、独立的 2117 酒店、三栋 Franklin 商铺、两栋汽车旅馆的遮盖通道和 1900 Millrace 小棚。1769 Franklin 空地与 2125 后侧屋影从默认场景撤下。[外观复核](docs/garden-franklin-review-2026-11-26.md)。
- 22,374 条轮廓内射线均命中。17,043 个配对样本的 45 项中值中有 43 项下降。2125 的 2017 年网格中值降至 0.2250 米，另两套地表数据偏差仍大。24 组配对视角保留 63 栋邻居，7,710 条路线边通过。桌面和手机通过 23 项碰撞、8 项入口探测，并可导航到两处估算入口。两种资产故障均恢复十五个旧模型和入口。
- 本地台账有 435 栋 L2、127 栋独立 L1、36 条历史映射及 15 组 L2 室外资产。查看器有 562 栋可选建筑及 525 处入口。格式、197 项单测、七项定向浏览器测试、重复导出、生产构建、台账、429 项归档资产和 372 项查看器哈希均通过。本批尚未提交。线上仍是 c3dc42c。

## 2026-11-26 - Villard、Orchard 与 Millrace 周边十八栋外观（本地）

- 将十二个旧候选重建为十七栋外观，另外建立 East 18th 花园小棚并停用旧巷道轮廓。保留五处屋面间距、1907 Garden 下的水道、2041 East 17th 的折坡屋顶和 1845 Villard 的开放车棚。[外观复核](docs/villard-orchard-garden-review-2026-11-26.md)。
- 6,654 条高程射线全部命中。4,959 个配对样本的 51 项中值中有 48 项误差下降。21 组配对视角保留 140 栋邻居，7,710 条路线边通过。桌面与手机均能选中十八栋建筑、搜索两个别名、通过 27 项碰撞与 16 项入口探测，并导航到四处估算入口。两种故障均恢复十三个旧网格和入口。
- 本地台账有 420 栋 L2、142 栋独立 L1、32 条历史映射和 15 组 L2 室外资产。预览有 562 栋可选建筑及 538 处入口。格式、197 项单测、七项定向浏览器测试、重复导出、生产构建、台账、427 项归档资产与 370 项查看器哈希均通过。本批尚未提交。

## 2026-11-26 - Fairmount、Sunset 等街区十三栋外观（本地）

- 将十二个旧候选重建为十三栋外观。1667 Fairmount 对应独立地块，30 Sunset 保留开放车棚，Parkside 保留露天环形庭院。Walnut 小屋顶与 1820 主屋独立，两处 Rose 门牌仍共用一栋模型。[外观复核](docs/fairmount-sunset-hillside-review-2026-11-26.md)。
- 8,469 条高程射线全部命中屋顶，5,712 个配对样本中有 38 项中值误差下降，共 39 项。1760 Walnut 的四处入口探测、十九处碰撞探测及 7,710 条路线边通过。桌面和手机均能选中十三栋建筑、以两个 Rose 门牌找到同一栋建筑，以及导航至 Walnut 的估算入口。两种故障均恢复十二个旧网格和入口，十八组对比视角保留 88 栋邻近模型。
- 本地台账有 402 栋 L2 建筑、155 栋独立 L1 建筑、31 条历史映射和 15 组 L2 室外资产。默认预览有 557 栋可选建筑。格式、197 项单测、七项定向浏览器测试、重复导出、生产构建、台账、425 项归档资产及 368 项查看器哈希通过。本批尚未提交。

## 2026-11-26 - Sunset Drive 两栋独立外观（本地）

- 将合并的 360 和 362 Sunset 拆成两栋 L2 建筑，两屋顶相隔约 6.166 米。360 保留原场景 ID，并重建绿色遮阳篷和抬高露台。362 新增独立 ID，并重建两层阳台与双车库门。两栋的入口位置缺少充分证据，入口列表留空。[Sunset Drive 外观核对](docs/sunset-drive-pair-review-2026-11-26.md)。
- 1,068 条高程采样射线全部命中，六项配对中值误差全部下降。四组配对视角保留 56 栋原批次邻居，7,710 条路线边通过校验。桌面和手机均可选中两个地址并验证两栋之间的空隙，两种资源故障均恢复旧模型、碰撞和入口。本地台账为 389 栋 L2、167 栋独立 L1、31 条历史映射及 15 组 L2 室外资产。默认场景有 556 栋可选建筑。格式、197 项单测、七项定向浏览器测试、生产构建、台账、423 项归档哈希和 366 项查看器哈希通过。本批尚未提交。

## 2026-11-26 - GitHub Pages 发布确认

- 提交 `c3dc42c` 已推送至 `main` 并由 GitHub Pages 发布，含 387 栋 L2 建筑外部和 15 组 L2 室外资产。匿名桌面和手机验证了 555 栋可选建筑和 559 处入口，可以选中 Fairmount 一带的十三栋新模型，并导航到两处估算入口。线上首页、场景配置、铺装描述及两份新场景资产与本地发布构建的字节一致。[提交](https://github.com/williamQ96/open-campus-uo/commit/c3dc42cdf3cab2d1f3001a804c01d5af29d64416) · [Pages 工作流](https://github.com/williamQ96/open-campus-uo/actions/runs/45899054131) · [线上查看器](https://williamq96.github.io/open-campus-uo/)。
- 独立的参考媒体任务已通过，完整的下游浏览器测试在核对时仍在运行。[下游检查](https://github.com/williamQ96/open-campus-uo/actions/runs/45899054278)。

## 2026-11-26 - 室外 L2 发布检查点

- 387 栋建筑外部和 15 组室外资产达到 L2，台账还保留 168 栋独立 L1 建筑与 31 条历史映射。默认场景有 555 栋可选建筑和 559 处入口。[资产台账](docs/asset-refinement-inventory.md)。
- 本地生产构建、格式检查、197 项单测、7 项定向浏览器测试、421 个归档资产和 364 项查看器哈希均通过，台账、地理数据、来源图像与地表校验也已通过。421 个归档资产和 364 项查看器哈希与 Git 索引一致，铺装描述文件的字节在不同平台间保持一致。完整的下游浏览器测试由 GitHub Actions 独立运行。推送后由 Pages 工作流验证并发布该提交。

## 2026-11-26 - Fairmount、Summit、Hamble 与 Hubbard 的十三栋建筑

- 保留十三栋山坡建筑原有的场景 ID。重建 2081 Fairmount 的双老虎窗、烟囱与抬高门廊，2095 的双车库，以及 2105 翻修后的屋顶、退入式门厅和曲线砖台地。四栋缺少清楚街景，十一栋的入口未能核实。[外观复核](docs/fairmount-summit-hamble-review-2026-11-26.md)。
- 8,774 条高程采样射线全部命中屋顶。6,743 个配对样本的 35 项中值中有 32 项误差下降。18 组配对视角保留 79 栋邻近模型，7,710 条路线边通过校验。桌面和手机均可选中十三栋建筑，通过 32 项碰撞探测，并可导航到两处估算入口。模型字节或最后一个源锚点损坏时均恢复旧模型和入口。暂存、重复导出、安装、构建和对外预览的资产一致。

## 2026-11-26 - Orchard、Villard 与 Fairmount 周边十六栋建筑外部（本地）

- 将十个旧网格重建为十六栋外部，保留六处屋面间距、东 19 街 1978 号的开放停车棚和 Orchard 1994 号的两片光伏阵列。Villard 1996 号同地块的无门牌附属建筑获得独立场景 ID。[十六栋外部核对](docs/orchard-villard-hillside-review-2026-11-26.md)。
- 新屋面命中全部 7,178 个采样点，4,806 个配对点的 44 项中位误差中有 42 项下降。Villard 1964 号与市政 171184 号附属建筑的 DOGAMI 中位误差上升。核对 20 组视图、82 个同批模型与 7,710 条路径边。桌面和手机可选择十六栋、查询四个别名并导航到两处估算接近点。两种无效资源均恢复十个旧网格及入口。
- 台账现有 374 栋 L2 外部、181 栋在用 L1、31 条历史记录与 15 组 L2 室外资产。格式、197 项单元测试、7 项浏览器测试、可重复导出、生产构建、台账结构、419 个归档文件及 362 项查看器哈希通过。本批留在本地，尚未提交。

## 2026-11-26 - Fairmount、Moss 与 McMorran 周边十一栋建筑外部（本地）

- 重建九个旧网格，增补东 19 街 1836 号与 Fairmount 2241 号。保留 McMorran 2303 号的开放连廊、Moss 1911 号的退入式门廊与 Fairmount 2415 号朝泳池的两层露台。Moss 1911 号的两个门牌对应同一栋建筑。[十一栋外部核对](docs/fairmount-moss-slope-review-2026-11-26.md)。
- 新屋面命中 5,245 个可用高程采样点。3,427 个配对点的 20 项中位误差有 19 项下降，Fairmount 2323 号较早一组升至 0.9369 米。Fairmount 2309 号的 2017 年单点异常偏高。核对 17 组视图、26 个同批模型和 7,710 条路径边。桌面和手机可选择十一栋、导航到两处估算接近点，通过 30 处碰撞和 8 处净空检查。两类无效资源均恢复之前的入口与碰撞。
- 台账现有 358 栋 L2 外部、191 栋在用 L1、31 条历史记录和 15 组 L2 室外资产。格式、197 项单元测试、7 项浏览器测试、可重复导出、生产构建、台账结构、417 个归档文件及 360 项查看器哈希通过。本批留在本地，尚未提交。

## 2026-11-26 - Columbia、Moss 与 Agate 周边十四栋建筑外部（本地）

- 将九个旧网格重建为十四栋外部。两家咖啡馆、东 18 街巷侧楼和三栋公寓可分别选择。Agate 两家店在共用雨棚下各有退入式门廊。新增 Columbia 2003 号独立外部，并按 2021 年经纪人外观照细化 Columbia 1980 号的阳台、老虎窗和双车库。[十四栋外部核对](docs/columbia-moss-frontages-review-2026-11-26.md)。
- 新屋面命中全部 8,583 个采样点。6,751 个配对点的 29 项中位误差均降低，Columbia 2003 号每组仅有三个配对点。核对 20 组视图、83 个同批模型及 7,710 条路径边。桌面和手机可选择十四栋，通过 27 处碰撞和 20 处入口净空探测，可导航到四栋。两类无效资源均恢复九个原屋面及入口估计。
- 台账现有 347 栋 L2 外部、200 栋在用 L1、31 条历史记录和 15 组 L2 室外资产。格式、197 项单元测试、7 项浏览器测试、可重复导出、生产构建、台账结构、415 个归档文件和 358 项查看器哈希通过。本批留在本地，尚未提交。

## 2026-11-26 - Agate 与 Emerald 周边八栋建筑外部（本地）

- 将两个局部网格重建为完整的 The Studies at 19th，保留两处天井、西侧架空停车和北侧接近点。恢复 Tom's Market 的 2024 年雨棚与店面，拆分东 20 街 1460 和 1470 号，另外重建四栋建筑外部。[八栋外部核对](docs/agate-emerald-frontages-review-2026-11-26.md)。
- 两组可用高程共命中 5,194 个采样点，2,150 个配对点的 16 项中位误差均下降。核对 16 组视图、84 个同批模型、7,710 条路径边、两处天井、三个停车开口和 31 个台阶标高。桌面和手机可选择八栋并导航到五处估算接近点。两类无效资源均恢复八个原网格及入口估计。
- 台账现有 333 栋 L2 外部、209 栋在用 L1、31 条历史记录和 15 组 L2 室外资产。格式、197 项单元测试、7 项浏览器测试、可重复导出、生产构建、台账结构、413 个归档文件和 356 项查看器哈希通过。本批留在本地，尚未提交。

## 2026-11-26 - Emerald 与 Onyx 周边十一栋建筑外部（本地）

- 从七个旧网格重建十一栋建筑外部。分开 1959 Onyx 的两栋建筑及 Emerald 巷邻楼，补建 1940 Emerald Alley，并拆分东 20 街两栋房屋。重建 1959 Onyx 巷侧楼梯和三樘关闭的车库门，以及东 21 街 1361 号的抬高门廊。[十一栋外部核对](docs/emerald-onyx-frontages-review-2026-11-26.md)。
- 两组可用高程共命中 2,768 个样点，22 个配对误差中位数有 21 个下降。1940 Emerald Alley 的 DOGAMI 中位数上升，旧网格仅覆盖两个配对点。核对 18 组视图、50 个同批模型和 7,710 条路径边。桌面与手机均可选择十一栋、导航至四处估算接近点，并通过 26 项碰撞检查。两类无效资源均恢复七个旧网格。
- 台账现有 325 栋 L2 外部、217 栋在用 L1、30 条历史记录和 15 组 L2 室外资产。格式、197 项单元测试、7 项浏览器测试、可重复导出、生产构建、台账结构、411 个归档文件和 354 项查看器哈希通过。本批留在本地，尚未提交。

## 2026-11-26 - Trinity House 与 Onyx 周边七栋建筑外部（本地）

- 按市政轮廓将六个旧网格重建为八栋建筑，东 20 街 1256 号与东 19 街 1262 号可以单独选择。恢复 Trinity House 的砖墙与标牌、东 19 街的上下双拱，以及 1931 Onyx Alley 西侧架空停车层。[八栋外部核对](docs/onyx-university-frontages-review-2026-11-26.md)。
- 两组高程共命中 2,866 个采样点，2,016 个配对点的 16 个误差中位数均下降。核对 16 组对照视图，保留 51 个同批模型，检查 7,710 条路径边。桌面和手机都可选择八栋建筑、导航至两处估算接近点，并通过 20 项碰撞检查。损坏资源和无效锚点均可恢复六个旧模型。
- 台账现有 314 栋 L2 外部、224 栋在用 L1、30 条历史记录和 15 组 L2 室外资产。格式、197 项单元测试、7 项浏览器测试、可重复导出、生产构建、台账结构、409 个归档文件和 352 项查看器哈希通过。本批留在本地，尚未提交。

## 2026-11-26 - 南缘八栋建筑外部（本地）

- Harris 街 2039 与 2061 号分别建模，University 街 2028 号后侧独立屋顶另设模型。University 街 2000 号保留矮连廊，并重建东 21 街的门廊、Potter 街院门、挡墙和临街台阶。[八栋外部核对](docs/southern-boundary-exterior-review-2026-11-26.md)。
- 两组测高共命中 3,462 个采样点，16 个配对中位误差均下降。核对 14 组对照视图并保留 106 个同批建筑。桌面和手机生产预览均可选中八栋建筑、保留两个间隙并导航到六处估算接近点。两类无效资源均恢复六栋旧模型及接近点。
- 台账现有 306 栋 L2 外部、230 栋在用 L1、30 条历史记录和 15 组 L2 室外资产。格式、197 项单元测试、7 项浏览器测试、生产构建、台账结构、407 个归档文件和 350 项查看器哈希通过。本批留在本地，尚未提交。

## 2026-11-26 - Harris、Potter 和东 20 街十栋外部（本地）

- 六个合并或残缺的旧网格更新为十栋独立登记的建筑外部，保留四处实际间隙及 Potter 1992 和 1994 号的共用建筑。重建 Harris 1925 号的竖向窗墙和带雨棚接近点、1959 号的宽老虎窗与临街台阶，以及东 20 街 1045 号的错层屋顶和围栏。[十栋外部核对](docs/harris-potter-exterior-review-2026-11-26.md)。
- 两组可用测高数据共命中 3,196 个采样点，20 个配对中位误差均下降。核对 16 组对照视角、两个批次中的 106 个原模型和 7,710 条路径边。桌面和手机均可选择十栋建筑，并能导航到八处估算接近点。损坏资源和无效源锚点均恢复六个旧模型。
- 台账现有 298 栋 L2 外部、236 栋在用 L1、30 条历史记录和 15 组 L2 室外资产。格式、197 项单元测试、7 项浏览器测试、生产构建、可重复导出、台账结构、405 个归档文件和 348 项查看器哈希通过。本批留在本地，尚未提交。

## 2026-11-26 - Central Lutheran Church 及周边七栋外部（本地）

- 两个教堂旧网格并成一栋相连建筑，保留露天内院、西侧礼拜堂立面及东侧有雨棚的接近点。重建东 19 街 1081–1083、1085–1089 和 1136 号。University 街原合并网格按市政门牌拆为四栋。[八栋外部核对](docs/potter-university-exterior-review-2026-11-26.md)。
- 两组可用高程数据共命中 6,751 个采样点，16 个配对中位误差均下降。核对 15 组对照视图、51 个同批建筑和 7,710 条路径边。桌面和手机均可搜索并导航到八栋建筑。九处接近点、内院及三处间隙通过碰撞核对。损坏资源和无效源锚点均恢复六个旧模型。
- 台账现有 288 栋 L2 外部、242 栋在用 L1、30 条历史记录和 15 组 L2 室外资产。格式、197 项单元测试、7 项浏览器测试、生产构建、可重复导出、台账结构、403 个归档文件和 346 项查看器哈希通过。本批留在本地，尚未提交。

## 2026-11-26 - South University 六栋临街外部（本地）

- Theta Chi、Delta Tau Delta、Potter 街 1860 号、Onyx 街 1930 和 1976 号以及 University 街 1941 号六栋沿用原场景 ID。Theta Chi 补齐两翼、老虎窗和南台阶。细化 Delta Tau Delta 的砖拱门、Potter 的两扇退入式门和 University 1941 号的巷侧车库。Campbell 历史提名表指向 Aspen Drive 的房产，Potter 1860 号按核实的门牌命名。[外部核对](docs/south-campus-frontages-review-2026-11-26.md)。
- 两组可用高程共 3,472 个采样点命中，12 组配对中位误差均下降。核对 12 组对照视图、51 个批次同组建筑和 7,710 条路径边。桌面和手机生产预览均可搜索并导航到六处估算接近点。损坏资源和无效源网格锚点分别恢复六栋旧模型。
- 台账现有 280 栋 L2 外部、248 栋在用 L1、29 条历史记录和 15 组 L2 室外资产。格式、197 项单元测试、7 项浏览器测试、可重复导出、生产构建、台账结构、401 个归档文件与 344 项查看器哈希均通过。本批留在本地，尚未提交。

## 2026-11-26 - Onyx 与 University 周边三组旧候选拆分为六栋 L2（本地）

- 将三组旧合并模型拆为六栋 L2 外部。为 Onyx 街 1870 号、东 19 街 1208 号后车库和 Onyx 巷 1840 号新增独立 ID。恢复巷侧外楼梯、带篱笆的前门廊、双车库门及 University 街 1825 号门廊和阳台。1840 号部分立面仍有遮挡，饰面与开口采用近似值。[六栋外部核对](docs/onyx-university-split-exterior-review-2026-11-26.md)。
- 核对 1,296 个高程配对样点和十组同机位图。十二组误差中位数均有改善，保留 54 个同批相邻模型。桌面和手机端均通过十四项碰撞、三处间隙及四条路线验证。损坏模型和错误锚点各自恢复原三组候选与接近点。
- 台账现有 274 栋 L2、254 栋在用 L1 建筑外部、29 条历史映射和 15 组 L2 室外资产。格式检查、197 项单测、七项相关浏览器测试、生产构建、台账结构、399 个归档文件及 342 项查看器校验通过。本批保存在本地，尚未提交。

## 2026-11-26 - Sigma Nu、东 18 街 1306 号及 Emerald 街 1874 号（本地）

- 三栋建筑外部沿用原 ID 升为 L2。恢复 Sigma Nu 的四柱西门廊、1306 号的开敞低檐和后侧楼梯、1874 号的四坡屋顶和蓝色正立面。三处临街接近点均为估算。1306 号使用街址作为模型名称。[外部核对](docs/south-university-exterior-review-2026-11-26.md)。
- 新屋面命中两套可用高程的全部 2,239 条射线。2,043 个配对样点的六组误差中位数均改善。2017 年仅有一个格点，模型残差为 43.90 米。核对十组同机位图及 54 个同批保留模型。桌面和手机端均通过 13 项碰撞、三条路线及两种整包回退。
- 本地台账现有 268 栋 L2、257 栋在用 L1 建筑外部、29 条历史映射和 15 组 L2 室外资产。格式检查、197 项单测、七项相关浏览器测试、构建、台账结构、397 个归档文件及 340 项查看器校验通过。本批保存在本地，尚未提交。

## 2026-11-26 - Onyx House 建筑外部（本地）

- 沿用原 ID，将 Onyx House 升为 L2。Onyx 街 1850 和 1852 两个市政地址落在同一栋楼。重建交叉浅坡屋顶、南侧低翼、巷侧两端开口和东门廊转折楼梯。遮挡窗洞、停车凹槽进深及台阶尺寸使用近似值。[外部核对](docs/onyx-house-exterior-review-2026-11-26.md)。
- 核对 1,562 条屋顶射线、五组同机位图、56 个同批保留模型和 7,710 条路线边。桌面与手机均通过十项碰撞检查，并沿 170 个点从 Knight Library 到达东侧接近点。损坏模型和错误锚点分别恢复旧楼和原接近点。预导出、重复导出、安装、构建和服务端返回的资产逐字节一致。
- 台账现有 265 栋 L2、260 栋在用 L1 建筑外部、29 条历史映射和 15 组 L2 室外资产。格式检查、197 项单测、七项相关浏览器测试、生产构建、台账结构、395 个归档文件及 338 项查看器校验通过。本批保存在本地，尚未提交。

## 2026-11-26 - 东 19 街 1340 号庭院公寓（本地）

- 沿用原 ID，将东 19 街 1340 号升为 L2。重建交叉屋脊、蓝色挂板、连通的二层外廊、开敞楼梯和抬高的庭院草坪。北侧临街接近点通往新建台阶。开口、楼梯及庭院标高使用近似值。[外部核对](docs/east-nineteenth-court-exterior-review-2026-11-26.md)。
- 新屋面命中全部 782 条射线。两套高程各有 361 个配对点，误差中位数分别由 1.0634 米降至 0.2904 米、由 1.1953 米降至 0.2949 米。核对四组同机位图和 56 个同批保留模型。桌面及手机端均通过六项碰撞检查，并沿 193 个点从 Knight Library 到达北侧接近点。损坏模型和错误锚点分别恢复旧楼和通用接近点。
- 台账现有 264 栋 L2、261 栋在用 L1 建筑外部、29 条历史映射和 15 组 L2 室外资产。格式检查、197 项单测、七项相关浏览器测试、生产构建、台账结构、393 个归档文件及 336 项查看器校验通过。本批保存在本地，尚未提交。

## 2026-11-26 - Alton Baker 凉亭及 Franklin 酒店侧翼（本地）

- 将 Alton Baker 公园 1 号、2 号凉亭和 Best Western New Oregon 的 Franklin 侧翼升为 L2。两座凉亭为开敞结构，恢复绿屋面、木构架和各十二张固定野餐桌。1 号凉亭新增场景 ID，2 号和酒店侧翼沿用原 ID。遮挡处的立面细节、木柱间距和桌椅位置使用近似值。[外部核对](docs/alton-franklin-exterior-review-2026-11-26.md)。
- 从默认场景停用 Millrace 南侧和 Villard 巷东侧两栋旧楼、碰撞及通用接近点。县航片显示两栋楼在 2017 年仍在，2021 年拍摄时原址已腾空。旧几何和 ID 保留用于历史核对和回退。
- 比较 1,623 个配对屋顶样点。2 号凉亭相对 2013–15 年高程的误差中位数由 1.1504 米升为 1.1958 米，其余五组配对中位数改善。核对十组同机位图、47 个同批保留模型、7,710 条路线边及桌面端和手机端的十三项碰撞。两种无效资源分别恢复四个旧候选和原接近点。
- 格式检查、197 项单测、九项相关浏览器测试、生产构建、台账结构、391 个归档文件及 334 项查看器校验通过。本地台账现有 263 栋 L2、262 栋在用 L1 建筑外部、29 条历史映射和 15 组 L2 室外资产。本批保存在本地，尚未提交。

## 2026-11-26 - 场景西边界建筑外部与巷侧拆分（本地）

- 将东 17 街旧合并候选拆为东 17 街 625–627 号及东 16 巷 630–632、634–640 号。按资料补建临街住宅的屋面和门廊、北侧巷楼的平屋面，以及东 19 街 631 号东侧楼体的砖立面、高窗和塔体。634–640 号的主要立面仍待核实，保留 L1。[西边界外部核对](docs/west-boundary-exterior-review-2026-11-26.md)。
- 比较 1,534 个屋顶配对样点和九组同机位图。东 19 街 631 号东缘每套高程各有 52 个样点落在新屋檐外，两期数据在这些位置差异明显。保留 105 个同批相邻模型。桌面和手机端均通过九项碰撞检查、去往 625–627 号门廊的 93 点路线，以及两种整包回退。重导出的上一批 Hilyard 资产逐字节一致。
- 本地台账现有 260 栋 L2、266 栋在用 L1 建筑外部、27 条历史映射及 15 组 L2 室外资产。格式检查、197 项单测、生产构建、台账结构、389 个归档文件及 332 项查看器校验通过。相关浏览器测试首轮通过 13 项。Lawrence 隔离用例改为核对实际的一栋建筑数量变化，定向复跑通过。本批保存在本地，尚未提交。

## 2026-11-26 - Parkside Place 与南侧三栋住宅外部升为 L2（本地）

- 沿用原 ID，重建 Hilyard 街 1448 号 Parkside Place、东 20 街 1131 号与东 21 街 1039 号和 1145 号。恢复 Parkside 连通屋面、阳台和退入式车库口，1131 号高低屋面及退入式下层，以及东 21 街两栋住宅的临街立面和凸窗。登记两处估算接近点。车库深度及遮挡处开口尺寸使用近似值。[四栋外部核对](docs/hilyard-south-exterior-review-2026-11-26.md)。
- 新屋面命中全部 2,829 条射线，其中 2,659 个点可作前后比较。Parkside 相对 2013–15 年数据的误差中位数由 0.83 米升为 0.88 米，相对 DOGAMI 的误差降至 0.12 米。核对 10 组视角和 160 个同批保留模型。桌面和手机均通过十项碰撞检查，沿 58 和 194 个点分别抵达 Parkside 与 1145 号。损坏模型和错误锚点分别恢复四栋旧外部及接近点。
- 格式检查、197 项单测、七项相关浏览器测试、生产构建、台账结构、387 个归档文件及 330 项查看器校验通过。本地台账现有 257 栋 L2、267 栋在用 L1 建筑外部、27 条历史映射及 15 组 L2 室外资产。本批保存在本地，尚未提交。

## 2026-11-26 - Alder 与 Harris 一带六栋建筑外部升为 L2（本地）

- 沿用原 ID，重建 Lorax Manner、Campbell Club、Woodside Manor、东 19 街 1065–1079 号和 746 号，以及东 18 街 750 号。补建 Lorax 塔楼、Campbell 门廊、Woodside 四处开口及公寓可辨认的屋面、立面和外楼梯。遮挡墙面及开口尺寸使用近似值。[六栋外部核对](docs/alder-harris-exterior-review-2026-11-26.md)。
- 比较 5,084 个屋顶配对样点并复查 12 组同机位图。六栋相对 DOGAMI 数据的误差中位数均下降。2013–15 数据在 1065–1079 号处显示偏东的屋脊，误差中位数由 0.71 米升为 1.15 米。核对 158 个同批保留模型、11 个碰撞点，以及桌面和手机端到 Campbell Club 的 47 点路线。损坏文件和错误源锚点分别恢复旧网格和入口接近点。
- 格式检查、197 项单测、七项相关浏览器测试、生产构建、台账结构、385 个归档文件与查看器哈希校验通过。本地台账现有 253 栋 L2、271 栋在用 L1 建筑外部、27 条历史映射和 15 组 L2 室外资产。本批保存在本地，尚未提交。

## 2026-11-26 - 东 19 街三栋建筑外部升为 L2（本地）

- 沿用原场景 ID，重建 Sigma Chi 会馆、1456 和 1458 号共用住宅，以及东 19 街 1355 号公寓的外部。恢复会馆庭院回廊和东侧雨篷、住宅门廊及公寓开敞停车层和有高差的西走廊。部分遮挡处的门窗、屋檐和入口尺寸使用近似值。[东 19 街外部核对](docs/east-nineteenth-exterior-review-2026-11-26.md)。
- 新屋面命中 2,824 条高程射线。2,716 个配对点构成的六项比较均改善。核对九组视角，保留同批 89 个相邻模型的几何。桌面与手机端均用四种查询选中三栋建筑，并沿 221 个路径点从 Knight Library 到达 Sigma Chi。模拟 GLB 损坏时，三栋旧模型及入口接近点一起恢复。
- 格式检查、197 项单测、七项相关浏览器测试、生产构建、台账结构、383 个归档文件和 326 项查看器校验通过。本地台账现有 247 栋 L2、277 栋在用 L1 建筑外部、27 条历史映射和 15 组 L2 室外资产。本批保存在本地，尚未提交。

## 2026-11-26 - 2300 Parkside Lane 外部升为 L2（本地）

- 沿用原场景 ID，恢复坡地住宅的浅坡屋面、抬高的高窗、开敞车棚、闭合木格栅门和坡下三层玻璃窗及露台。露台尺寸和楼层标高为近似值。关闭的院门未设场景入口标记。[Parkside 外部核对](docs/parkside-exterior-review-2026-11-26.md)。
- 新模型命中全部 438 条历史高程采样射线。三套配对误差中位数从 1.33–1.82 米降至 0.04–0.20 米。核对五组视角，同批 56 栋建筑的几何一致。桌面与手机预览均验证地址搜索、车棚和车道开敞、墙体和立柱碰撞及导出文件字节。模拟 GLB 损坏时，旧模型和通用入口接近点均恢复。
- 格式检查、197 项单测、七项相关浏览器测试、生产构建、台账结构、381 个归档文件和 324 项查看器校验通过。本地台账现有 244 栋 L2、280 栋在用 L1 建筑外部、27 条历史映射和 15 组 L2 室外资产。本批保存在本地，尚未提交。

## 2026-11-26 - Millrace 研究楼外部升为 L2（本地）

- 沿用原场景 ID，将 1800 和 1850 Millrace Drive 重建为同一栋可选建筑。恢复浅坡屋脊、高低翼、成组设备、带状窗和北侧入口接近点。遮挡墙面的开窗和设备尺寸使用近似值。[Millrace 外部核对](docs/millrace-research-exterior-review-2026-11-26.md)。
- 新模型命中全部 9,936 条历史高程采样射线。三套配对误差中位数从 1.20–1.31 米降至 0.02–0.06 米。复查四组浏览器视角，八个同批相邻模型的三角面索引与属性一致。桌面及手机端加载的文件与导出一致，均可搜索两个门牌并沿 26 个路径点抵达北侧。损坏模型文件后，旧建筑回退且仍可选择。
- 格式检查、197 项单测、四项相关浏览器测试、生产构建、台账结构、379 个归档文件和 322 项查看器校验通过。本地台账现有 243 栋 L2、281 栋在用 L1 建筑外部、27 条历史映射和 15 组 L2 室外资产。本批保存在本地，尚未提交。

## 2026-11-26 - 西侧校园及河滨四栋建筑外部升为 L2（本地）

- Phi Kappa Psi 会馆、东 8 街 642 号、1414 Alder／790 E 14th 和 Eugene 蒸汽厂沿用原场景 ID，并重做四栋外部。恢复会馆南侧三拱、商铺退入式木饰面入口、公寓架空停车区与外楼梯，以及蒸汽厂格栅高窗和分层屋顶。[四栋外部核对](docs/northwest-infill-exterior-review-2026-11-26.md)。
- 8,625 个样本均命中对应新屋面。7,710 个配对样本中，四栋在三套历史表面上的误差中位数均下降。核对七组同机位视图，隔离检查确认三组原批次的 92 个其他成员的三角面和属性一致。场景有 524 栋可选建筑和 605 个入口接近点。桌面和手机端载入的字节与导出一致，均得到一条 68 点路线到会馆南侧。
- 格式检查、197 项单测、七项相关浏览器测试、生产构建、台账结构、377 个归档文件和 320 项查看器校验通过。台账有 242 栋 L2、282 栋在用 L1 建筑外部及 15 组 L2 室外资产。本批保存在本地，尚未提交。

## 2026-11-26 - 室外固定人物升为 L2（本地）

- PERSON:dan-carrere 升为 L2。重做风格化头部、弧形帽檐、渐收胡须、格纹衬衫、领口和门襟。沿原有 12 米路线、每秒 0.7 米步速按实际移动距离放置支撑脚。角色职务、脚本对白和资料卡沿用原设计。[固定人物核对](docs/fixed-person-dan-carrere.md#l2-appearance-and-walking-review)。
- 场景中的 97 个路线碰撞采样点均通过核对。在平地步行试验中，两只鞋的支撑期平均滑移从每秒 0.694–0.708 米降至 0.0006–0.0042 米。三视图每个人物均为七次绘制。两次 GLB 导出与归档一致，保留七个网格、Idle 动作和生成的布料纹理。桌面和手机端生产预览验证了卡片边界、停步和校方资料链接。
- 格式检查、197 项单测、十项相关浏览器测试、生产构建、台账结构、375 个归档文件和 318 项查看器校验通过。15 组室外资产和 238 栋建筑外部已达本地 L2，另有 286 栋在用建筑外部仍为 L1。本批保存在本地，尚未提交。

## 2026-11-26 - 校园活动升为 L2（本地）

- LIFE-01 升为 L2。普通步行者按实际移动距离放置支撑脚。新松鼠用九个关节带动四爪、尾巴、躯干和头部，具备跳跃、停歇和攀爬姿态。按可见铺装和草坪重配纪念广场西侧步道和八段草地路径。[校园活动核对](docs/campus-life-l2-2026-11-26.md)。
- 对铺装和草坪网格采样 1,075 处，均命中对应地表。两种学生体型以每秒 1.4 米直行时，支撑脚平均滑移从每秒 1.31–1.39 米降至 0.001–0.027 米。松鼠仍为单网格，两次导出、安装、构建和实际提供的 GLB 一致。桌面和手机验证活动及各档密度。资产失效时回退对应的旧松鼠或旧路径。
- 格式检查、197 项单测、七项相关浏览器测试、生产构建、台账结构、374 个归档文件和 317 项查看器校验通过。桌面关闭活动后为 211 次绘制，两版松鼠一致，两项现有绘制预算测试仍失败。台账有 238 栋 L2、286 栋在用 L1、14 组 L2 室外资产和 1 组 L1。本批保存在本地，尚未提交。

## 2026-11-26 - 校园草坪、铺装、道路和步道升为 L2（本地）

- ENV-05 升为 L2。依据校方调查和 2024 年航片恢复纪念广场的 X 形、环形步道与草坪，给既有树干留出六处树池，并替换原先穿过草坪的直线导航。重建覆盖 139 条在用记录的两组道路和步道网格，其中 96 条至少一段匹配市政铺面宽度与材质。[铺装与道路核对](docs/paving-corridors-l2-2026-11-26.md)。
- 在已匹配的铺面带内，两版 GLB 与市政参考的重叠度由 0.7271 升至 0.8091。七组同机位绘制次数一致。桌面和手机端生产预览的文件与两次导出一致，Condon Hall 至 Knight Library 均得到 32 点路线。资产失效时回退旧铺装和路线。
- 格式检查、197 项单测、十项相关浏览器测试、生产构建、台账结构、373 个归档文件和 313 项查看器校验通过。台账有 238 栋 L2、286 栋在用 L1、13 组 L2 室外资产和 2 组 L1。本批保存在本地，尚未提交。

## 2026-11-26 - 地形与地表覆盖升为 L2（本地）

- ENV-04 升为 L2，覆盖 2 公里见方范围。地表采用 2023 年与 2014–2015 年裸地高程，并保留既有场地的接地标高，以 NAIP 航片估计地表材质。水域着色采用九个 USGS 测绘多边形。减轻地表雾化后，概览可辨认河道。[地表核对](docs/landcover-l2-2026-11-26.md)。
- 更新 62,339 个高程点。可调整且有 2023 年数据覆盖的格点，高差绝对值中位数由 0.4181 米降至 0.0662 米。7,705 条路线边和 608 段入口接近线上的 112,524 个采样点高程一致。七组同机位绘制次数和三角面数一致。桌面和手机生产预览的文件与两次导出一致。新资产失效时回退旧地表和高程。
- 格式检查、197 项单测、九项相关浏览器测试、生产构建、台账结构、371 个归档文件和 310 项查看器校验通过。台账有 238 栋 L2、286 栋在用 L1、12 组 L2 室外资产和 3 组 L1。本批保存在本地，尚未提交。

## 2026-11-26 - 灌木、林下植物及种植床升为 L2（本地）

- ENV-03 升为 L2。依据航片把 Knight Library 的连续灌木带和 Johnson Hall 的整圈灌木重排为三处种植床，留出中央步道。默认场景有 75 株重建灌木、五组重建蕨类和三组既有详细蕨类。种植床和床内灌木按现有地形、草坪和铺装定高。[林下植物核对](docs/understory-l2-2026-11-26.md)。
- 核对 12,000 个床面采样点、235 个附近表面三角面、13 个新灌木锚点、7,705 条路线边和 608 段入口接近线。新植物三角面与抽取的表面无相交。六组同机位保持原绘制次数。桌面和手机生产预览载入的文件与暂存和安装文件一致。新包校验失败时回退旧植被。
- 格式检查、197 项单测、九项相关浏览器测试、生产构建、台账结构、370 个归档文件和 307 项查看器校验通过。台账有 238 栋 L2、286 栋在用 L1、11 组 L2 室外资产和 4 组 L1。本批保存在本地，尚未提交。

## 2026-11-26 - 背景乔木升为 L2（本地）

- ENV-02 升为 L2。重建默认显示的 269 株背景乔木，采用四种树冠、分叉树干和单一绘制批次。沿用现有场地遮罩及四处场地高程偏移，保留 12 株登记场地树。收窄四处紧贴建筑的枝冠，Flock13 屋面内的旧树由场地包撤下。[背景乔木核对](docs/context-trees-l2-2026-11-26.md)。
- 对照场景三角面消除四处原有穿插。六组同机位保持原绘制次数，背景树批次从 21,520 个三角面增至 38,736 个。桌面和手机生产预览均载入校验通过的资产。新文件失效时回退到沿用场地遮罩的原树层。
- 格式检查、197 项单测、九项相关浏览器测试、生产构建、台账结构、368 个归档文件和 304 项查看器校验通过。台账有 238 栋 L2、286 栋在用 L1、10 组 L2 室外资产和 5 组 L1。本批保存在本地，尚未提交。

## 2026-11-26 - 试点乔木升为 L2（本地）

- ENV-01 升为 L2。按当前场景地面锚点重建 273 株乔木的树干、分枝和树冠，采用六种建模形态。11 株登记树沿用已配准的位置。七处枝冠朝建筑的一侧收窄，Gerlinger Annex 一株推断树干向北移两米。[试点乔木核对](docs/pilot-trees-l2-2026-11-26.md)。
- 用 273 株树和附近 18 个现行建筑网格部件作表面筛查，七处原有树木穿插均已消除。六组同机位各减少两次绘制。桌面和手机生产预览均加载两个新批次，暂存、安装、构建和服务文件的哈希一致。定位配方或新 GLB 失效时回退旧树层。
- 格式检查、197 项单测、六项相关浏览器测试、生产构建、台账结构、366 个归档文件和 301 项查看器校验通过。台账现有 238 栋 L2、286 栋在用 L1、9 组 L2 室外资产及 6 组 L1 室外资产。本批保存在本地，尚未提交。

## 2026-11-26 - Fairmount 东南坡地六栋住宅外部升为 L2（本地）

- 沿用原 ID 重建 281、365、366 Sunset，2275、2281 Rose 和 2293 Birch。六栋各有独立屋面和临街特征，包括 281 Sunset 的玻璃山墙、365 Sunset 的太阳能板、366 Sunset 的西侧阳台及 2281 Rose 的三扇老虎窗。已设三处估计接近点。[外部核对](docs/southeast-fairmount-exterior-review-2026-11-26.md)。
- 核对八组同机位画面、4,083 个历史屋面采样、94 个保留的同批模型和 7,710 条路线边。六栋在三套高程中的屋面高差中位数均下降。桌面与手机生产预览通过六项门牌搜索、九处碰撞探针和从 968 Alder 到 2281 Rose 的 365 点路线。源锚点失效时回退六栋旧模型。
- 格式检查、197 项单测、六项相关浏览器测试、生产构建、台账结构、364 个归档哈希和 298 项查看器校验通过。本地场景有 524 栋可选建筑和 288 栋批次建筑。台账有 238 栋 L2、286 栋在用 L1、27 条历史记录、8 组 L2 室外资产及 7 组 L1 室外资产。本批保存在本地，尚未提交。

## 2026-11-26 - 试点台阶、露台及抬高花坛升为 L2（本地）

- ENV-06 升为 L2。重建 Johnson Hall 和 Knight Library 的北入口台阶与六段栏杆，独立补建 EMU 西北侧圆形剧场，并细化 Oregon Hall 南侧抬高花坛。标高按当前场景拟合，EMU 保留代表性家具。[硬质景观核对](docs/pilot-hardscape-l2-2026-11-26.md)。
- 五组同机位画面通过核对，按源索引移除 576 个旧三角面并保留其余索引及顶点属性。验证 37 处承托点、六段栏杆碰撞、从正面上台阶、从高侧接近时阻挡及末个源锚点失效时回退。六段栏杆避开绑定路线源文件中的 7,705 条边。
- 格式检查、197 项单测、13 项硬质景观和相邻场地浏览器测试、生产构建、台账结构、362 个归档哈希和 296 项查看器校验通过。Knight Library 两处入口交互区域与各自平台齐平，西门点击与东门键盘进入均通过。桌面和手机生产预览加载同一资产。本地台账有 232 栋 L2、8 组 L2 室外资产，仍有 292 栋在用 L1 和 7 组 L1。本批保存在本地，尚未提交。

## 2026-11-26 - Fairmount 六栋住宅与 Kincaid 周边两栋会馆升为 L2（本地）

- 沿用原场景 ID 重建 1517、1671、1680 Walnut，1879、1931 Moss，1991 E 19th，以及 Pi Beta Phi 和 Alpha Chi Omega 会馆。恢复各自屋面、主要立面和六处估计接近点。两栋入口被遮挡的住宅保留空入口列表。[外部核对](docs/fairmount-kincaid-exterior-review-2026-11-26.md)。
- 核查九组画面对照、5,396 个屋面采样、7,710 条路线边及 140 个同批模型的保留几何。1931 Moss 最早一组高程中位误差上升 0.045 米，另外两组下降。桌面和手机生产预览均通过八个搜索、14 处碰撞探针和通往 Pi Beta Phi 的 159 点路线。源锚点失效时回退八栋旧模型。
- 格式检查、197 项单测、六项相关浏览器测试、生产构建、360 个归档哈希及 293 项查看器校验通过。本地台账有 232 栋 L2、292 栋在用 L1 和 27 条历史记录，默认场景有 524 栋可选建筑和 294 栋批次建筑。本批保存在本地，尚未提交。

## 2026-11-26 - Alder 与 E 13th 四栋外部及施工场地升为 L2（本地）

- 将旧合并模型拆为四栋独立外部。Flock13 沿用原 ID，街角商铺、Gopuran 和 The Duck Store 采用各自 ID。1261 Alder 旧住宅退出默认场景，原址按市政 9 月资料重建 Chapter Alder 工地。框架、围栏和入口尺度含估计值。[街区与施工场地核对](docs/alder-thirteenth-exterior-review-2026-11-26.md)。
- 核查五组对照画面、40 个批次邻居的保留属性及索引、工地围挡和 7,710 条路线边。桌面和手机生产预览均通过四个搜索、四处可步行接近点、11 处碰撞探针和通往 Flock13 的 108 点路线。源锚点失效时回退到旧模型与通行状态。
- 格式检查、197 项单测、九项相关浏览器测试、生产构建、358 个归档文件及 291 项查看器校验通过。本地台账有 224 栋 L2、300 栋在用 L1、27 条历史记录、7 组 L2 与 8 组 L1 室外资产。默认场景有 524 栋可选建筑与 302 栋批次建筑。本批保存在本地，尚未提交。

## 2026-11-26 - The Rive Eugene 外部升为 L2（本地）

- 700 E Broadway 沿用原场景 ID，重建为现有 12 层公寓。根据市政审批地块和有日期的航片配准约 2,540 平方米的轮廓，补齐临街裙楼、Hilyard 内凹门厅、露台和屋顶泳池。屋面高度、被遮挡的立面和接近点含估计值。[外部核对](docs/rive-eugene-exterior-review-2026-11-26.md)。
- 核查五组画面对照、37 个同批模型的保留几何及 7,710 条路线边的净空。桌面和手机生产预览均通过搜索、八处碰撞探针和至 Hilyard 接近点的路线。源锚点失效时回退旧 Broadway 模型。重复导出与安装的两个文件逐字节一致。
- 格式检查、197 项单测、六项相关浏览器测试、生产构建、356 个归档文件及 289 项查看器校验通过。本地台账为 220 栋 L2、302 栋在用 L1 和 26 条历史记录。默认场景有 522 栋可选建筑、304 栋批次建筑和两项独立屋面细化。本批保存在本地，尚未提交。

## 2026-11-26 - Millrace、Fairmount 与 Walnut 巷四栋外部升为 L2（本地）

- 重建 1000 Alder 的 Alpha Tau Omega 会馆、1956 E 15th、1871 E 19th 及 Walnut 巷车库，补齐独立屋面、主要立面和三处估计接近点。车库使用地点描述名称，入口列表留空。会馆东南翼占据底图误连的一条尽端路段，场景路线绕开该段。[外部核对](docs/millrace-fairmount-exterior-review-2026-11-26.md)。
- 核查七组画面对照、3,705 个屋面采样、7,709 条保留路线边及 112 个相邻批次成员的保留几何。桌面和手机生产预览通过四个搜索、11 处碰撞探针及从 968 Alder 到会馆东入口的 33 点路线。1871 E 19th 在 DOGAMI 的中位误差由 0.419 米升至 0.523 米，两组 NOAA 误差均下降。源锚点失效时回退四栋旧外观。
- 格式检查、197 项单测、八项相关浏览器测试、生产构建、354 个归档文件及 287 项查看器校验通过。本地台账为 219 栋 L2、303 栋在用 L1 和 26 条历史记录。默认场景有 522 栋建筑和 305 栋批次建筑。本批尚未提交或部署。

## 2026-11-26 - 试点家具升为 L2（本地）

- 重建九张 1.524 米木条长椅和十一盏深绿纵肋橡果灯，在 Tykeson 西南侧建模铺装放置自制三环车架。十一处旧锚点因地面坡度、建筑重叠或通行净空重新选位，实际安装点仍待实地核实。[试点家具核对](docs/pilot-furnishings-l2-2026-11-26.md)。
- 核查 97 个落地采样点、7,710 条路线边和四组 WebGL 对照画面。家具沿用三组渲染批次，四个机位的绘制调用数相同。桌面和手机生产预览加载了 21 个碰撞范围。替换文件损坏时回退旧模型和四项补丁，不启用新碰撞。
- 格式、197 项单测、六项相关浏览器检查、生产构建、352 个归档哈希及 285 个查看器哈希通过。既有空场景检查要求低于 180 次。相同起点机位在替换前后均测得 203 次。PROP-01 升级后，本地有 6 组 L2、8 组 L1 室外资产，以及 215 栋 L2 和 307 栋在用 L1 建筑。本批未提交或部署。

## 2026-11-26 - Marlatt Apartments 与河滨设备楼外部升为 L2（本地）

- 重建 Marlatt Apartments 的三栋楼，恢复两侧单层住宅、后方两层楼、外梯和庭院步道。777 Annie Mims Lane 的河滨设备楼恢复砌块墙、金属屋顶和闭合卷帘门。设备楼可以搜索，场景入口明确留空。
- 核对六组对照图、2,235 个屋面命中点、7,710 条路线边及两个源批次保留的 54 个 ID。四栋在最早高程中的中位偏差增加，在 DOGAMI 中下降。现有 2017 高程在 Marlatt 缺测。桌面和手机通过四个搜索、三处模型接近点、九处碰撞及无设备楼入口标记检查。末个源锚点损坏时恢复四栋旧网格及两处旧屋面处理。
- 格式、197 项单测、七项浏览器检查、生产构建、351 个归档哈希和 284 个查看器哈希通过。台账共有 215 栋 L2、307 栋在用 L1、26 条历史映射，另有 5 组 L2 和 9 组 L1 室外资产。默认场景有 522 栋可选建筑、309 栋批次建筑及 2 处独立背景屋面处理。本批在本地，尚未提交。[Marlatt 与河滨核对](docs/western-exterior-review-2026-11-26.md)。

## 2026-11-26 - UO East Station 三栋建筑外部升为 L2（本地）

- 按校方 B0187L–B0189L 及市政轮廓登记主楼与两栋附楼，均沿用场景 ID。恢复主楼深色立缝四坡屋顶和南侧门廊、A 附楼南侧窄窗带，以及 B 附楼的斜向双坡顶与通风帽。遮挡开窗及两栋附楼的场景接近点含估算。
- 核对五组对照渲染、3,525 个历史屋面命中点、7,710 条路线边和同批次 40 栋的保留索引及顶点属性。主楼在 2017 和 DOGAMI 高程中的中位偏差下降，在最早一套高程中上升 0.094 米。桌面与手机生产预览通过三个搜索、三处可通行接近点和八处碰撞探测。第三个源锚点损坏时恢复三个原模型。
- 格式、197 项单测、四项浏览器检查、生产构建、349 个归档资产哈希和 282 个查看器哈希通过。本地台账共有 211 栋 L2、311 栋在用 L1、26 条历史映射，另有 5 组 L2 和 9 组 L1 室外资产。默认预览有 522 栋可选建筑及 313 栋批次建筑。本批在本地，尚未提交。[东站外部核对](docs/east-station-exterior-review-2026-11-26.md)。

## 2026-11-26 - Bushnell 东庭院建筑外部升为 L2（本地）

- 重建相连的 Kellenberger 图书馆、Lottie Price 音乐楼与 Ross Evans 礼拜堂。保留各自的屋面、砖墙和灰泥立面，并恢复带钟面的共用西入口。Burke-Griffeth 宿舍恢复西侧餐厅及错层屋面。两个场景 ID 均沿用原 ID。遮挡开窗及门槛标高含估算。
- 核对五组渲染、8,514 个屋面命中点、7,710 条路线边及两个源批次保留的索引和顶点属性。桌面和手机生产预览验证四个名称搜索、两处可通行接近点和十处碰撞。第二个源锚点损坏时恢复两个旧模型。格式、197 项单测、四项浏览器检查、生产构建、347 个开放资产哈希和 280 个查看器哈希通过。
- 本地台账共有 208 栋 L2、314 栋在用 L1、26 条历史映射，另有 5 组 L2 和 9 组 L1 室外资产。默认场景有 522 栋可选建筑、316 栋批次建筑和 4 处背景屋面处理。本批在本地，尚未提交。[Bushnell 东庭院核对](docs/bushnell-east-exterior-review-2026-11-26.md)。

## 2026-11-26 - Goodrich Hall 与两栋 Alder 街建筑外部升为 L2（本地）

- Goodrich Hall 沿用原场景 ID，恢复石砌立面和 2025 年完工的四钟钟楼。补齐原场景遗漏的 1125 Alder 校方设施维护楼，并用原 ID 恢复 1145 Alder 的砖墙与烟囱。钟楼尺寸、遮挡侧立面和 1145 号南侧模拟接近点含估算。
- 核对五组对照渲染、2,331 个屋面命中点、7,710 条路线边及 36 个同批次建筑保留的顶点属性。桌面与手机生产预览验证三个搜索、三个可通行的估计接近点和八处碰撞探测。第二个源锚点损坏时恢复两栋旧候选并撤下新增模型。格式、197 项单测、六项针对性浏览器检查、生产构建、345 个归档哈希和 278 个查看器哈希通过。
- 本地台账有 206 栋 L2、316 栋在用 L1、26 条历史映射。室外资产另有 5 组 L2 和 9 组 L1。默认场景有 522 栋可选建筑、318 栋批次建筑和 4 处独立背景屋面处理。本批在本地，尚未提交。[外部核对](docs/goodrich-quad-exterior-review-2026-11-26.md)。

## 2026-11-26 - Alder Suites 与两栋 Bushnell 建筑外部升为 L2（本地）

- 补齐原场景缺失的 950 Alder Suites，独立登记石饰临街面、阳台、四坡屋面和架空停车层。Morse Center 与 Pomajevich Hall 沿用原 ID，按市政轮廓重建屋面和沿街入口。遮挡立面与门槛仍有估算。
- 核对六组对照渲染、10,441 个屋面命中点、7,710 条路线边及原批次保留的全部索引和顶点属性。桌面和手机生产预览验证三个搜索、三个可通行的估计接近点和八处碰撞探测。第二个源锚点损坏时恢复两栋旧候选并撤下新增模型。格式、197 项单测、六项针对性浏览器检查、生产构建、343 个归档哈希和 276 个查看器哈希通过。
- 本地台账有 203 栋 L2、318 栋在用 L1、26 条历史映射，室外资产另有 5 组 L2 和 9 组 L1。默认场景有 521 栋可选建筑、320 栋批次建筑和 4 处独立背景屋面处理。本批在本地，尚未提交。[外部核对](docs/alder-bushnell-exterior-review-2026-11-26.md)。

## 2026-11-26 - Eugene 日间天空与云层升为 L2（本地）

- 重建 ENV-07，采用随方位渐变的天穹、12 组低层积云和 6 组较高薄云。天空继续跟随相机，关闭减弱动态后从冻结的位置继续漂移。两个可见网格和顶点色已归档为一个独立 GLB。
- 三个同机位的绘制调用数保持一致，各减少 264 个三角面。默认总览新旧均为 202 次绘制调用，仍高于原有的 180 次门槛。桌面与手机生产预览验证卡通和 PBR 两种模式。格式、197 项单测、其余四项针对性浏览器检查、生产构建、天空导出字节一致性、341 个开放资产哈希和 274 个查看器哈希通过。
- 本地台账有 200 栋 L2、320 栋在用 L1、5 组 L2 室外资产和 9 组 L1 室外资产。云形和色彩是日间晴好天气的制作设定。本批在本地，尚未提交。[天空与云层核对](docs/eugene-sky-l2-2026-11-26.md)。

## 2026-11-26 - 通用入口门组升为 L2（本地）

- 将 PROP-04 重建为金色门框和绿色双扇门，增加内嵌窗面、门楣、门槛、前拉手和后推杆。323 处通用标识共用两组实例化网格。611 条入口记录与上一版一致，建筑自带门沿用其原有模型。
- 核对门体正反几何、GLB 一致性、门缝点选、墙面遮挡及桌面和手机进出。同一第一人称机位维持 49 次绘制调用，增加 73,644 个三角面。格式、195 项单测、六项针对性浏览器测试、生产构建、340 个归档哈希和 272 个查看器哈希通过。
- 本地台账仍有 200 栋 L2 建筑和 320 栋在用 L1 建筑。室外资产组有 4 组 L2 和 10 组 L1。通用标识的实物位置和无障碍情况待逐处核实。本批在本地，尚未提交。[入口门组核对](docs/entrance-portal-l2-2026-11-26.md)。

## 2026-11-26 - Walnut、Alder 和 Broadway 三处外部升为 L2（本地）

- 登记 1401 Walnut 的校方交通服务办公室、968 Alder 公寓及 755 E Broadway 的原 Motel 66 入口。重建 Walnut 四坡顶和分格窗、Alder 巷侧砖墙与竖板，以及 Broadway 雨棚和开敞车道。Motel 66 按 2024 年 7 月影像复原，后续现状仍待核。Alder 遮挡立面需补证。
- 完成四组对照渲染、2,655 个新屋面命中点和 7,710 条路线边的核对。保留三个源批次其余网格。九组同点位的历史屋面误差中位数均下降。桌面与手机生产预览通过三个搜索、三个可通行的估计接近点和八处碰撞探测。第三个源锚点损坏时恢复三个旧模型。格式、195 项单测、七项针对性浏览器测试、生产构建、339 个归档哈希和 272 个查看器哈希通过。
- 本地台账有 200 栋 L2、320 栋在用 L1、26 条历史映射，室外资产另有 3 组 L2 和 11 组 L1。默认场景有 520 栋可选建筑、322 栋批次建筑和 4 处单独背景屋面处理。本批在本地，尚未提交。[外部核对](docs/walnut-alder-broadway-exterior-review-2026-11-26.md)。

## 2026-11-26 - E 15th 临街楼与巷侧楼外部升为 L2（本地）

- 重建临街楼并补齐原场景缺失的巷侧楼，分别登记为独立外部。临街楼有两片向中间抬高的屋面、带格栅的楼梯间和退台停车位。巷侧楼有双山墙和开敞木楼梯。实物 750 门牌和市政单元点的落位有冲突，两栋先按位置命名。部分屋面细部、楼梯和门槛为估算。
- 核对四组对照渲染、1,019 个屋面格点、7,710 条路线边及源批次其余 51 栋。桌面和手机通过两个搜索、两个可通行的估计接近点和九处碰撞验证。源锚点损坏时恢复旧临街楼。格式、195 项单测、六项针对性浏览器测试、生产构建、337 个归档哈希和 270 个查看器哈希通过。
- 台账现有 197 栋 L2、323 栋在用 L1、26 条历史映射；室外资产另有 3 组 L2 和 11 组 L1。默认查看器有 520 栋可选建筑、325 栋批次建筑及 6 处单独背景屋面处理。本批在本地，尚未提交。[外部核对](docs/e-fifteenth-pair-exterior-review-2026-11-26.md)。

## 2026-11-26 - Hilyard 957、971 和 975 三栋独立外部升为 L2（本地）

- 按市政轮廓拆分原 957/971 合并网格，并重建 975。957 沿用原 ID，并恢复两层绿色外走廊。971 使用独立 ID，补齐砖立面与短四坡顶。975 沿用原 ID，补齐浅棕立面、外走廊和北侧接近点。走廊尺寸、部分开口与门槛为估算。
- 修订网格覆盖三个历史表面上全部 1,783 个可用屋面样点。975 在最早数据中的误差中位数由 0.13 米增至 0.29 米，在另外两套数据均下降。四组对照渲染、7,710 条路线边、195 项单测、六项针对性浏览器测试、生产构建、335 个归档哈希和 268 个查看器哈希通过。桌面和手机生产预览验证了搜索、三个可通行的估计接近点及院间空隙。第二个源锚点损坏时恢复两个旧候选及 975 原屋顶处理。
- 台账现有 195 栋 L2、324 栋在用 L1、26 条历史映射、3 组 L2 室外资产与 11 组 L1 室外资产。默认场景有 519 栋可选建筑、326 栋批次建筑及 6 处单独背景屋面处理。本批在本地，尚未提交。[外部核对](docs/hilyard-central-exterior-review-2026-11-26.md)。

## 2026-11-26 - Hilyard 与 15th 三栋外部拆分升为 L2（本地）

- 按三条市政轮廓拆开原合并候选，1515 Hilyard 沿用原 ID，740 E 15th 的 Treetop Apartments 和 1547–1549 Hilyard 复式住宅各用独立 ID。依据街景重建独立平屋面和坡顶、深色公寓檐口、Treetop 的开敞停车棚，以及复式住宅的双门、阳台和竖向木外墙。部分尺寸与门槛为估算。
- 核验五组对照渲染、两套历史高程的 1,543 个屋面格点、7,710 条路线边及源批次其余 51 栋。桌面和手机生产预览验证了三栋分别搜索、四处可通行的估计接近点和七处碰撞采样。锚点损坏时恢复旧合并模型。格式、195 项单测、八项针对性浏览器测试、生产构建、333 个归档哈希和 266 个查看器哈希通过。
- 台账现有 192 栋 L2、326 栋在用 L1、26 条历史记录、3 组 L2 室外资产与 11 组 L1 室外资产。默认场景有 518 栋可选建筑、328 栋批次建筑和 7 处单独处理的背景屋顶。本批在本地，尚未提交。[外部核对](docs/hilyard-fifteenth-exterior-review-2026-11-26.md)。

## 2026-11-26 - Zebrafish 资源中心外部升为 L2（本地）

- 保留 B0101 的场景 ID，重建已竣工的西侧扩建，区分混凝土砌块及深色金属外墙，补齐步道和保留的东侧交叉坡顶。更新后的保留屋面在三套历史高程中误差均下降。扩建屋面标高、部分开口、南侧雨篷和门槛为估算。
- 四组对照渲染、7,710 条路线边、195 项单测、六项针对性浏览器测试、生产构建、331 个归档文件和 264 个查看器哈希通过。桌面和手机生产预览验证了搜索、三处实体碰撞、两处外部通行和估算的南侧接近点。源锚点损坏时恢复旧批次建筑。
- 台账现有 189 栋 L2 建筑、327 栋在用 L1 建筑、3 组 L2 室外资产、11 组 L1 室外资产及 26 条历史映射。本地场景有 516 栋可选建筑、329 栋批次建筑与 7 处单独背景屋面处理。模型仍在本地，尚未提交。[外部模型核对](docs/zirc-exterior-review-2026-11-26.md)。

## 2026-11-26 - 973 Hilyard 独立建筑外部升为 L2（本地）

- 为原场景漏掉的 Hilyard Apartments 973 号楼新增砖立面、蓝色西门雨篷和高低坡顶。市政轮廓 170822 与五处门牌点表明 973 与 975、以及合并的 957/971 候选分别对应不同楼体。2017 年屋面比较覆盖 163 个格点，绝对误差中位数为 0.138 米。入口尺寸、部分窗格与门槛仍为近似。
- 桌面和手机生产预览验证独立搜索、碰撞、无效 ID 回退，以及从 Bushnell 到西侧接近点的 40 点路线。既有路线图在 978 号附近有断段。默认场景有 516 栋可选建筑、330 栋批次建筑及 7 处单独屋面处理。台账现有 188 栋 L2 建筑、328 栋在用 L1 建筑、3 组 L2 室外资产与 11 组 L1 室外资产。
- 格式、195 项单测、最后四项针对性浏览器测试、生产构建、329 个归档文件及 262 个查看器哈希通过。三组对照渲染和 7,710 条路线边检查通过。本批在本地，尚未提交。[973 Hilyard 核对](docs/hilyard-apartments-exterior-review-2026-11-26.md)。

## 2026-11-26 - 自行车、滑板车及骑行者升为 L2（本地）

- 将 PROP-03 提升至 L2。按代表尺寸重建通勤自行车和电动滑板车，校正轮胎触地、车架比例、握把和脚踏接触。骑行碰撞包络随车型尺寸和角色身高计算，每个骑行组合仍使用单网格。
- 八组对照渲染、195 项 JavaScript 单测、四项针对性浏览器测试、生产构建、桌面与手机活动验证、台账和查看器哈希均通过。六种导出网格的位置、法线和颜色与运行模型一致，四种汽车的属性数组与前次导出相同。台账现有 187 栋 L2 建筑、328 栋在用 L1 建筑、3 组 L2 室外资产及 11 组 L1 室外资产。骑行姿势为静态，地面接触随场景路径高度。本批在本地，尚未提交。[骑行道具核对](docs/cycle-props-l2-2026-11-26.md)。

## 2026-11-26 - 旧 Sacred Heart 医院地块及施工快照（本地）

- 用 The Mark Eugene 一期施工快照替换已拆旧医院和四条落在草地、停车区或路径上的候选。北地块采用推断的临时地表，南地块新增首层木框架、临时围栏、塔吊和保护步道。施工场地按 ENV-08 记为 L2。场地依据 10 月 17 日照片，路侧封闭依据 11 月 23 日至 27 日市政通告。
- 配准的 2024 年航片显示一条候选与医院屋面重合 3,977.13 平方米。五个历史 ID 保留。省略 5,474 个原批次三角形，保留 33 个同批邻居的原网格数组。四处封闭区用于人物碰撞和导航，描述文件无效时恢复旧网格及通行范围。
- 桌面和手机生产预览验证了 515 个可选建筑、三处周边入口、九个碰撞样点和 51 点绕行路线。7,710 条路线边均避开封闭区加 0.5 米缓冲。格式、195 项单测、六项针对性浏览器测试、生产构建、327 个归档文件和 259 个查看器哈希通过。台账现有 187 栋 L2 建筑、328 栋在用 L1 建筑、26 条历史记录、2 组 L2 室外资产及 12 组 L1 室外资产。本批在本地，尚未提交。[场地模型及证据](docs/former-hospital-site-review-2026-11-26.md)。

## 2026-11-26 - 大学区诊所、南停车楼及北办公楼升为 L2（本地）

- 将两条合并的旧网格记录拆成三栋可单独选中的外部。诊所恢复蓝色窗带、浅色柱和内凹入口。南停车楼恢复开敞车层、屋面标线与诊所连接。北办公楼采用独立外形、横向窗带和分段设备屋面。
- 用三套历史高程检查共有样点。南停车楼在 2,910 个 2017 年共有样点上的误差中位数由 12.170 米降至 0.046 米。停车楼西侧底座与连接段仍为近似。检查 7,710 条路线边，并确认省略 2,226 个原三角形后同批剩余网格数组保持一致。
- 桌面和手机生产预览各验证三个可搜索名称、三处可走接近点、四个通行样点和六个阻挡样点。来源锚点无效时恢复两条旧候选。格式、195 项 JavaScript 测试、12 项针对性浏览器检查、生产构建、325 个归档文件和 257 个查看器哈希均通过。台账现有 187 栋 L2 建筑、333 栋在用 L1 建筑、1 组 L2 室外资产和 12 组 L1 室外资产。本批未提交或部署。 [诊所、停车楼及办公楼核对](docs/university-district-clinic-review-2026-11-26.md)。

## 2026-11-25 - 大学区三栋建筑外部升为 L2（本地）

- 启用 Bushnell University 东 11 街 770 号、东 12 街 633 号和东 13 街 666 号停车楼的新外部。恢复通往 722 号的保留连桥、东侧低翼凹口、633 号西侧坡面与 666 号车层和沿街商铺，三栋沿用原场景 ID。633 号超出源地形的部分用估算标高和底座。
- 三套历史高程的共有屋面样点上，三栋误差中位数均下降。检查 7,710 条路线边、1,506 个替换三角形及 83 个邻近批次成员的原有数组。桌面和手机生产预览各验证四个名称、四处接近点、四个可通行样点和七个阻挡样点。大学区模型或前置模型加载失败时，相关原批次成员会恢复。
- 格式、195 项 JavaScript 测试、11 项针对性浏览器检查、生产构建、323 个归档文件和 255 个查看器哈希均通过。台账已有 184 栋 L2 建筑、335 栋在用 L1 建筑、1 组 L2 室外资产和 12 组 L1 室外资产。本地未提交、推送或部署。 [大学区核对](docs/university-district-exterior-review-2026-11-25.md)。

## 2026-11-25 - 校园加载进度条与 L2 车辆道具

- 增加可供辅助技术识别的校园加载进度条，随元数据、场地包、场景初始化推进，首个 WebGL 帧完成后收起。启动失败时显示重试面板。桌面和手机使用同一进度条。
- PROP-02 经复核升为 L2。四种通用车身按公开尺寸细化比例、轮廓和轮胎触地点，碰撞随模型缩放，并重新导出六种交通道具。20 个预设泊位通过外形核对。台账含 181 栋 L2 建筑、338 栋在用 L1 建筑、1 组 L2 室外资产、12 组 L1 室外资产和 21 条历史映射。[车辆道具核对](docs/vehicle-l2-2026-11-25.md)。
- 本地格式、195 项 JavaScript 测试、生产构建、资产检查、车辆导出对照和手机加载及故障路径均通过。无活动地图的性能测试实测 199 次绘制调用，超过旧阈值 180。上个 Pages 版本同样为 199 次，活动碰撞体为零。本次更新准备发布到 GitHub Pages。[部署记录](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-25 - 室外 L2 发布检查点

- 整理当前室外查看器与证据，准备通过 GitHub Pages 发布。台账记录 181 栋 L2、338 栋在用 L1、13 组 L1 室外资产和 21 条历史映射。默认场景有 519 栋可选建筑。[室外台账](docs/asset-refinement-inventory.md)。
- 本地生产构建、格式、195 项 JavaScript 测试、26 项环境图层测试、来源媒体及地理数据检查通过。321 项归档文件和 251 项查看器文件的哈希也与 Git 暂存内容一致。[GitHub Pages 工作流](https://github.com/williamQ96/open-campus-uo/actions/workflows/pages.yml)。

## 2026-11-24 - Hilyard 与 West University 四栋建筑外部升为 L2（本地）

- 保留 Catherine Cornwall Townhouses、Hilyard House、Campus Studios 和 Bushnell University 东 11 街 722 号的原场景 ID。重建 Hilyard House 的露天中庭和四柱门廊、联排住宅的西梯与抬高外廊，以及 Campus Studios 的架空停车入口。部分支柱、门窗及楼梯尺寸为近似。722 号连桥待与相邻 770 号一并复核。[外部核对](docs/hilyard-west-exterior-review-2026-11-24.md)。

- 对比 11 组前后视图和 3,179 个共同屋面像元。四栋相对三套历史高程的屋面误差中位数均下降，116 个中庭抽样均落在中庭地面。两个源批次移除 1,803 个三角面，保留 86 个同批成员的原始顶点数据和索引。核验 7,710 条路线边。台账有 181 栋 L2、338 栋在用 L1、13 组 L1 室外资产及 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。

- 生产构建、195 项 JavaScript 测试、26 项图层测试、321 项归档资产检查和 251 项查看器哈希通过。桌面和移动生产端各验证四个搜索名称、四处可通行入口、五个开放空间抽样及 22 处支柱碰撞。分别模拟源锚点、地形和 GLB 异常，均恢复四栋原始几何。新旧两批的网格和描述文件重导出字节一致。46 项定向 Playwright 用例首轮通过 44 项。补齐场景计数导入、修正楼梯入口标记偏移的断言后，受影响的两份测试共四项复跑均通过。未提交、推送或发布。

## 2026-11-24 - 六栋已核对街景的建筑外部升为 L2（本地）

- 保留原场景 ID，重建 1951 Onyx Alley、1772 Hilyard、Spencer Apartments、Eugene Institute of Religion、1010–1020 E 18th 及 1010 E 20th。东 18 街砖楼保留东西两处独立入口，三栋的架空停车位保持通行。遮挡处开口、支柱尺寸和门槛标高仍有近似。[外部核对](docs/treated-roof-exterior-review-2026-11-24.md)。

- 对比 14 组前后视图和 1,862 个共同屋面像元。Lane County 高程的屋面误差中位数六栋均下降，2013–15 档案高程五栋上升。三个源批次移除 1,238 个三角面，保留 158 个同批成员的原始顶点数据和索引。核验 7,710 条路线边。台账有 177 项 L2 建筑、342 项在用 L1 建筑、13 组 L1 室外资产和 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。

- 生产构建、195 项 JavaScript 测试、26 项图层测试、319 项归档检查、249 项查看器哈希及 44 项定向 Playwright 用例通过。桌面和移动生产端分别核验七处可通行入口、三处停车开口抽样及 12 处支柱碰撞。源锚点、地形及 GLB 异常均恢复原建筑和屋面。隔离预览和接入后的 GLB 与描述文件字节一致。未提交、推送或发布。

## 2026-11-24 - Fairmount Boulevard 另七栋住宅外部升为 L2（本地）

- 保留原场景 ID，登记 Fairmount 1705、1799、1834、1892、1925、2055 及 2094 号。重建 1799 的蝶形太阳能屋面和挑檐下方空间、1892 的巷侧阳台和临街入口雨棚、1925 的高低屋面与高窗。1667 临街外观仍受遮挡，暂留 L1。已采用七栋的部分尺寸和开口为近似。[外部核对](docs/fairmount-residential-exterior-review-2026-11-24.md)。
- 比较 15 组前后视图和 885 个共同屋面像元，七栋相对两期高程的误差中位数均下降。2055 新覆盖的 13 个 2017 年像元含较高树冠回波。一个源批次移除 1,686 个三角面，保留 50 个同批成员的原始顶点数据和索引。核验 7,710 条路线边。场景有 519 个可选建筑、350 个源批次成员和 13 项独立屋面调整。台账有 171 项 L2 建筑、348 项在用 L1 建筑、13 组 L1 室外资产及 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 生产构建、195 项 JavaScript 测试、26 项图层测试、317 项归档资产检查及 247 项查看器哈希通过。桌面与移动生产端核验七处入口的搜索和通行、挑檐及阳台下方通行、支柱碰撞。源锚点、地形及 GLB 异常分别恢复七栋原网格。上一批 Fairmount 模型重导出字节一致。36 项 Playwright 用例中先通过 34 项，两项旧回退用例仍使用上一批的场景计数。修正后复跑两份文件，四项均通过。未提交、推送或发布。

## 2026-11-24 - East Broadway 与 Orchard 九栋建筑外部升为 L2（本地）

- 保留原场景 ID，重建 East Broadway 652、659、686、782 号，Orchard Street 1432、1505、1838、2059 号及 Orchard Alley 1468–1476 号。1432 的侧廊、Orchard Alley 的停车位和 1505 的院落均保留地面通行。影像未能辨认的门、楼梯、设备和种植区尺寸采用近似值。[外部核对](docs/broadway-orchard-exterior-review-2026-11-24.md)。
- 对比 19 组前后视图和 2,882 个共同屋面像元。九栋在两期高程数据中的误差中位数均下降。四个源批次移除 1,948 个三角面，并保留 135 个相邻成员的原始顶点数据和索引。核验 7,710 条路线边。查看器有 519 个可选建筑、357 个源批次成员及 13 项独立屋面调整。台账有 164 项 L2 建筑、355 项在用 L1 建筑、13 组 L1 室外资产及 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 生产构建、195 项 JavaScript 测试、26 项图层测试、315 项归档资产检查、245 项查看器哈希及 34 项定向 Playwright 用例通过。桌面和移动生产端核验地址搜索、九处入口、开放通道及支柱碰撞。分别模拟源锚点、地形及网格异常，均恢复九栋原始几何。Franklin 连体商业楼与 Villard–Garden 重导出资产字节一致。未提交、推送或发布。

## 2026-11-24 - Womack Hall 和 Franklin 连体商业楼外部升为 L2（本地）

- 重建 Franklin 850 号 Womack Hall 的四层立面、成对窗户、低矮北翼及开放车道雨棚。重建 1920–1960 号的相连屋面、高起的市场与药店门面，并在同一个原场景 ID 下登记四处可步行到达的店面入口。部分开口、场地细节和棚柱尺寸为近似。[外部核对](docs/franklin-complex-exterior-review-2026-11-24.md)。
- 比较五组前后视图、2017 年的 4,181 个共同像元与 2013–15 年的 4,180 个共同像元。两栋在两期高程数据中的误差中位数均下降。两个源批次移除 1,372 个三角面，保留 79 个相邻成员，并检查 7,710 条路线边。本地场景有 519 个可选建筑、366 个源批次成员和 13 项独立屋面调整。台账有 155 项 L2 建筑、364 项在用 L1 建筑、13 组 L1 室外资产和 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 共用入口生成器支持多个具名接近点和可选的双扇玻璃门。上一批 Franklin 和 Bardell 资产重复导出后字节一致。桌面和移动生产端验证五处独立接近点、门槛、地址搜索、门廊柱碰撞及柱间通行。源锚点、地形和网格三种回退均恢复两个原模型。生产构建、195 项 JavaScript 测试、26 项图层测试、313 项归档资产检查、243 项查看器哈希及 31 项定向 Playwright 用例通过。未提交、推送或发布。

## 2026-11-24 - Franklin Boulevard 六栋商业建筑外部升为 L2（本地）

- 保留 Franklin Boulevard 1675、1809、1895、1917、1933 和 2091 号原场景 ID 并登记市政门牌。重建 1809 的绿色檐板和条纹雨棚、1895 的 2024 年店面、1917 的倾斜光伏阵列、1933 的屋面下凹区及 2091 的开放加油棚。部分门窗、支柱及门槛尺寸为近似。[外部核对](docs/franklin-boulevard-exterior-review-2026-11-24.md)。
- 核对 12 组沿街和屋面前后视图及 1,555 个共同屋面像元。六栋在两期高程中的误差中位数均下降。四个源批次移除 1,422 个三角面，保留 72 个相邻成员的源顶点数据与索引，并检查 7,710 条路线边。场景有 519 个可选建筑、368 个源批次成员及 13 项独立屋面调整。室外台账有 153 项 L2 建筑、366 项独立 L1 建筑、13 组 L1 室外资产及 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 生产构建、195 项 JavaScript 测试、26 项图层测试、311 项归档资产检查、241 项查看器哈希和 29 项定向 Playwright 用例通过。三项 Franklin 用例单独复跑也通过。桌面和移动生产端核验地址搜索、入口门槛与接近点、加油棚两侧通行与立柱碰撞，以及源锚点、地形和网格的三种回退。预构建和采用版本的 GLB 及描述文件字节一致。未提交、推送或发布。

## 2026-11-24 - Bardell Avenue 六栋建筑外部升为 L2（本地）

- 保留 Bardell Avenue 3324、3330、3336、3344、3345 和 3355 号原场景 ID 并登记门牌。重建 3324 的抬高山墙入口与两处车库门、3330 的并排车库门、3336 的西侧浅色屋面、3344 的浅色车库山墙、3345 的三处车库门和 3355 的入口拱形横窗。部分开口尺寸、被遮挡的屋面接缝及门槛为近似。[外部核对](docs/bardell-avenue-exterior-review-2026-11-24.md)。
- 比较 12 组前后视图和 1,608 个共同屋面像元。六栋在两期高程数据中的误差中位数均下降，3324 新覆盖的边缘含树冠回波。核验在一个源批次中移除 2,438 个三角面，保留 19 个相邻成员的源顶点数据和索引，并检查 7,710 条路线边。场景有 519 个可选建筑、374 个源批次成员和 13 项独立屋顶调整。室外台账有 147 项 L2 建筑、372 项独立 L1 建筑、13 组 L1 室外资产和 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 生产构建、195 项 JavaScript 测试、26 项图层测试、309 项归档资产检查、239 项查看器哈希及全部 26 项选定 Playwright 用例通过。浏览器测试包含两项 Bardell 用例，共运行 4.2 分钟，每项超时上限为 120 秒。预构建和采用版本的资产字节一致。桌面和移动生产端核验六个地址的搜索、门槛和接近点、立面吸附及门廊柱碰撞。源锚点偏移、地表高程哈希不匹配及哈希有效但内容损坏的 GLB 三种情况均通过回退检查。改动留在本地，待发布。

## 2026-11-24 - Villard Street 六栋建筑外部升为 L2（本地）

- 保留 Villard Street 1401、1599、1637、1801、1969 和 1979 号原场景 ID 并登记门牌。重建 1401 的金属格栅和女儿墙、1599 的巷侧双车库门、1637 的大窗和入口、1801 的交叉屋脊、1969 的整宽开放前廊，以及 1979 的重叠山墙和后部亮色屋面。部分开口、遮挡处材质及门槛为近似。[外部核对](docs/villard-street-exterior-review-2026-11-24.md)。
- 比较 15 组前后视图和两期高程的 946 个共同屋面像元。六栋在两期数据的误差中位数均下降。1979 的较早数据上尾误差略增，1599 新覆盖边缘仍有树冠回波。独立核验两个源批次替换 1,576 个三角面，保留 94 个相邻成员的顶点和索引。核验 7,710 条路线边、六处入口及 1969 的门廊碰撞。场景有 519 个可选建筑、380 个源批次成员和 13 项独立屋顶调整。室外台账有 141 项 L2、391 项独立 L1 和 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 预构建和采用版本的描述文件及模型字节一致。共用屋面生成器可按分区设置颜色。Fairmount Boulevard、Garden Avenue、Villard 与 Garden 以及东校园住房四个旧包重新导出的描述文件和 GLB 字节一致。生产构建、195 项 JavaScript 测试、26 项图层测试、307 项归档资产检查及 237 项查看器哈希通过。24 项定向浏览器用例中，23 项在并行运行中通过，校园沿街立面回退用例超过 60 秒后单独复测，于 24.5 秒通过。桌面和移动生产端的检查及三种回退均通过。未提交、推送或发布。

## 2026-11-24 - Garden Avenue 五栋建筑外部升为 L2（本地）

- 保留原场景 ID，登记 Garden Avenue 1848、1901、1976 号及 Millrace Gardens 南北两栋。南北栋共用 2001 号市政门牌，各自可搜索和进入。重建 1848 的三处临街山墙、1901 的西侧楼梯和入口，并在 1976 的两组屋面阵列建模 140 块太阳能板。树冠遮挡后的立面、多数入口尺寸及太阳能板单块规格为近似。1907 的后排办公楼仍缺少可用立面资料，暂留 L1。[外部核对](docs/garden-avenue-exterior-review-2026-11-24.md)。
- 对比 11 组前后视图和两期高程的 1,855 个共同屋面像元。五栋相对两期数据的误差中位数均下降。两个源批次替换 1,186 个三角面，独立核验确认 19 个同批建筑及保留顶点数据一致。核验 7,710 条路线边、五处步行入口和南北栋之间的开放通道。场景有 519 个可选建筑、386 个源批次成员和 13 项独立屋顶调整。室外台账有 135 项 L2、397 项独立 L1 和 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 预构建和采用版本哈希一致。固定精度的屋面裁剪可处理含多种几何维度的集合。Villard 与 Garden、东校园住房及 Fairmount Boulevard 三个旧包重导出的 GLB 字节一致。生产构建、195 项 JavaScript 测试、26 项图层测试、22 项定向浏览器测试、305 项归档资产检查及 235 项查看器哈希通过。桌面和移动生产端验证了搜索、碰撞和三种回退。未提交、推送或发布。

## 2026-11-24 - Fairmount Boulevard 七栋住宅外部升为 L2（本地）

- 保留原场景 ID，登记 Fairmount Boulevard 的 1610、1720、1740、1780、1800、1820 和 1956 号。逐栋重建屋面交接和沿街立面，恢复 1780 的敞开车库及 1820 的退入式门廊。1956 的高低低坡屋面按 2020 年街景及 2024 年航片核对。部分门窗、门槛和车库尺寸为近似。[外部核对](docs/fairmount-boulevard-exterior-review-2026-11-24.md)。
- 比较 14 组前后视图和两个高程年代的 970 个共同屋面像元。七栋相对 2017 年高程的误差中位数均下降。1820 使用较早高程数据时，上尾误差有所增加。两个源批次替换 1,089 个三角面，保留 93 个同批建筑。核验 7,710 条路线边和敞开车库碰撞。场景有 519 个可选建筑及 391 个源批次成员。室外台账有 130 项 L2、402 项独立 L1 和 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 预构建和采用版本哈希一致。旋转屋面裁剪精度调整后，Villard 与 Garden、东校园住房两个旧包重导出字节一致。生产构建、195 项 JavaScript 测试、26 项图层测试、20 项定向浏览器测试、303 项归档资产检查及 233 项查看器哈希通过。桌面和移动生产端验证了七处入口及三种回退。未提交、推送或发布。

## 2026-11-24 - 东校园六栋校方住房外部升为 L2（本地）

- 保留原场景 ID，登记东 15 街 1841 号、Villard 1602 与 1778 号、Moss 1795 与 1848 号，以及 Columbia 1800 号的校方编号。分别重建山墙和门廊，补回 1778 的老虎窗及独立车库、1848 的烟囱和青灰色门廊檐饰。入口尺寸为近似，1848 的门廊采用树冠遮挡前的历史影像辅助核对。1778 的临时围栏留在建筑模型范围之外。[外部核对](docs/east-campus-housing-exterior-review-2026-11-24.md)。
- 核对 12 组前后视图、两个高程年代的 583 个共同屋面像元和 7,710 条路线边。六栋相对 2017 年高程的屋面误差中位数均下降，独立车库碰撞已注册。三个源批次替换 1,178 个三角面，保留 54 个同批建筑。场景有 519 个可选建筑、398 个源批次成员及 13 项单独屋面修正。室外台账有 123 项 L2、409 项独立 L1 和 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 桌面和移动生产端的名称检索、入口和三项回退均通过。预构建和采用版本哈希一致，Alder 与 Millrace 的 GLB 重导出保持相同哈希。生产构建、195 项 JavaScript 测试、26 项图层测试、24 项定向浏览器测试、301 项归档资产检查和 231 项查看器哈希通过。未提交、推送或发布。

## 2026-11-24 - Alder 与 Millrace 三栋住宅外部升为 L2（本地）

- 保留原场景 ID，重建 1915 Alder Street、Hess Apartments 与 Millrace Apartments。按州轮廓和市政地址配准墙体，依据带日期的街景重建砖墙门廊、Hess 架空停车开口与多层阳台，以及 Millrace 外廊与庭院围板。三栋沿用拟合檐口与屋脊高程。背侧门窗、门槛与细部尺寸为近似。[外部核对](docs/alder-millrace-exterior-review-2026-11-24.md)。
- 核对六组前后视图、7,710 条路线边、三个临街入口与 Hess 停车开口。替换 484 个经哈希约束的源三角面，验证其余 113 个同批建筑的顶点属性、索引及 ID。场景有 519 个可选建筑、404 个源批次成员、14 项单独屋面修正和 139 段道路。室外台账有 117 项 L2、415 项独立 L1 和 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 生产桌面与移动端均通过按名称搜索、三种回退验证，覆盖源锚点、地形哈希和网格字节。重复导出两项哈希一致。生产构建、195 项 JavaScript 测试、26 项图层测试、299 项归档资产检查及 229 项查看器哈希通过。新增搜索用例改用查看器支持的名称查询后通过重跑，22 项定向浏览器用例分两轮通过。未提交、推送或发布。

## 2026-11-24 - 校园四处场地的树木配准（本地）

- 在 Knight Campus、Kalapuya Ilihi 和 Oregon Hall 按校方坐标建模 11 株场地树。在 Gerlinger 和 EMU 配准三株试点树。撤下六株冲突的背景树和一株位于 Gerlinger 开阔草地的程序树。Knight Campus 未记录树种使用通用阔叶树形，冠幅和高度保留近似。[植被核对](docs/outdoor-tree-registration-2026-11-24.md)。
- 比对 23 处航片窗格，确认 17 处网格接触，本批消除七处。新树与相邻建筑网格以及 7,710 条有效路线边保持净空。场景有 273 株试点源树、270 株背景源树、11 株新场地树及先前的 Moss Street 水栎。三份导出包已核对建筑与铺装表面。Jaqua 有 12 个共面三角面改用另一条剖分对角线，表面覆盖一致。
- 核对五组前后视图、519 个建筑选择及入口数据、桌面和移动生产、三种回退、重复导出和 227 项查看器哈希。生产构建、195 项 JavaScript 测试、26 项图层测试与 297 项归档资产检查通过。Oregon/Jaqua 的树木数量断言随第二株移除的源树更新，19 项浏览器用例分两轮通过。植被组仍为 L1，室外台账有 114 项 L2。未提交、推送或发布。

## 2026-11-24 - Villard 与 Garden 六栋住宅外部升为 L2（本地）

- 将三个合并候选拆为六栋独立建筑。Villard 的四栋分别重建屋面、门廊和车库。Garden 两栋分别建模，保留 1923 的外楼梯，以及 Treetops 的凸窗山墙和河侧阳台。遮挡处细节、门槛和部分开窗尺度为近似。[外部核对](docs/villard-garden-exterior-review-2026-11-24.md)。
- 替换三个源批次里固定的 1,800 个三角面，核验保留属性、索引和 104 个批次邻居。场景有 519 个建筑选择、407 个源批次成员、139 段道路、550 株程序树和 17 个独立屋面处理。室外台账有 114 项 L2、418 项独立 L1 和 21 条历史映射。植被数量更正为 274 株试点树和 276 株背景树。[室外台账](docs/asset-refinement-inventory.md)。
- 核对七组前后视图、2,749 个历史屋面射线、7,710 条路线边、六处入口和三个重新开放的碰撞点。桌面、移动端和三种生产回退均通过。重复导出、生产构建、195 项 JavaScript 测试、26 项图层测试、297 项归档资源检查和 25 项定向浏览器用例均通过。未提交、推送或发布。

## 2026-11-24 - Chi Omega 与 Delta Delta Delta 外部升为 L2（本地）

- 按州轮廓、税地、2024 航片和有日期的街景拆分合并候选，核对两栋各自的门牌。Delta Delta Delta 保留 `roof-c85e8e54`，Chi Omega 增设 `state-1841241`。重建 Delta Delta Delta 的南门廊和低后翼，以及 Chi Omega 的交叉屋脊、露台、石饰门和凸窗。局部开窗尺度、遮挡细节和实地门槛为近似。[外部核对](docs/chapter-house-exterior-review-2026-11-24.md)。
- 查看器核对拆分关系后同时启用两栋，撤下固定的 880 个源三角面，保留其余批次索引和顶点属性。场景有 516 个建筑选择、410 个源批次成员、139 段道路、550 株树及 17 个独立屋面处理。室外台账有 108 项 L2、421 项独立 L1 和 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 核对六组前后视图、1,824 个屋面采样点、7,710 条路线边、两栋入口和两个重新开放的通道点。桌面及移动端选择、三种生产回退及错误拆分描述回退均通过。重复导出、生产构建、195 项 JavaScript 测试、26 项图层测试、295 项归档资产检查及 225 项查看器哈希均通过。61 项定向浏览器用例分两轮通过。Lawrence 对照测试同步更新了拆分后的选择数量，复测通过。未提交、推送或发布。

## 2026-11-24 - 校园周边七栋外部升为 L2（本地）

- 启用 Coho 南排、Pi Kappa Alpha House、Christus House、Newman Center、Hayward House、Aldersgate 和 The 1840，保留原选择 ID。重建 Newman 的临街陡斜屋面和四处窗罩、Coho 南端山墙、外廊楼梯及架空停车，以及庭院两翼的高差。局部门窗、背面立面及实地门槛尺度仍为近似。[外部核对](docs/campus-neighbor-exterior-review-2026-11-24.md)。
- 替换四个批次内固定的 1,656 个源三角面。保留其他候选的索引、属性及全部 515 个选择 ID。默认场景有 411 个源批次成员、139 段道路、550 株树及 17 个独立屋面处理。室外台账有 106 项 L2、422 项独立 L1 和 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 14 组前后视图、11,779 个屋面射线点、7,710 条路线边、七处接近点、Hayward 出入往返及三种生产回退均通过。重复导出、生产构建、195 项 JavaScript 测试、26 项图层测试、293 项归档文件、223 项查看器哈希及 18 项定向浏览器测试均通过。未提交、推送或发布。

## 2026-11-24 - 五栋校外住宅外部升为 L2（本地）

- 启用 The Lewis、The Clark、Student Manor、Royal Terrace 和 Coho 北排。场景登记市政地址并保留原选择 ID。重建窗带、门廊、阳台和金属窗舱。Royal Terrace 保留露天庭院并补齐檐下通道、外梯和喷泉。Clark 使用与 Lewis 共用的物业图集，部分侧立面和开口位置为近似。[住宅外部核对](docs/residential-exterior-review-2026-11-24.md)。
- 替换两个批次中固定的 1,256 个源三角面，保留五栋已拟合的屋面及其他候选的索引和属性。默认场景有 515 个可选建筑、418 个源批次成员、139 段道路、550 株树及 24 个独立屋面处理。台账有 99 项 L2、429 项独立 L1 和 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 核对 9 组前后视图、10,102 个屋面射线点、7,710 条路线边、七处建模入口和三种生产回退。生产构建、195 项 JavaScript 测试、26 项图层检查、291 项归档文件、221 个查看器哈希、15 项定向浏览器测试与重复导出均通过。未提交、推送或发布。

## 2026-11-24 - 校方附楼、Rainier 与办公建筑外部升为 L2（本地）

- 重建 UO Annex、Rainier Building、1311 Franklin、University Business Operations Center 和 1715 Franklin，保留原选择 ID。新模型呈现附楼四坡顶、Rainier 中部屋顶凸起、业务中心拱窗和沿街首层玻璃，以及 Franklin 两栋的不同屋面。部分开口、未拍到的材质和局部屋面转换为估算。[外部核对](docs/office-exterior-review-2026-11-24.md)。
- 在五个源批次移除 2,882 个固定三角面。加载器记录追加的立面三角面，再换算保留的源索引。旧 Alder 立面可以与新办公楼包同时加载，包校验失败时恢复 1311 Franklin 原屋面。默认场景保留 29 条早期屋面记录，包含 515 个可选建筑、423 个源批次成员、139 段道路及 550 株树。台账有 94 项 L2、434 项独立 L1 和 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 核对 12 组前后视图、7,348 个屋面点、两条拱窗射线、7,710 条路线边、六处建模入口、十二个碰撞点及三种生产包回退。生产构建、195 项 JavaScript 测试、26 项图层检查、289 项归档文件校验、17 项定向浏览器测试与重复导出哈希均通过。未提交、推送或发布。

## 2026-11-24 - 四栋校务设施与 Romania 外部升为 L2（本地）

- 重建 CPFM Warehouse and Shops、两栋 Facilities Services Quonset、CPFM Administration 和 Romania Warehouse and Showroom。五栋保留选择 ID 并登记名称。模型分别呈现浅坡屋脊、三种 Quonset 弧面，以及 Romania 展厅的东西翘曲屋顶、下半段封板和仓库装卸门。门位、局部屋面衔接与施工后的细节仍为近似。[外部核对](docs/facilities-exterior-review-2026-11-24.md)。
- 在三个源批次替换五段共 2,070 个固定三角面。完整外部先加载，屋面细化随后处理剩余区间。另 30 条屋面记录正常保留，外部包校验失败时恢复 Recycling Quonset 的旧屋面。默认场景有 515 个可选建筑、428 个源批次成员、139 段道路和 550 株树。室外台账有 89 项 L2、439 项独立 L1 和 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 核对 13 组前后视图、13,700 个历史屋面采样点、7,710 条路线边、六处建模入口、十四个碰撞点与三种生产回退。桌面和移动端搜索、保留的源索引和顶点数组、重复导出及生产资产哈希校验通过。生产构建、195 项 JavaScript 测试、26 项图层检查、287 项归档文件校验和 21 项定向浏览器测试通过。未提交、推送或发布。

## 2026-11-24 - Health Services、Power Station、Riley、网球中心和 Alder 外部升为 L2（本地）

- 重建五栋建筑外部，保留五个选择 ID，为其中四栋补登记校方名称。Health Services 恢复砖砌扩建翼和两处露天内院，Central Power Station 恢复分层屋面和北附楼，Riley 恢复下沉庭院，网球中心恢复两道屋脊，Alder 恢复六柱开放门廊。Health Services 新翼高度、发电站立面朝向、入口尺寸及部分外观细节为估算。Riley 西侧部分超出可步行范围。[外部核对](docs/campus-frontage-exterior-review-2026-11-24.md)。
- 替换 2,262 个固定源三角面，核对其余顶点数组和索引。最后阶段的源锚点校验失败时，旧场景仍可加载。若旧 Alder 立面无法与更新后的屋面批次合并，则以独立网格保留。默认场景有 515 个可选建筑、433 个源批次成员、139 段道路和 550 株树。室外台账有 84 项 L2、444 项独立 L1 和 21 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 核对 30 组前后视图、7,768 个历史屋面采样点、7,710 条路线边、六处建模入口和十二个碰撞点。桌面和移动端生产检查及三种回退通过，重复导出与生产模型哈希一致。生产构建、195 项 JavaScript 测试、26 项图层检查、285 项归档文件校验和分轮运行的 14 项定向浏览器测试通过。旧 Alder 测试改为依次加载两个对照场景。未提交、推送或发布。

## 2026-11-24 - Hayward Field 和 Canterbury Court 外部升为 L2（本地）

- Hayward 重建 U 形顶棚、76 榀木肋、阶梯看台、开放场地、九条跑道和 57.51 米观景塔。场馆保留原 ID，两块重叠看台网格归入历史。真实 Columbia Hall 保留配准后的选择 ID。除观景塔高度锚点外，其他构件标高为近似。[外部核对](docs/hayward-canterbury-exterior-review-2026-11-24.md)。
- 场馆成功加载时撤下 600 个固定的东看台源三角面及 20 株程序树。核对保留批次的属性、索引及树木索引。Canterbury 补建灰泥立面、双层窗带、门面与带扶手坡道，保留开敞庭院和既有估算入口。另 30 条屋面记录逐项一致。台账有 79 项 L2、449 项独立 L1 和 21 条历史映射。默认场景有 515 个可选建筑、437 个源批次成员、139 段道路和 550 株树。[室外台账](docs/asset-refinement-inventory.md)。
- 核对九组前后视图、7,710 条路线边、顶棚与观景塔射线、两处场馆入口和八个碰撞点。桌面和移动端生产检查及四种场馆回退通过，重复导出与生产包逐字节一致。生产构建、195 项 JavaScript 测试、26 项图层检查、283 项归档文件校验及多轮共 57 项定向与回归浏览器测试通过。相关测试已采用更新后的选择和树木数量。未提交、推送或发布。

## 2026-11-24 - Clinical Services、自然与文化史博物馆、Outdoor Barn 与 Agate Hall 外部升为 L2（本地）

- 四栋保留原场景 ID。Clinical Services 重建中部高屋面和东侧坡面。博物馆恢复木构坡顶立面与开放门廊。Barn 重建旋转方向的屋面和光伏阵列范围。Agate Hall 补登记名称，并重建长四坡屋面、六组天窗、南附楼和西侧三拱门饰。门位、开窗间距、光伏分板和场地局部为近似。[外部核对](docs/public-building-exterior-review-2026-11-24.md)。
- 替换 Agate 固定源区间的 962 个三角面，并核对保留部分索引和原顶点数组。旧示意覆盖层可随场景回退，旧 Agate 立面测试使用对应基线。场景现有 517 个可选建筑、438 个源批次成员和 139 段道路。台账有 77 项 L2、453 项独立 L1 和 19 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 核对 22 张视图、5,933 个历史屋面样点、六条天窗射线、7,710 条路线边、六处可通行建模入口和十个碰撞点。桌面和移动端生产验证及三种回退通过。草模、重复导出与生产包逐字节一致。生产构建、195 项 JavaScript 测试、26 项图层检查、281 项归档资产校验及九项定向浏览器测试通过。未提交、推送或发布。

## 2026-11-24 - Northsite 工作室与 1600 Millrace 外部升为 L2（本地）

- 三座 Fine Arts Studios 和 1600 Millrace Drive 保留原选择 ID。工作室重建浅坡屋面、每栋四组玻璃天窗、两处庭院和两条有顶通道。Ceramics 选择项包含拥有独立屋面和木柱的开放 Kiln 棚。Millrace 办公楼重建弧形玻璃门厅、砖墙横带和主要屋面层次。窗格间距、部分屋顶设备和局部地面细节为近似。[外部核对](docs/northsite-millrace-exterior-review-2026-11-24.md)。
- 替换四段共 1,444 个固定源三角面，并核对保留部分的顶点属性及索引顺序。场景保留 517 个可选建筑，其中 439 个仍在源批次，另有 139 段道路。台账现有 73 项 L2、457 项独立 L1 和 19 条历史映射。[室外台账](docs/asset-refinement-inventory.md)。
- 核对 22 组配对视图、2,960 个合格屋面样点中的 2,736 个前后配对命中、三条天窗射线、7,710 条路线边、六处可通行入口及九个碰撞点。桌面和移动端选择、三种生产整体回退和三次逐字节一致的重建均通过。生产构建、195 项 JavaScript 测试、26 项图层检查、279 项归档资产校验及多轮共八项定向浏览器测试通过。绘制调用回归测试显式等待设置窗口归还焦点，复跑确认仍减少两次绘制调用。未提交、推送或发布。

## 2026-11-24 - Knight Campus 一号楼和二号楼外部升为 L2（本地）

- 两栋建筑保留原选择 ID。一号楼重建双翼、折面玻璃、水渠庭院和系杆拱桥。二号楼按竣工照片重建金属遮阳板、西侧退台、屋顶设备层和水渠玻璃连廊。一号楼屋面、桥面精细标高及岸线地形为近似。Franklin 桥南侧的 Lewis 外部仍是独立覆盖缺口。[外部核对](docs/knight-campus-exterior-review-2026-11-24.md)。
- 将一号楼东南侧冗余旧网格和 222 个固定源三角面移入历史。室外台账现有 69 项 L2、461 项独立 L1 和 19 条历史映射。默认本地场景有 517 个可选建筑，其中 443 个在源批次，另有 139 段道路。[室外台账](docs/asset-refinement-inventory.md)。
- 核对 23 组配对视图、7,710 条路线边、6 处可通行入口、8 个碰撞点及 4 条桥底射线。桌面与移动端选择、三种生产回退和三次逐字节一致的重导出通过。生产构建、195 项 JavaScript 测试、26 项图层检查、277 项归档文件检查及两轮共 57 项定向与回归浏览器测试通过。修正共享地表裁剪对点和线相交的处理，已验证角点、边和有面积的交集。未提交、推送或发布。

## 2026-11-24 - 东北科学楼群外部升为 L2（本地）

- 重建 Onyx Bridge、Cascade Annex East、Klamath、Huestis、Deschutes、Streisinger 和 Willamette。低层 Cascade Annex West 纳入 Onyx 选择项，东附楼以原场景 ID 注册为 B0028B。桥下使用分开的地面轮廓和桥墩碰撞，保留步道。Huestis 采用翻修后的外部形态，屋顶设备间高度为估算值。[外部核对](docs/northeast-science-exterior-review-2026-11-24.md)。
- 从共享批次撤下三个固定区段，共 1,656 个三角面，并将三块重叠的旧形体记入历史。若更正后的 Pacific 未加载，场景保留原 Pacific 别名。台账现有 67 项 L2、464 项独立 L1 和 18 条历史映射。生产场景有 518 个可选建筑，其中 444 个在源批次，另有 139 段道路。[室外台账](docs/asset-refinement-inventory.md)。
- 核对 25 组配对视图、7,447 个前后均命中的屋面采样点、7,710 条路线边、15 处可通行入口及 14 个碰撞点。桌面端与移动端选择、四种生产回退均通过。最终导出连续六次逐字节一致。生产构建、195 项 JavaScript 测试、26 项图层检查、275 项归档资产校验和 9 项定向浏览器测试通过。改动留在本地，未提交、推送或发布。

## 2026-11-24 - PLC、Lokey Education 和 Tykeson 外部升为 L2（本地）

- 保留 UO 008、007、041、103 的现有场景 ID。PLC 重建三种主要屋高、抬高的东庭院和下沉的南庭院。Lokey 分为 A/B 和 C，恢复坡屋面、低连廊和 C 的门廊。Tykeson 重建砖、陶板和玻璃三个部分、退台顶层及西露台。Tykeson 高屋面标高按剖面与竣工照片估算。[外部核对](docs/plc-lokey-tykeson-exterior-review-2026-11-24.md)。
- 将 Lokey C 注册为独立建筑，从源批次撤下四段共 2,274 个三角面。PLC 和 Lokey A/B 归并三块旧网格并保留历史记录。室外台账现有 60 项 L2、474 项独立 L1 和 15 条历史映射。默认场景有 521 个可选建筑，其中 447 个在源批次。[室外台账](docs/asset-refinement-inventory.md)。
- 核对 24 组配对渲染、3,765 个前后均命中的屋面样点、7,710 条路线边、13 处建模入口和 14 个碰撞点。桌面和移动端选择、三种整体回退以及逐字节一致的重复导出均通过。生产构建、195 项 JavaScript 测试、26 项图层检查、273 项归档文件检查和 56 项浏览器测试通过，覆盖本批模型与校园回归。早期立面对照测试使用各自基线，测试截图写入独立输出目录。改动留在本地，未提交、推送或发布。

## 2026-11-24 - Friendly、Collier 和 McKenzie 外部升为 L2（本地）

- 保留 UO 009、081、030 的场景 ID，按 2024 航拍与历史高程重新配准。Friendly 按施工前资料恢复双西门廊及分层屋顶。Collier 恢复东门廊、凸窗、托檐和低层附建。McKenzie 按调查资料与地形重建南侧柱廊、分层屋顶和下沉的东庭院。立面、景观与门槛的局部尺寸为近似。[外部核对](docs/friendly-collier-mckenzie-exterior-review-2026-11-24.md)。
- 核对 20 组配对渲染和 3,159 个前后均命中的屋面样点。检查 7,710 条路线边、8 处建模入口、12 个碰撞点、桌面与移动端选择、两个整体回退场景和逐字节一致的重复导出。生产构建、195 项 JavaScript 测试、26 项图层检查、271 项归档资产检查及 11 项定向浏览器测试分轮通过。早期门廊对照测试改用原模型，Collier 碰撞测试改用新配准位置。
- 室外台账现有 56 项 L2、481 项独立 L1 和 12 条历史映射。场景有 524 个可选建筑，其中 451 个在源批次。下一批配准显示 PLC 和 Lokey A/B 对应多块旧网格，Lokey C 有独立候选，Tykeson 有占位模型。改动留在本地，未提交、推送或发布。[室外台账](docs/asset-refinement-inventory.md)。

## 2026-11-24 - Lillis 楼群与 Computing Center 外部升为 L2（本地）

- 重建 UO 002、003、022、034、039。恢复历史双楼的庭院礼仪入口和抬高屋面、Chiles 南侧拱窗与凸出门厅、Lillis 北圆厅和光伏玻璃、Computing Center 内退门厅。广场包含花坛、两盏灯和三株按校方资料配准的树。门槛、玻璃表现及部分屋面细部为近似。[外部核对](docs/lillis-complex-exterior-review-2026-11-24.md)。
- 保留五栋原场景 ID。将 Chiles 配准到 UO 002，根据楼群平面拆分旧 Peterson 混合体，Computing Center 采用一个外部模型。将旧 Lillis 东翼的 302 个三角面依锚点从批次停用并保留历史映射。室外台账现有 53 项 L2、484 项独立 L1 和 12 条历史映射。默认场景有 524 个可选建筑，其中 451 个在源批次。[室外细化台账](docs/asset-refinement-inventory.md)。
- 检查 19 组前后视图、5,233 个符合条件的屋面点和其中 2,498 个可配对样点，使用建模时的历史高程栅格。7,710 条路线边、9 处模型入口、13 个碰撞点、桌面和移动端选择、三种整体回退及逐字节重复导出通过。生产构建、195 项 JavaScript 测试、26 项图层校验、269 项资源校验及分批共 54 项定向浏览器检查通过。同步更新场景数量测试与 Anstett 庭院测试。改动留在本地，未提交、推送或发布。
- 初步配准 Friendly、Collier 与 McKenzie 并获取有日期的外观资料。Friendly 施工状态与施工前的校方调查轮廓分别记录。[室外细化计划](docs/exterior-refinement-plan.md)。

## 2026-11-24 - Oregon Hall 与 Jaqua 外部升为 L2（本地）

- 根据校方地图、2024 年航拍、历史高程及建筑照片，以原场景 ID 重建 UO 042 和 067。Oregon Hall 恢复退进式入口柱廊、阳台、北侧露台与抬高的种植槽。Jaqua 恢复玻璃立面、带支撑的屋顶外框、两处入口和水池。停用一株经源数据锚点校验且落在楼内的程序化树。门槛、玻璃表现、屋面设施和景观尺寸仍为近似。[外部核对](docs/oregon-jaqua-exterior-review-2026-11-24.md)。
- 检查 19 组配对视图、2,043 个配对屋面样点。相对于建模历史栅格，Oregon 平屋面子集和 Jaqua 屋面子集的绝对高差中位数分别由 0.101 降至 0.028 米、由 1.422 降至 0.218 米。核对 7,710 条路线边、11 个碰撞点、5 处可通行模型入口、桌面与移动端选择、三种整体回退、相邻批次属性及逐字节重复导出。生产构建、195 项 JavaScript 测试、26 项图层检查、267 项归档资源校验和分批共 15 项定向浏览器检查通过。植被测试计数反映本次减少的一株树，体育楼组回退测试改用同场景基线。
- 本地室外台账现有 48 项 L2、490 项独立 L1 和 11 条历史映射。场景有 525 个可选建筑，其中 452 个在源批次。Lillis 楼群核对显示，旧 Peterson 网格横跨三栋校方轮廓，旧 Chiles 网格主要对应 Computing Center。改动留在本地，未提交、推送或发布。[室外细化计划](docs/exterior-refinement-plan.md)。

## 2026-11-24 - Carson Hall 与 Living-Learning Center 外部升为 L2（本地）

- 以原场景 ID 重建校方 UO 076、065 和 064。Carson 恢复高层旋翼形主楼、北侧低屋面、成组窗和东门廊。LLC 两栋重建浅坡屋面、抬高的高侧窗、北楼太阳能板、玻璃楼梯间、南露台和共享广场。外形依据 2024 年航拍、校方平面、历史高程和有日期的照片。窗距、屋面设备、部分退台、铺面边缘和门槛仍为近似。[外部核对](docs/carson-llc-exterior-review-2026-11-24.md)。
- 检查 16 组配对视图及 4,125 个配对屋面样点。与建模所用历史栅格的绝对高差中位数由 1.879、0.910、0.732 米分别降至 0.082、0.083、0.110 米。核对邻近批次属性、7,710 条路线边、十处模型入口、八个碰撞点、桌面和移动端选择、两种整体回退及逐字节重复导出。生产构建、195 项 JavaScript 测试、26 项图层检查、21 项定向浏览器测试和 265 项归档资源校验均通过。
- 本地室外台账现有 46 项 L2、492 项独立 L1 和 11 条历史映射。默认场景有 525 个可选建筑，其中 452 个在源批次。已初步配准 Oregon Hall 与 Jaqua，Chiles 与 Peterson 的场景身份待对照 Lillis 楼群平面。改动留在本地，未提交、推送或发布。[室外细化计划](docs/exterior-refinement-plan.md)。

## 2026-11-24 - Cedar 与 Yasui Hall 外部升为 L2（本地）

- 依据校方轮廓、2024 年航拍及完工照片，以原场景 ID 重建 UO 205、206。恢复多翼体量、砖与金属立面、共享草坪、庭院低楼、Yasui 玻璃连廊下的穿行口，以及 23 株校方登记树木和六个入口。屋面标高、部分门窗尺寸及庭院低楼墙线仍为近似。[Cedar 与 Yasui 外部核对](docs/cedar-yasui-exterior-review-2026-11-24.md)。
- 为 Yasui 连廊下方设置独立地面碰撞轮廓。默认场景停用三个经过源锚点校验的 Walton 网格范围，保留历史记录和回退。核对 17 组配对视图、两个批次的保留属性、7,710 条路线边和穿行口的 40 个碰撞点。桌面与移动端选择、三种回退、逐字节重复导出、195 项 JavaScript 测试、26 项图层校验、263 项资源校验，以及分批共 67 项定向浏览器检查通过。相关测试更新为当前建筑总数，并使用同一场景的基线核对入口清单。
- 本地台账现有 43 项 L2、495 项独立 L1 和 11 条历史映射。默认场景有 525 个可选建筑，452 个保留在源批次。已配准 Carson 和 Living-Learning Center 两栋的校方轮廓、2024 航拍、屋面剖面及可见入口。改动留在本地，未提交、推送或发布。[室外细化计划](docs/exterior-refinement-plan.md)。

## 2026-11-24 - Bean 与 Unthank Hall 外部升为 L2（本地）

- 以原场景 ID 重建校方 UO 068、207。Bean 保留两处开放庭院，重建 2018 至 2019 年新增体量、深色装饰板及南北入口。Unthank 恢复三片七层住宅翼、带天窗的低层基座、砖与金属立面、玻璃入口及两片雨棚。配准后的两栋外墙最近相距 9.743 米。Bean 新增屋面标高、Unthank 建筑高度、部分门窗及门槛尺寸仍为近似。[成对外部核对](docs/bean-unthank-exterior-review-2026-11-24.md)。
- 检查 17 组配对渲染。Bean 原有屋面的 3,676 个配对样点相对历史栅格的绝对高差中位数由 0.770 米降至 0.112 米。7,710 条路线边、六个入口、两处庭院、楼间通道、邻近批次几何、两种整体回退、桌面与移动端选择和逐字节重复导出通过核对。另通过 19 项定向浏览器检查、194 项 JavaScript 测试、26 项图层检查及 261 项资源校验。
- 本地室外台账现有 41 项 L2、500 项独立 L1 和 8 条历史映射。场景有 528 个可选建筑，其中 455 个留在源批次。已对照 2018 和 2024 年航拍，确认 Cedar 和 Yasui 现址上三片旧网格对应已拆除的 Walton 屋面。改动留在本地，未提交、推送或发布。[室外细化计划](docs/exterior-refinement-plan.md)。

## 2026-11-24 - Knight Law Center 外部升为 L2（本地）

- 以原场景 ID 重建校方 UO 050。完成九个屋面分区、西侧拱门和山墙、弧形天窗、东庭院低层玻璃廊及三个可通行入口。依据校方地图、2024 年航拍、2017 年高程及校方与建筑师照片。窗距、屋面设备、门槛和铺面边缘仍为近似。[Knight Law Center 外部核对](docs/knight-law-exterior-review-2026-11-24.md)。
- 核对 12 组配对渲染和 2,834 个配对屋面高程。相对建模所用历史栅格的高差中位数从 2.104 米降至 0.488 米。7,710 条生效路线边、共享批次保留属性、桌面与移动端选择、模型及来源锚点回退和逐字节重复导出均通过。另通过 14 项定向浏览器检查、194 项 JavaScript 测试、26 项图层检查与 259 项资源校验。Vite 仍报告已有的产物体积提示。
- 本地场景仍有 528 个可选建筑，455 个留在源批次。室外台账现有 39 项 L2、502 项独立 L1 和 8 条历史映射。已筛查 Bean 的两处庭院、2018 至 2019 年新增体量，以及与 Unthank 暂定轮廓的交叠。改动留在本地，未提交、推送或发布。[室外细化计划](docs/exterior-refinement-plan.md)。

## 2026-11-24 - East Campus Graduate Village 两栋外部升为 L2（本地）

- 西楼和东楼分别以校方 UO 145、146 登记，保留原场景 ID。重建两栋 L 形房屋各自的三层与两层翼、四坡屋顶、出挑屋檐、绿色挂板、白色饰带和入口。东楼入口缩短至与南邻建筑之间的净空范围，南邻的推断入口也切换到已恢复净空的一侧。窗、檐及门槛尺寸仍为近似。[Graduate Village 外部核对](docs/graduate-village-exterior-review-2026-11-24.md)。
- 核对 12 组配对渲染及 779 个配对屋面样点。西楼高差中位数由 1.426 米降至 0.232 米，东楼由 1.259 米降至 0.031 米。7,710 条生效路线边均避开新轮廓。共享批次保留属性、两种整体回退、桌面与移动端生产预览、逐字节复现、16 项定向浏览器检查、194 项 JavaScript 测试、26 项图层检查与 257 项资源校验通过。
- 本地默认场景有 528 个可选建筑，其中 455 个在源批次中。室外台账现有 38 项 L2、503 项独立 L1 和 8 条历史映射。已依据 2024 航拍和锁定的 2017 高程资料描出 Knight Law 的九片屋面区域。改动留在本地，未提交、推送或发布。[室外细化计划](docs/exterior-refinement-plan.md)。

## 2026-11-24 - Vivian Olum 主楼及附楼外部升为 L2（本地）

- 主楼与附楼分别以校方 UO 165、164 登记，保留原场景 ID。主楼重建错层山墙、竖向挂板和西侧窄步道，附楼重建浅色屋面和木构雨棚。两栋可分别选择并使用各自的室外入口。部分门窗及雨棚尺寸仍为近似。[Vivian Olum 外部核对](docs/vivian-olum-exterior-review-2026-11-24.md)。
- 核对 12 组配对渲染和 406 个配对屋面样点。高差中位数在主楼由 0.903 米降至 0.146 米，附楼由 0.675 米降至 0.032 米。7,710 条生效路线边避开两栋的外墙和支柱。核对共享批次中保留的几何属性、模型及锚点回退、桌面和移动端生产选择及逐字节重复导出。将搜索测试改为键盘选择后，18 项定向浏览器检查分批全部通过，另通过 194 项 JavaScript 测试、26 项图层检查与 255 项资产校验。
- 室外台账现有 36 项 L2、505 项独立 L1 和 8 条历史映射。默认场景仍有 528 个可选建筑，其中 457 个留在源批次中。已配准 Knight Law、Bean、East Campus Graduate Village 两栋及 Black Cultural Center 的初步足迹和 2024 航拍。改动留在本地，未提交、推送或发布。[室外细化计划](docs/exterior-refinement-plan.md)。

## 2026-11-24 - Moss Street Children’s Center 外部升为 L2（本地）

- 以原北侧候选 ID 登记校方 UO 168，南侧网格在台账保留历史映射。重建五个体量、六片坡屋面、高侧窗、木棚、开放庭院及临街入口。水栎使用校方树木 5299 的登记点位，以历史高程和航拍估算冠幅与树高。门廊、门槛、窗格和树枝尺寸仍为近似。[Moss Street 外部核对](docs/moss-street-exterior-review-2026-11-24.md)。
- 核对 12 组配对渲染和 403 个前后均命中的屋面样点。相对源栅格的高差中位数从 0.566 米降到 0.018 米。7,710 条生效路线边避开新轮廓、支柱与树干。两种载入失败均保留两块旧网格，共享批次中保留三角形的位置、法线与颜色逐项一致。17 项定向浏览器测试、桌面和移动端生产预览、Moss Street／Global Scholars／Gerlinger 重复导出、194 项 JavaScript 测试、26 项图层检查与 253 项资产校验通过。
- 默认场景现有 528 个可选建筑，其中 459 个仍在源批次中。室外台账现有 34 项 L2、507 项独立 L1 和 8 条历史映射。另已将 Vivian Olum 的 UO 164 和 165 分别对应到两个场景候选。改动留在本地，未提交、推送或发布。[室外细化计划](docs/exterior-refinement-plan.md)。

## 2026-11-24 - Global Scholars Hall 外部升为 L2（本地）

- 以校方 UO 158 的三座塔楼及两处开放庭院替换矩形占位，保留已有场景 ID。补入坡顶老虎窗、玻璃与砖墙、低位绿屋顶、庭院棚架和四处入口。平面配准、部分窗距及雨棚和门槛尺寸仍为近似。[Global Scholars Hall 外部核对](docs/global-scholars-exterior-review-2026-11-24.md)。
- 核对十组配对渲染和 1,116 个配对屋面样点，高差中位数从 4.173 米降至 0.236 米。全部 7,710 条生效路线边避开新轮廓及支柱。两处庭院碰撞、北门和庭院入口往返、前往 Kalapuya Ilihi 的路线、损坏模型回退、13 项定向浏览器测试、桌面和移动端生产预览、重复导出、194 项 JavaScript 测试、26 项图层检查与 251 项资产校验通过。索引化保留三角形属性，把 191,784 个展开顶点归并为 127,313 个顶点。
- 室外台账现有 33 项 L2、509 项独立 L1 及 7 条历史映射。按配准航拍描出 Moss Street Children's Center 的各片屋面，并用建筑师照片核对庭院木棚。改动留在本地，未提交、推送或发布。[室外细化计划](docs/exterior-refinement-plan.md)。

## 2026-11-24 - Many Nations Longhouse 外部升为 L2（本地）

- 以原场景 ID 登记校方 UO 167，重建向北降低的单坡绿屋顶、南侧大窗、木墙和东入口。依据校方地图、2024 航拍与建筑资料。足迹、风化材质和部分门窗与屋面尺寸仍为近似。替换失败时恢复旧批次立面。[Longhouse 外部核对](docs/longhouse-exterior-review-2026-11-24.md)。
- 核对八组配对视图以及预留的 124 个历史样点。123 个位置前后均命中屋面，高差中位数从 1.520 米降至 0.151 米。7,710 条生效路线边通过外墙净空核对。逐三角形比对了共享批次保留的几何，含相邻 Kalapuya 替换。12 项定向浏览器回归、东入口往返、两种回退检查、桌面和移动端生产冒烟、逐字节复现、194 项 JavaScript 测试、26 项图层检查与 249 项资产校验通过。默认场景有 529 个可选建筑，其中 461 个在源批次中。
- 室外台账现有 32 项 L2、510 项独立 L1、7 条历史映射。已核对 Global Scholars Hall 的三组屋面体量，以及 Moss Street Children's Center 环绕庭院的五个体量。两处保留 L1，等待几何和视觉审核。改动留在本地，未提交、推送或发布。[室外细化计划](docs/exterior-refinement-plan.md)。

## 2026-11-24 - Kalapuya Ilihi Hall 外部升为 L2（本地）

- 按校方 UO 159 足迹重建完整外部并保留原 ID。模型恢复错层屋面、砖墙、玻璃接缝、西庭院及三处入口。贯穿现址的旧路改为通往 East 17th Avenue 的示意步道，保留 East 17th 与 Moss Alley 的共用路面。模型或路线图校验失败时一起回退。雨棚、门槛及部分背侧窗格仍为近似。[Kalapuya 外部核对](docs/kalapuya-exterior-review-2026-11-24.md)。
- 核对九组配对视图和 2,545 个屋面样点，其中 334 个位置有前后模型命中。配对高差中位数从 8.882 米降至 0.148 米，全部 7,710 条生效路线边通过净空筛查。从 Global Scholars Hall 出发的导航、三处入口往返、含相邻 Longhouse 检查的 13 项浏览器回归测试、桌面和移动端生产预览、两种回退、道路和建筑批次保留、逐字节复现、194 项 JavaScript 测试、26 项图层测试与 247 项资产校验通过。
- 配准 Global Scholars Hall、Many Nations Longhouse 和 Moss Street Children's Center 的草案足迹，三栋均未发现新增路线冲突。工作留在本地，未提交、推送或发布。[东校区后续核对](docs/exterior-refinement-plan.md)。

## 2026-11-24 - Straub 与 Earl Hall 外部升为 L2（本地）

- 按校方足迹重建两栋外部，保留各自 ID。Straub 恢复西侧坡屋顶和三拱门、玻璃北门、南侧入口及扩建教室。Earl 恢复五翼、开放庭院和上层窗带，两块旧网格保留为历史映射。门槛、装饰及近期重铺屋面的细节仍为近似。[Straub 与 Earl 外部核对](docs/straub-earl-exterior-review-2026-11-24.md)。
- 锁定 DOGAMI 2017 年栅格，核对 3,729 个同位置屋面点和 11 组对照渲染。Straub、Earl 的屋面误差中位数分别为 0.078 和 0.072 米，全部 7,705 条路线边未出现新增冲突。含四处入口往返在内的 17 项浏览器回归测试、生产版桌面和移动端选取、损坏回退、保留批次缓冲区一致性、逐字节复现、194 项 JavaScript 测试、26 项图层测试和 245 项资产校验通过。累计记录共享批次的移除范围后，切换背景屋面可保留相邻场地包。工作留在本地，未提交、推送或发布。
- 筛查全场景的 2017 年地表覆盖。其中 344 个原建筑足迹内部覆盖至少 90%。319 个可作同位置对照的剩余 L1 候选中，九个高度变化中位数至少 2 米。Kalapuya Ilihi 的注册筛查定位到七条旧道路冲突边，作为场地和导航联动修正的依据。[2017 年地表证据](docs/campus-surface-2017-2026-11-24.md)。

## 2026-11-24 - Lawrence、Pacific 与 Columbia Hall 外部升为 L2（本地）

- 按校方地图拆出三栋外部，重建分段屋面、主要立面窗列和五处入口。Lawrence 的露天庭院与 Pacific–Columbia 连桥下方均可通行。Lawrence 保留原 ID 并吸收旧东翼屋面。Pacific 和 Columbia 使用新 ID，原先挂名的两个网格保留在原位置并标为未确认。替换包校验失败时恢复旧场景。
- 核对 7,418 个同位置历史点云样点和 12 组配对渲染。三栋屋面误差中位数依次降至 0.254、0.357 和 0.108 米。全部 7,705 条路线边未发现新增碰撞。三栋入口往返、含 Columbia 信息卡在内的 16 项浏览器测试、桌面和移动端生产预览与损坏回退、场景逐字节复现、194 项 JavaScript 测试、26 项图层测试及 243 项资产校验通过。窗距、入口标高和部分背侧细节仍为近似。工作留在本地，未提交、推送或发布。[科学楼群外部核对](docs/lawrence-science-exterior-review-2026-11-24.md)。
- 将 Straub 和 Earl 的校方足迹叠到 2024 年航片。旧 Straub 候选覆盖校方 Earl 足迹的 54.74%，原 Earl 候选和两个未命名片段各对应 Earl 的一翼。两个草案轮廓通过路线初筛，屋面和立体连接继续核对，两栋保持 L1。[Straub–Earl 足迹对照](docs/earl-boundary-audit.md#registered-footprint-follow-up-2026-11-24)。

## 2026-11-24 - Allen Hall 外部升为 L2（本地）

- 按校方足迹和屋面高程重建 Allen 的 1954 年西翼、原 Journalism 翼及 2012–13 年扩建，恢复西侧石灰岩窗带和浮雕节奏、内凹的东侧玻璃门厅及东西南三个入口。保留原 ID，校验失败时回退到旧外部。对照 Knight Library 审核为 L2。西侧下沉区的深度、浮雕细节和实地门槛标高仍为近似。
- 核对 647 个前后模型同位置的历史点云样点、十组配对渲染和全部 7,705 条路线边，未发现新增碰撞。八项浏览器测试、桌面和移动端生产预览、模型和描述文件及场景配置逐字节复现、194 项 JavaScript 测试、26 项图层保留测试与 241 项资产校验通过。
- 记录 Lawrence 旧网格与 Pacific、Columbia 足迹的重合、独立的 Lawrence 东翼候选及 Pacific 和 Columbia 的旧名称偏差。三个校方轮廓的二维拆分草案通过路线筛查。工作留在本地，未提交、推送或发布。[Allen 外部](docs/allen-exterior-review-2026-11-24.md) · [科学楼群足迹对照](docs/lawrence-science-exterior-crosswalk-2026-11-24.md)。

## 2026-11-24 - Miller Theatre Complex 外部升为 L2（本地）

- 按校方足迹重建 Miller 的 Robinson 舞台塔与观众厅、Hope 翼、西侧玻璃门厅和分段台阶。低位东连接纳入剧院模型，与 Villard 在共用边界相接。三栋保留各自 ID，University 与 Villard 的网格数据与上版一致。西门接近点通往共用室内预览。模型或描述文件校验失败时回退到上版两栋楼场景和旧版剧院。Miller 对照 Knight Library 审核为 L2，门槛、玻璃表现和东侧连接细节仍为近似。
- 核对六个屋面分区的 1,345 个同位置历史点云样点、十组配对渲染及全部 7,705 条路线边，未发现新增路线碰撞。九项浏览器检查、桌面及移动端生产预览、两套场景逐字节复现、194 项 JavaScript 测试、26 项图层保留测试及 239 项资产校验通过。工作留在本地，未提交、推送或发布。[Miller 外部核对](docs/miller-exterior-review-2026-11-24.md)。

## 2026-11-24 - University Hall 与 Villard Hall 外部升为 L2（本地）

- 按校方足迹、历史屋面点云和翻修后照片配准两栋外部。University 恢复阶梯形立面、较高的双塔屋顶与东西台阶。Villard 恢复四角塔、东立面和西侧通向 Miller Theatre Complex 的连接。连接补齐旧场景的视觉与碰撞空隙，剧院保留独立选取。两栋分别对照 Knight Library 审核为 L2，剧院仍为 L1。门槛、花坛和连接处细节为近似。
- 核对 901 个同位置点云样点、12 组对照渲染及全部 7,705 条路线边，未发现新增路线碰撞。三处入口往返、桌面及移动端选取、损坏回退、逐字节复现、194 项 JavaScript 测试、26 项保留图层测试及资产哈希校验通过。工作留在本地，未提交、推送或发布。[历史校园核心区外部核对](docs/heritage-core-exterior-review-2026-11-24.md)。
- 将相邻剧院的校方足迹、航片与 1,915 个入选历史点云样点配准，确认舞台塔与东侧低位连接的高度区间可分别建模。[Miller 剧院屋面筛查](docs/miller-west-study.md#roof-registration-follow-up-2026-11-24)。

## 2026-11-24 - Fenton Hall 外部升为 L2（本地）

- 用配准后的两层原楼、金属四坡屋面与天窗、东门露台、连接塔及西侧五层书库替换旧外壳。东、南两门均加入接近点，台阶和花坛纳入碰撞。两门通往共用室内预览，并分别返回原接近点。保留 Fenton 的原 ID 和 Tykeson 的独立种植，校验失败时回退旧外部。对照 Knight Library 审核为 L2，门槛、屋面细节和后侧窗距仍为近似。
- 核对四个屋面分区的 600 个同位置历史点云样点、全部 7,705 条路线边及九组对照渲染。开发预览可切换到旧外部。13 项浏览器检查、桌面及移动端生产预览、模型和描述文件逐字节复现、194 项 JavaScript 测试、26 项图层保留测试及资产哈希校验通过。工作留在本地，未提交、推送或发布。[Fenton 外部核对](docs/fenton-exterior-review-2026-11-24.md)。

## 2026-11-24 - Chapman Hall 与 Condon Hall 外部升为 L2（本地）

- 按校方足迹和屋面高程配准两栋外部。Chapman 恢复阶梯形女儿墙、陶瓦檐饰及西、北入口。Condon 区分原楼、西楼梯塔与 1967 年南扩建屋面。两道主入口台阶加入碰撞，接近点位于台阶下方。新场景保留两栋原 ID 和 Peterson 种植，校验失败会回退到两个旧外部。两栋分别对照 Knight Library 审核为 L2，屋面设备、装饰和实地门槛仍为近似。
- 比对四个屋面区段的 364 个同位置历史点云样点。7,705 条路线边、10 个配对视图、12 项浏览器检查、194 项 JavaScript 测试、26 项图层保留测试、资产逐字节复现及桌面与移动端的生产选取和回退验证通过。工作留在本地，未提交、推送或发布。[纪念四方院外部核对](docs/memorial-quad-exterior-review-2026-11-24.md)。

## 2026-11-24 - Susan Campbell Hall 与 Hendricks Hall 外部升为 L2（本地）

- 配准并重建女校纪念四方院的两栋外部。Susan Campbell 恢复两段折坡屋面、砖女儿墙、西门门廊与东侧坡道。Hendricks 恢复主翼与旧餐厅屋面、砖女儿墙、南窗遮阳篷和两处入口接近点。历史拆分屋顶映射到统一的 Hendricks ID，两栋分别对照 Knight Library 审核为 L2。调整一处路线端点以避开 Susan Campbell 南墙。
- 在前后均有屋面的 245 个历史点云样点上，五个屋面区段的高差均收窄。7,705 条路线边、配对渲染、旧批次三角面移除、资产和路线逐字节复现、台账及资产校验、194 项 JavaScript 测试、26 项图层保留测试、26 项浏览器检查和桌面及移动端生产验证均通过。入口位置、装饰及实地门槛仍为近似。工作留在本地，未提交、推送或发布。[女校纪念四方院外部核对](docs/womens-quad-exterior-review-2026-11-24.md)。

## 2026-11-24 - Gerlinger Hall 与 Annex 外部升为 L2（本地）

- 按校方足迹配准两栋建筑并重建屋面及主要立面。Hall 恢复两排老虎窗、四座铜顶楼梯塔、东门和南侧台阶。Annex 恢复分层平屋面、北侧混凝土挂板与玻璃窗列，以及连接 Hall 的混凝土连廊。两栋各自保留 ID，分别对照 Knight Library 审核为 L2。实地门槛和连廊标高仍为近似。
- 前后模型分别在 Hall 的 161 个和 Annex 的 319 个同位置点云样点上核对，屋面高差绝对值中位数由 2.289 米降至 0.424 米、由 2.756 米降至 0.067 米。7,705 条路线边、配对视图、12 项浏览器检查、194 项 JavaScript 测试、26 项图层保留测试、逐字节复现及资产哈希通过。桌面与移动端生产预览通过选取和回退验证。工作留在本地，未提交、推送或发布。[Gerlinger 双栋外部核对](docs/gerlinger-site-review-2026-11-24.md)。

## 2026-11-24 - Jordan Schnitzer Museum of Art 外部升为 L2（本地）

- 本地默认预览用配准后的模型替换博物馆原外壳及西侧装饰层，沿用原 ID。重建分段屋面、三处露天庭院、西入口及前场和东侧扩建立面。西入口交互对应模型接近点。外部对照 Knight Library 审核为 L2，现状门槛、装饰细节及屋面设备仍为近似。
- 525 个历史点云样点上，屋面高差绝对值中位数从原台账高度对应的 0.441 米降至 0.200 米。筛查 7,705 条路线边，核对五组配对视图及中央庭院视图，模型和描述文件可逐字节复现。生产构建、桌面和移动端选择、入口往返、损坏回退、23 项浏览器测试、194 项 JavaScript 测试、26 项图层保留测试及资产哈希均通过。工作留在本地，未提交、推送或发布。[博物馆外部核对](docs/museum-west-refinement.md#registered-exterior-and-courtyard-review-2026-11-24)。

## 2026-11-24 - Johnson Hall 与 Millrace 3 外部升为 L2（本地）

- Johnson 修正坡屋面和中央抬高屋顶，补齐两侧平开窗与绿色遮阳篷、南门台阶与玻璃雨棚。在 170 个留出的历史点云样点上，屋面绝对高差中位数从 1.648 米降至 0.256 米。Millrace 3 补齐南侧老虎窗跨檐玻璃、墙脚横挂板和木入口架及铺装。两栋分别对照 Knight Library 审核为 L2。屋面设备、门槛及 Millrace 入口架尺寸仍为近似。
- 核对 7,705 条路线、540 条接近点记录及九组配对视图。其它 30 条屋面修正记录一致，两份运行资产可逐字节复现。10 项浏览器检查、194 项 JavaScript 测试、25 项图层保留测试、资产哈希、生产桌面及移动端选取和屋面包损坏回退均通过。本地工作未提交、推送或发布。[Johnson 核对](docs/johnson-rear-refinement.md#exterior-review-and-roof-registration-2026-11-24)及 [Millrace 3 核对](docs/compound-context-exteriors-2026-11-23.md#millrace-3-exterior-review-2026-11-24)。

## 2026-11-24 - Cascade Hall 与 Volcanology 外部升为 L2（本地）

- 本地默认采用两栋外部与联合庭院。Cascade 补齐分块拱砖、砖柱压顶和细栏杆。Volcanology 补齐窗格、侧窗窗楣、砖角、南门台阶和铺装。分别对照 Knight Library 审核后记为 L2。Volcanology 的源 ID 保留地图近似匹配标签，门槛、台阶与栏杆尺寸仍为近似。
- 7,705 条路线无新增冲突。庭院路径中心线距离模型墙面及桥墩至少 0.57 米。批次保留的 7,772 个三角面索引与属性逐字节一致，五组配对视图增加一至两次绘制调用。导出可逐字节复现。更正旧的具名建筑计数后，22 项针对性浏览器检查通过，194 项 JavaScript 测试、25 项图层保留测试、资产校验和生产桌面、移动及损坏回退检查通过。本地工作未提交、推送或发布。[外部核对](docs/cascade-wall-study.md#default-adoption-and-exterior-review-2026-11-24)。

## 2026-11-24 - McArthur Court、Esslinger Hall 与 Student Recreation Center 外部升为 L2（本地）

- 本地默认启用三栋外部。McArthur 补齐角部装饰、东侧两段楼梯与平台。Esslinger 增加西门八角门饰和有影像支持的两处南侧浅色屋面。SRC 增加幕墙蓝色层间带、遮阳片与东入口上方两道窗带。三栋分别对照 Knight Library 审核后记为 L2。Esslinger 2026 年施工区的完工面层、SRC 新翼高度和 McArthur 楼梯尺寸仍为近似。
- 两份场景文件逐字节复现，7,705 条路线无新增冲突。九组配对视图中八组各增加一次绘制调用，东梯视图增加两次。桌面和移动端生产构建确认三处入口、531 个可选建筑与 571 株树。资产损坏时旧场景及被移除的树一并恢复，其他默认场景包仍可加载。27 项浏览器检查、194 项 JavaScript 测试、25 项图层保留测试、资产校验及生产构建通过。本地工作未提交、推送或发布。[外部核对](docs/athletic-block-exterior-2026-11-23.md#default-adoption-and-exterior-review-2026-11-24)。

## 2026-11-24 - HEDCO Education 与 Frohnmayer Music Building 外部升为 L2（本地）

- 本地默认启用两栋外部。按航片及历史高程补齐 HEDCO 庭院西侧有顶步道、铺装和六处支柱碰撞。按校方一层平面图还原 Beall 入口的三段台阶。对照 Knight Library 逐项审核，两栋主记录均为 L2。UO 025 的两个旧网格指向统一外部，默认可选建筑为 531 个。台阶、门槛和立面尺寸仍有近似。
- 两套场景均核对 7,705 条路线，无新增冲突。核对了前后配对视图及 Frohnmayer 批次中保留的 6,580 个三角面。32 项浏览器检查、194 项 JavaScript 测试和 25 项图层保留测试通过。桌面与移动端生产构建及两栋的独立失败回退通过。工作留在本地，未提交、推送或发布。[HEDCO 核验](docs/hedco-exterior-2026-11-04.md#default-adoption-and-exterior-review-2026-11-24)和 [Frohnmayer 核验](docs/frohnmayer-exterior-review-2026-11-23.md#default-adoption-and-exterior-review-2026-11-24)。

## 2026-11-24 - Ford Alumni Center 与 Matthew Knight Arena 外部升为 L2（本地）

- 依据完工照片、图纸和航片细化两栋默认外部及共享广场。补齐 Ford 幕墙楼层横梁与台地种植边缘、Arena 北幕墙横框，以及北门两段、东门一段楼梯的扶手。保留既有地形、足迹和四处入口位置。两栋外部经项目内的逐项审核记为 L2。
- 核对 9 条楼梯通行线、25 个新增碰撞轮廓及全部 7,705 条既有路线。距离新增障碍最近的路线仍留有 13.38 米间距。六组前后视图的绘制次数一致。13 项浏览器检查、194 项 JavaScript 测试、25 项图层测试及桌面、移动端和广场资产失败回退的生产构建检查通过。本地工作未提交、推送或发布。[外部核验](docs/ford-arena-exterior-massing-2026-11-23.md#plaza-and-exterior-review-2026-11-24)。

## 2026-11-24 - 默认场景采用 EMU 与 Knight Library 外部（本地）

- 默认构建同时使用两栋配准后的外部模型，各自支持资源失败回退。统一 EMU 覆盖西南翼，恢复圆形草坪及 Fishbowl 弧形窗带，核对五处入口。校方足迹覆盖率为 99.66%，模型与草坪零重叠，7,705 条既有路线无新增冲突。以 Knight Library 为样例逐项审核后，EMU 外部记为 L2。西南翼旧 ID 保留并指向统一模型。
- 对照校方台账配准 EMU 两株树，移除一株错放在草坪边的程序树。默认显示 572 株，累计配准 8 株。对 84 组建筑网格复查后，仍有 4 株与模型相交，三株在 Knight Library，一株在 EMU 东侧。生产构建的默认场景及两栋独立回退均已实测。194 项 JavaScript 测试、25 项图层测试、资产校验和生产构建通过。本地工作未提交、推送或发布。[EMU 核验](docs/emu-green-exterior-2026-11-23.md#default-adoption-and-exterior-review-2026-11-24)与 [Knight 核验](docs/knight-library-registration-2026-11-23.md)。
- 在 Cascade 与 Volcanology 开发场景中复用已经保留的源三角面范围，使两栋与同一批次的屋面修正可以同时加载。已复测庭院、连桥碰撞及入口。29 项浏览器检查及移动端生产预览通过，EMU 与两份植被数据均可逐字节复现。

## 2026-11-23 - Knight Library 足迹与南翼（本地开发预览）

- 对齐北立面与校方地图，保留七扇高窗、窗套、阳台和两端门廊。重建南翼高低屋面、双亭、玻璃和石材线脚。对校方足迹的覆盖由 71.52% 升至约 100%。在 1,471 个成对历史样点上，屋面高差中位数由 3.596 米降至 0.117 米。图书馆维持 L2。
- 筛查 7,705 条既有路径、1,111 个外墙落地点及附近树木的网格。在默认植被层按校方 3967 号记录配准西南侧樱花。候选外壳与最新植被将接触病例由 10 株降至 3 株，剩余均为东侧树冠。核实两处入口接近点、鼠标和键盘进入与返回及校验失败回退，五组配对视图各减少 10 次绘制调用。194 项 JavaScript 测试、25 项图层保留测试、可复现导出、资产校验和生产构建通过。北门台阶和平台标高仍待处理，候选仅用于开发预览。本地工作未提交、推送或发布。[模型及证据](docs/knight-library-registration-2026-11-23.md)。

## 2026-11-23 - 按校方台账配准试点树木（本地）

- 对照校方树木台账及 2024 年航片，配准五株的树干位置、株高和冠幅，并移除一株错放在 Knight Library 附近铺装上的程序树。600 株源树在本地默认场景中显示 573 株。同一轮网格检查发现，与建筑表面接触的树木从 16 株降至 10 株，树干或树冠接触记录从 25 条降至 17 条。剩余病例集中在 Knight Library。植被条目继续为 L1。
- 加载两份浏览器场景，对照 4,770 个已变换顶点和 231,930 个保留顶点，核实三角面索引、绘制次数、534 条既有建筑接近点记录和两种植被修正的独立回退。3 项浏览器检查、194 项 JavaScript 测试、25 项图层保留测试、生产构建及资产校验通过。工作留在本地，未提交、推送或发布。[证据与复现](docs/pilot-tree-registration-2026-11-23.md)。

## 2026-11-23 - 新增十四个平屋面及双层屋面（本地）

- 默认预览新增 10 个单层平屋面和 4 个双层平屋面。逐一从航片核对主屋面形状、檐缘色调和一处低屋面上的两排太阳能板，保留原模型墙体的几何关系、足迹和稳定 ID。现在沿用 10 个背景批次显示 31 处屋面修正。新增十四项仍为 L1。
- 在单独保留的 1,541 个历史高程样点上，各栋中位误差的中位值从 1.086 米降至 0.035 米。核验 20 个浏览器射线样点、94,068 个保留三角面和 15 组配对视图的绘制调用。Frohnmayer 预览同一批次的独立屋面保持正确。12 项浏览器检查、193 项 JavaScript 测试、24 项图层保留测试、资产校验、可复现生成和生产构建通过。本地工作未提交、推送或发布。[证据与复现](docs/context-flat-roofs-2026-11-23.md)。

## 2026-11-23 - Frohnmayer 音乐楼外部与庭院（本地）

- 在开发预览将 UO 025 的三块旧网格合并到原 Frohnmayer 场景 ID。校方轮廓覆盖率由 74.4% 升至 93.4%，保留 909.95 平方米的露天庭院。重建 Beall 西侧山花和拱门、1948 年翼楼的窗带及遮阳篷、2009 年扩建翼，补齐庭院铺装并核对两处入口接近点。原三条台账记录仍为 L1。
- 核对 3,909 个历史屋面样点、1,555 个落地点及 7,705 条现有路线边，验证两处入口接近点、Beall 往返、背景批次保留网格和资源失败回退。15 项浏览器检查、193 项 JavaScript 测试、24 项图层保留测试及生产构建均通过。改动留在本地，未提交、推送或发布。[证据与复现](docs/frohnmayer-exterior-review-2026-11-23.md)。

## 2026-11-23 - Canterbury Court 与 Millrace 3 分段屋面（本地）

- 确认两处背景建筑身份，沿用原场景 ID 并重建外部形体。Canterbury Court 恢复 287.57 平方米露天庭院，碰撞、拾取轮廓和小地图随足迹更新。Millrace 3 重建更高的主屋脊、两排老虎窗、天窗和历史照片可见的南侧底层局部立面。默认预览累计采用 17 处屋面修正，继续沿用八个背景批次。两项维持 L1，近期立面和入口证据仍待补齐。
- 对照 2013–2015 年点云，Canterbury 的高程误差中位数从 0.749 米降至 0.192 米，Millrace 3 从 1.369 米降至 0.102 米。核对 7,705 条路线边、配对场景的绘制调用及 86,032 个保留三角面。浏览器检查覆盖两处建筑 ID、庭院和墙边碰撞、估计入口接近点及回退。14 项浏览器检查、193 项 JavaScript 测试、24 项图层保留测试、资产校验、逐字节复现和生产构建通过。改动留在本地，未提交、推送或发布。[证据与复现](docs/compound-context-exteriors-2026-11-23.md)。

## 2026-11-23 - 新增四个背景建筑屋面修正（本地）

- 扩查 112 个背景建筑候选，并逐一用 2024 年航片审查通过高程拟合的 12 个候选。在默认预览增加一处双坡与三处四坡屋面。累计 15 个屋面沿用七个批次和原场景 ID，新增四项保留 L1。
- 在单独保留的 139 个历史高程样点上，四栋建筑各自的误差中位数再取中位值，由 1.145 米降为 0.168 米。核验 15 处屋面拾取、82,084 个保留三角面、原足迹碰撞和校验失败回退。四组细节对照和一组 PBR 对照的绘制调用数一致。7 项浏览器检查、193 项 JavaScript 测试、资产校验、可复现生成和生产构建均通过。工作留在本地，未提交、推送或发布。[证据与复现](docs/context-roof-refinements-2026-11-23.md#expanded-review)。

## 2026-11-23 - Erb Memorial Union 外部与草坪（本地）

- 在开发预览重建扩建后的 EMU 外壳，并把西南翼合入 UO 033。对齐校方地图和 2024 年航片后，官方轮廓的覆盖率从 63.95% 提升到 99.59%。圆形草坪上的建筑投影从约 746 平方米降为零，新碰撞也腾出了草坪。贴地铺装连通模型中的两处入口，并清理了草坪上剩余的第三株林下灌木。
- 核对外墙底部的 1,222 个地形样点，实测场景草坪通行、两处入口接近点、Hearth 入口进入与返回，以及资源校验失败后的回退。15 项浏览器检查、193 项 JavaScript 测试、24 项 Python 图层保留测试、生产构建与资产完整性检查通过。[证据与复现](docs/emu-green-exterior-2026-11-23.md)。
- EMU 修订目前通过开发预览启用。西侧入口、门槛实测标高与扩建屋面高度仍待补证，两条原建筑台账记录继续保留 L1。本地工作尚未提交、推送或发布。

## 2026-11-23 - EMU Green 与 Knight 西侧植被修正（本地）

- 将两组各 300 株程序树与 GLB 三角面区段对应，并用当前源网格和已采用的屋顶、地点模型筛查。2024 年正射影像与学校校园规划支持清理 EMU Green 环状草坪内 18 株程序树、Knight 西侧步道或低矮种植之间的 4 株，以及 EMU 的两株配对灌木。30 株有确认表面接触的源模型树中，本轮处理了 14 株。Knight 东侧连片树冠仍需更多资料。[植被和网格核对](docs/pilot-tree-clearance-2026-11-23.md)。
- 安装带源哈希校验的修正，从 5 个网格移除 9,336 个三角面。核对保留的索引、顶点属性、前后视角绘制调用数，以及 534 个建筑 ID 对应的 536 条入口记录。600 株源树经早期修正、本轮清理和 Ford/Arena 两处背景树修正后，默认场景可见 574 株。EMU 模型屋面仍伸进航片所示草坪约 746 平方米。乔木及灌木条目保持 L1。
- 193 项 JavaScript 测试、24 项 Python 保留测试、12 项 Chromium 回归、生产构建及启动冒烟检查通过。验证了导出字节一致、重建预检的源哈希及 218 项开放资源。改动仅在本地，未提交、未发布。

## 2026-11-23 - 11 个背景建筑屋顶修正（本地）

- 用州足迹对照和 NOAA 历史首回波筛查 534 个建筑记录。59 个轮廓合适的背景建筑进入初筛，16 项通过数值筛查，11 项经 2024 年正射影像逐栋核对后用于本地默认预览。开发预览可切换到原屋顶对照。[资料及建模记录](docs/context-roof-refinements-2026-11-23.md)。
- 参与选择屋顶形体的历史留出网格中，11 栋逐栋中位误差的中位数从 1.123 米降至 0.105 米。沿用足迹、场景 ID 和批次。验证了 33 个屋面命中及 ID、6 个批次中保留的 73,715 个三角面、此前的 Alder 立面覆盖层，以及 12 组前后视角相同的绘制调用数。现状高程、屋缘、立面门窗及建筑身份仍待核实，11 项保持 L1。
- 192 项 JavaScript 单元测试、24 项 Python 图层保留测试、17 项选定的 Chromium 回归，以及最终版的 3 项复验通过。核对生产构建确实加载新增图层、输出字节一致、重建预检可保留原有四个场景包和新图层，并核对 217 项开放资源。改动仅在本地，未提交、未发布。

## 2026-11-23 - McArthur Court、Esslinger Hall 与 Student Recreation Center 外部预览（本地）

- 用 2024 年正射影像、UO 边界和调查、NOAA 历史回波及竣工照片，在同一开发预览重建相邻的三栋外部。补建球馆坡屋顶和外露桁架、Esslinger 的分层屋面与西门，以及健身中心北馆屋顶、玻璃扩建翼及屋翼下通道。沿用三个场景 ID，加入三处模型入口。[模型和资料](docs/athletic-block-exterior-2026-11-23.md)。
- 消除原球馆和 Esslinger 足迹之间的 3,229.85 平方米重叠。三栋的新模型分别覆盖各自校方地图轮廓的 99% 以上。球馆 4,600 个屋面网格的中位绝对高差由 2.095 米降至 0.045 米，健身中心北馆 4,929 个网格由 2.227 米降至 0.061 米。对比了 Esslinger 八段屋面、2,536 个周边高程点、0.42 米半径下的已有路径、两种材质模式的相同视角，并修正一棵穿出扩建屋翼的推断树。高差比较基于历史输入，扩建翼高程、Esslinger 换屋面后的状态及门槛仍待实证。
- 192 项 JavaScript 单元测试、23 项 Python 图层保留测试、14 项 Chromium 回归和生产构建通过。验证了模型字节级重现、四个本地场景包的重建预检及 216 个开放资源。三栋维持 L1。改动仅在本地，未提交、未发布。

## 2026-11-23 - HEDCO 四翼屋顶及开放庭院（本地）

- 使用 2024 年俄勒冈州正射影像、NOAA 历史高程回波、UO 图上的门位及建筑师照片复原 HEDCO 外部。补建四座四坡屋顶、钟楼和玻璃门厅、两处模型入口、庭院玻璃与雨棚。开发预览中成组替换建筑及碰撞，资源异常时回退到上一版。[模型和证据](docs/hedco-exterior-2026-11-04.md#four-roof-wings-and-open-courtyard-2026-11-23)。
- 新版墙体足迹覆盖 UO 010 轮廓的 82.44%，旧版为 62.14%。在新旧模型共同覆盖的 NOAA 样本上，西、北、东三翼的中位绝对高差均缩小，补全的南翼覆盖全部 1,103 个筛查网格。对照四个视角和两种渲染材质，并核验 953 个基脚点、碰撞、两处入口接近点、主门进出及回退。
- 192 项 JavaScript 单元测试、23 项重建图层测试、11 项 Chromium 回归和生产构建通过。生成哈希可复现，实测三个场景包均通过重建预检。HEDCO 仍为 L1。改动仅在本地，未提交、未发布。

## 2026-11-23 - Cascade 与 Volcanology 庭院预览（本地）

- 交叉核对 2024 年正射影像、NOAA 高程回波、UO 的 Volcanology 调查及博物馆步行指南。制作独立的 Volcanology 主体和退台顶层、抬高的连桥及有碰撞的拱墩，并铺设贴合地面的庭院面层。在开发预览中打通到 Cascade 南门的地面接近路径。[场景证据](docs/cascade-wall-study.md#coordinated-courtyard-and-volcanology-review)。
- 从旧批次精确移除 436 个三角面，保留另外 11 个成员。候选庭院路径中心线到碰撞边界的最小距离为 0.57 米。已核对桥下地面、桥墩碰撞、两处门位、点击 Cascade 南门进出以及资源损坏时回退并保留 Ford/Arena。对照检查包括拱门和南立面在内的三个视角，以及两种材质模式的鸟瞰。
- 192 项 JavaScript 单元测试、23 项重建图层测试、17 项 Chromium 测试、生产构建及冒烟检查通过。重生成哈希及源约束重建预检通过。外部台阶和连桥尺寸仍为示意。两栋保持 L1。改动仅在本地，未提交、未发布。

## 2026-11-23 - Cascade Hall 外部候选及校园屋面证据（本地）

- 裁取 Cascade Hall 邻域的 NOAA 全分辨率点云，共 160,240 个回波。另用九个瓦片筛查全校园高度。原有 534 个建筑足迹中，533 个的内部样本有至少 90% 的网格取得首回波。已记录采集日期、坐标系及适用范围。[校园高度筛查](docs/exterior-refinement-plan.md#historical-point-cloud-height-screen-2026-11-23)。
- 导出可编辑、带地理定位的 Cascade 外部候选，包含主屋面、斜屋缘、南坡屋顶凸出、东南角塔楼、43 处依据地图对位的窗及内凹南门。用共同覆盖的 562 个主屋面网格比较，相对历史点云的中位绝对高差由 3.034 米降至 0.107 米。回读确认候选有 5,372 个三角面，已在 Chromium 对照四个相同视角，并抽测 641 个基脚点。[模型及验证](docs/cascade-wall-study.md#lidar-and-opening-based-exterior-candidate)。
- 南侧相邻块体及连桥需一并核对，再更新运行场景的碰撞。Cascade 候选仍为 L1。改动仅在本地，未提交、未发布。

## 2026-11-23 - Ford 与 Arena 默认预览及校园足迹筛查（本地）

- 本地生产与开发首页默认加载 Ford 和 Arena 的成对场景，包括模型、地形、铺装、碰撞及四个入口交互点。加载或完整性校验失败时整体恢复上一版场景。已验证开发版对照入口和源哈希约束下的重建预检。[场景证据](docs/ford-arena-exterior-massing-2026-11-23.md#default-campus-preview)。
- 将 534 个场景足迹与 1,767 个州参考足迹比对。241 个达到双向高重合阈值，281 个重合较低或多解，12 个没有至少 1 平方米的交集。Cascade Hall 的州足迹与 UO 足迹交并比为 0.913，现有场景覆盖 UO 足迹的 62.85%。已把来源及地面适用范围记入台账。[校园筛查](docs/exterior-refinement-plan.md#campus-footprint-comparison-2026-11-23)、[Cascade 对照](docs/cascade-wall-study.md#footprint-and-grade-review-2026-11-23)。
- 192 项 JavaScript 单元测试、24 项 Python 测试、20 项 Chromium 回归、生产构建及生产冒烟测试通过。重生成资产的哈希一致，现有重建预检与覆盖文件哈希校验通过。跳跃测试改用键盘切换视角，避免空格触发仍有焦点的视角按钮。室外范围仍为 1 项 L2、546 项 L1。本地改动，未提交、未发布。

## 2026-11-23 - Ford 四向立面与南侧花园（本地）

- 配准 TVA 的场地图与首层图，并比较三张剖面的层间距。按照片重做 Ford 东侧幕墙与窄窗、西侧办公窗与遮阳鳍、北端中庭玻璃、南端格栅与天窗横框。将东侧交互点贴合较大的门组，并加入随地形铺设的花园及平台。
- 在 Chromium 配对检查四向截图，回读生成网格，并检查碰撞、路线、地面取样与调整后的门位。改动仅在本地，未发布，Ford 在台账仍为 L1。[来源与几何证据](docs/ford-arena-exterior-massing-2026-11-23.md#ford-elevations-skylight-and-garden)。
- 192 项单元测试、4 项 Chromium 针对性测试、生产构建及登记哈希检查通过。四组固定视角的绘制调用次数与上一版一致。

## 2026-11-23 - Arena 东西入口、屋盖坡度及训练馆（本地）

- 依据 TVA 发布的四面立面图，补建 Arena 东西两侧的玻璃门厅、南侧幕墙、较低的训练馆体量与屋面凸起，并调整屋冠和金属带的相反坡向。扩展两侧入口铺装，使其沿场景地形三角面贴合。
- 成对审阅场景现有 Arena 三处入口及 Ford 广场入口，交互点显示模型自身的玻璃门组。在 Chromium 核对入口通行、常规场景导航以及从新东门点入并返回。现有等级仍为 L1。[证据与适用范围](docs/ford-arena-exterior-massing-2026-11-23.md#arena-side-elevations-and-practice-wing)。本地改动，未提交、未发布。
- 192 项单元测试、7 项 Chromium 针对性测试及生产构建通过。训练馆清理最后一批旧窗格后，两项成对场景测试再次通过。已回读网格、校验资产哈希，并检查三个渲染视角。

## 2026-11-23 - Ford 与 Arena 公共入口及前场（本地）

- 将建筑师场地图配准到 2024 年俄勒冈州正射影像并核对外部照片。补建 Arena 北门门厅及碰撞、两栋的玻璃门组、铺装接近区和 Arena 两段示意台阶。场景交互点移至对应立面，禁用一棵位于新铺装范围内的示意树。
- 在 Chromium 检查两个入口接近点、可见铺装与地面衔接、门厅碰撞、路线计算及常规预览回归。筛查更新后的足迹与路线图。门槛、扶手、完整立面和其余入口仍待核实。[证据与参数](docs/ford-arena-exterior-massing-2026-11-23.md#entrance-and-plaza-refinement)。本地改动，未提交、未发布。

## 2026-11-23 - Ford 与 Arena 全场景落地审阅（本地）

- 在开发预览中加入按需启用的成对审阅，同时加载两栋候选体量与碰撞足迹。以 DOGAMI 数据修正本地 5 米地形网格，使建筑底部与周边地表衔接。四棵示意树随地面重新落位，禁用一棵落在新足迹内的示意树。
- 在 Chromium 核对地形射线、可见地表和行走高度的一致性，并验证成对碰撞、推断入口的接近点、搜索选择、路线计算和常规预览回归。对照审阅西北、广场及南面三个截图，沿外墙抽样核对基脚埋深。两栋仍为 L1，实际入口、平台与立面细节待审。[场景证据与适用范围](docs/ford-arena-exterior-massing-2026-11-23.md#full-scene-site-review)。本地改动，未提交、未发布。
- 生产构建、192 项单元测试、4 项 Chromium 针对性测试、资产哈希检查及 `git diff --check` 均通过。

## 2026-11-23 - Ford 与 Arena 室外体量候选（本地）

- 根据 2024 年 NAIP 航拍制作两套地理配准的审阅 GLB，并用俄勒冈州正射影像与建筑足迹交叉核对。Ford 候选采用旋转的阶梯体量及长条天窗。Arena 候选加入弧形外部体量、分层椭圆屋顶和东南突出翼部。
- 在浏览器中按两个相同视角比较前后模型，核对回读网格边界、三角面数量、文件哈希及 0.42 米路线净距筛查。Arena 候选与旧 Ford 足迹重叠，两栋的碰撞边界需一并审查。独立模型仅在本地，未提交或发布，运行场景和 L1 等级未变。 现有运行场景的 5 项针对性单元测试和 3 项浏览器回归均通过。按运行时地形取样，候选体量底部最大间隙分别为 Ford 6.82 米、Arena 8.52 米。

## 2026-11-23 - 室外模型落地标高证据（本地）

- 获取两份与场景对齐的 1 米 DOGAMI 裸地 GeoTIFF，并对照运行时地形检查全部 534 个建筑足迹。2023 年数据完整采样 457 个、部分采样 4 个，另有 73 个在其覆盖外。较早的 Lane County 数据覆盖缺失的像元中心，按独立日期保留。
- 核对 GeoTIFF 坐标与单位，复现运行时三角剖分插值，目视检查覆盖图，并校验 534 个唯一 ID 及来源和派生文件哈希。六个完整采样足迹的标高中位差绝对值超过 1 米，需进一步核查模型和场地。本次筛查未改变地形、碰撞、运行场景或等级。变更仅在本地，未发布。

## 2026-11-23 - Carson 东立面分格窗与室外 L2 台账（本地）

- 依据 Carson 调查照片及窗型说明，为东立面上部 16 组窗增设偏心横档，保留原有构件并更新三处资产哈希。核对了 534 个建筑 ID 和 13 个室外资产组，并采用上游等级说明。Carson 整体外部仍为 L1，待进一步细化与审核。
- 通过 192 项 JavaScript 测试、格式、生产构建、资产与覆盖文件哈希检查，以及 Carson 浏览器测试。目视核对前视和斜视截图，绘制次数、视点、建筑选择、采样碰撞和入口数据一致。独立覆盖层 GLB 回读后网格属性相同。变更仅在本地，未提交、推送或部署。

## 2026-11-16 - 手机建筑卡片滚动（发布候选）

- 长建筑资料可在屏幕范围内滚动，竖屏和横屏均可通过触摸滚动并使用进入按钮。本次基于 main 上更新的地标及固定人物成果整合，先前本地工作文件另行保留。
- 已验证 191 项 JavaScript 单元测试、Vite 生产构建、格式检查及 390×844、844×390 两种尺寸的触摸浏览器回归。此前 main 的完整浏览器 CI 存在多项超时及交互失败，本次定向测试不能证明完整测试集已修复；推送后仍需核实发布和部署。

## 2026-11-03 - 资产精细化清单（本地）

- 新增可维护清单：534 条建筑外部、534 条待创建的独立内部，以及 13 条现有环境、道具、共用室内和角色动物条目。按用户基线，Knight 外部为 2 级，其余现有资产为 1 级；未创建的内部不评级。3–5 级等待用户标准。
- 已核对唯一 ID、内外部建筑 ID 与 manifest 的对应关系、状态等级和证据路径。清单仅在本地，未提交、发布或修改模型。见[清单](docs/asset-refinement-inventory.md)。

## 2026-11-03 - Knight Library 北立面细化（本地）

- 保留建筑 ID、校园位置、主要体量与现有 Architectural Toon 配色，细化双入口、窗上题板、层间装饰和檐口。参考资料与推测尺寸见[细化说明](docs/knight-refinement.md)。
- 使用 Blender 4.5.15 重建试点及校园扩展层。扩展审计通过：534 个唯一建筑 ID，未嵌入照片。已检查单体渲染，42 项预览单元测试通过；本地浏览器中检查了校园位置、朝北立面和卡通材质，控制台无警告或错误；未测试硬件性能。现有示意树木遮挡了部分建筑。本地更改，未提交或发布。

## 2026-11-01 — 发布确认：0.13.0 已部署并通过匿名线上核验

- 实现 [ba2aeb8](https://github.com/williamQ96/open-campus-uo/commit/ba2aeb8a8649023973990274e3e5b51f835ba4a5) 已推送，[GitHub Pages 部署](https://github.com/williamQ96/open-campus-uo/actions/runs/41349051268) 成功。[线上地图](https://williamq96.github.io/open-campus-uo/) 匿名 HTTP200，iteration16，534 入口。
- 线上卡片／精确占位文字／标签隐藏、本体悬停与点击、无 hero 的 Overview 教室且无角色／室外GLB请求、返回位置／构图精确恢复、普通 E 进入有 hero 的第一／第三人称教室、390px 手机拖拽走／满拖跑／取消、无 Run 按钮／页面溢出均通过，零页面异常。校园／地面／教室三个线上 GLB 哈希与本地一致。[生产证据](data/metadata/release-v013-verification.json)，诊断截图仅留本地。
- 发布锁固定干净上游 16e754a（pipeline0.12.0／模板0.4.0），[上游CI](https://github.com/williamQ96/open-geospatial-to-3d-reconstruction-pipeline/actions/runs/41348974431) 全部通过。下游来源／图片／资产／地理／地面审计成功。本记录时[完整下游浏览器工作流](https://github.com/williamQ96/open-campus-uo/actions/runs/41349051286) 仍在运行，其格式／JS／构建步骤已通过，完整浏览器回归尚未结束，不声称远端完整套件已通过；本地历史专项证据单独保留。
- 本次仅文档／证据确认，[skip ci] 不改变运行时／资产／部署；旧待发布／本地条目保留原采集上下文。开发日志仅下游，方法日志仅上游，附件与本地诊断排除上传。

## 2026-11-01 — 发布批次：Open Campus: UO 0.13.0

用户授权上下游累计两批推送并部署 Pages。本版合并 iteration15 手机拖拽走跑、534 推断入口、可导出通用教室与独立世界／GPU 生命周期，以及 iteration16 Overview 卡片、无 hero 观察教室和轻微悬停。共享运行时固定到干净上游 16e754a918e87d77cebc8e511e5932191f8d4924（pipeline0.12.0／模板0.4.0），dirty=false；旧模型生成、phase15/16 本地记录与重建 pin 均保留原溯源。本地 34 上游 Python、双方各42 JS、上游完整17例浏览器及下游搜索／室内／卡片／手机／导航／地标专项通过。源模型／地理几何保留，新原创教室 GLB 已登记。本记录准备发布，部署后补录 Actions 与匿名线上核验。开发日志／美术／证据仅在下游，通用方法在上游，附件与本地截图／trace 不上传。

## 2026-11-01 — 本地待发布 iteration 16：Overview 建筑卡片、观察教室与悬停

- Overview 点击标签／建筑本体或搜索选择，打开单张建筑锚定卡片：顶部名称，中间精确占位 to be fill，底部 Enter，附关闭按钮。只隐藏该栋普通标签，关闭或切人物视角后恢复；其余标签／避让、世界锚点、搜索构图、手机横竖屏和人物模式原选择面板保留。
- Overview 的 Enter 用显式 URL 模式打开纯观察教室：打开天花板、Overview 旋转／平移／缩放，不创建室内 hero／请求 hero 模型。室外 hero 保留原校园位置，返回恢复原位置与构图。Follow／First-person 门口进入仍有可玩的三视角教室。沿用独立世界／GPU 释放边界，不添加隐藏常驻校园。
- 鼠标悬停给独立建筑轻微 emissive 提亮，选中更强且持续，清除悬停不清选择。合批背景按稳定轮廓 ID 和边界容差解析，仅画该栋源轮廓提示以保持合批。每 80 ms 最多处理一次待拾取鼠标位置，拖动／弹窗跳过，移出清除，触摸不产生 hover。不降低画质、不重建地理或美术资产。
- 验证：34 上游 Python、双方各 42 JS、上游完整浏览器 17 例，双方格式／构建通过。下游专项首轮 7/9 通过，两处仅为测试使用动态 :visible 定位器及假设背向镜头的标签可见；改用稳定 ID／搜索面向后，卡片／悬停／手机／观察进入 3/3 通过，搜索／普通室内 6/6、导航／地标／材质 4/4 通过。原生 UO 检查确认 Chapman Hall 卡片文字、标签隐藏、heroPresent=false／player=null／原 outsidePlayer 保留、无角色模型请求、室外位置／构图精确恢复、零页面异常。[证据](data/metadata/phase16-verification.json)、[设计](docs/zh-CN/interiors-mobile.md)。截图保留本地 artifacts；既有 Vite 共享代码体积提示不变，不声称手机 FPS。
- 归属／状态：通用实现与卡片／观察／悬停方法在本地上游独立记录，iteration16 与本项目日志仅留在下游。43 个托管文件哈希与上游一致，dirty=true 如实表示未提交。本批及上一批本地改动未提交／未 push／未部署；线上 0.12.0 及历史模型／参考证据保留。本地 http://127.0.0.1:5173/。

## 2026-11-01 — 本地待发布 iteration 15：手机拖拽调速与建筑室内

- Follow／First person 下半屏拖拽连续控制停止、行走至 4.6 m/s 跑步（6 px 死区／48 px 满幅），上半屏独立转向；取消独立 Run 按钮。实际位移决定步态，步声继续按距离匹配；键盘／Shift／跳跃和触摸取消保留。
- 534 个建筑记录均有原创绿金推断门，534 接近点均通过现有建筑轮廓碰撞检查。三视角鼠标点门或触摸进入，人物模式靠近可 E／Enter。全部先共用原创推断的 24 × 18 m 教室：15 套桌椅、讲台、黑板、窗、天花板、家具碰撞与出口；保留三视角、移动与音频，Overview 隐藏天花板。这不是实测入口、无障碍条件或真实 UO 平面图。
- 动态校园／室内入口、整页导航、pagehide 显式释放渲染／GPU 资源和 BFCache 重建，保持单一活动世界。生产预览室内不请求室外 GLB 或校园代码 chunk。session 记录恢复室外位置、人物朝向、镜头构图／模式、密度／晃动／显示／声音；存储无效／禁用安全回到默认出生点。导航、选择、NPC 轨迹、beta／开发者状态重新开始。稳定 ID 门位覆盖可用于后续逐栋校正与独立室内精细化。
- 原创教室 GLB 162,700 字节、10 mesh、无内嵌图片，SHA-256 397a9825a4efe1c2d9136f80c2b9ef056254148b9c023ccbcbb4485ed450489e，已登记为 CC BY 4.0；参数化代码／导出脚本 Apache-2.0。无新增照片或第三方资产；既有校园／地面模型与溯源不变。通用实现与设计已回流本地上游并独立记录方法日志，具体资产／证据及本开发日志仅在下游。
- 实测：上游 34 Python、双方各 40 JS、格式／构建通过。上游完整浏览器在新增禁用存储例前 13 例通过，再通过最终室内专项 4 例。下游完整首轮 27/28 通过，唯一失败为写死旧 iteration14 的反馈测试，已改读当前配置；手机／音频／反馈／室内专项 10/10 通过，最终含禁用存储的室内 4/4 通过。当前全部 29 例分批覆盖，不声称新跑过一次完整 29 例。23 资产、534 建筑身份、70 路径／20 固定点、地面高度审计通过。生产预览证实位置／模式精确恢复，Low 密度／No 晃动／静音保留，室内无室外 GLB／校园代码请求、无页面异常。[设计说明](docs/zh-CN/interiors-mobile.md)、[验证记录](data/metadata/phase15-verification.json)。既有 Vite 共享代码体积提示保留。
- 最后调整：进入时人物朝向黑板，Follow 镜头高度保持在天花板内；调整后下游 E 进入／返回专项通过，格式／构建仍通过。
- 状态：仅本地未提交，未 push／部署，线上仍为 0.12.0。41 个托管文件与上游逐字节一致，viewer lock 以真实基线记录 dirty=true；保留历史重建证据及用户附件。本地 http://127.0.0.1:5173/ 可体验。

## 2026-10-31 — 发布确认：0.12.0 已部署并匿名核验

- 实现 [f26e5a5](https://github.com/williamQ96/open-campus-uo/commit/f26e5a511b471ad9095baeebb62be863a1011ca3) 已推送，[Pages](https://github.com/williamQ96/open-campus-uo/actions/runs/41277741074) 成功。[线上](https://williamq96.github.io/open-campus-uo/) 匿名 HTTP200，iteration14、Overview near32米、有骨骼角色、18组云、Mid29实例、雾缓存关闭。
- 搜索、三视角、No密度、Beta启退、390px无溢出通过，JavaScript零错误。34,638,580字节校园模型和9,630,380字节地面均与本地SHA一致。[线上证据](data/metadata/release-v012-verification.json)。
- 固定干净上游64ed0a2，[上游检查](https://github.com/williamQ96/open-geospatial-to-3d-reconstruction-pipeline/actions/runs/41277680207)通过，下游素材／地理／地面核验通过。本记录时[完整下游浏览器工作流](https://github.com/williamQ96/open-campus-uo/actions/runs/41277741143)为 in_progress／等待最终结果；本地完整24项已通过，不把未完成的远程检查称作成功。
- 本证据跟进仅文档，使用[skip ci]，不改运行代码／资产／部署。旧本地条目保留原状态，发布状态以本确认更新。开发日志只下游，方法上游；附件和trace不上传。

## 2026-10-31 — 发布批次：Open Campus: UO 0.12.0

用户授权累计改动一起 push 并更新 Pages。本版合并 12–14 批：屋顶、seed 语义活动、开发工具、Zombie School／重启、天空／云／地面、晃动滑块、行人绕行与深度／不降质 CPU 修复；静态雾缓存关闭。运行代码同步到干净上游 `64ed0a21898d8f156bc8657595a5407629491bb1`（pipeline0.11.0／模板0.3.0），dirty=false；历史几何与本地测量保留原真实来源。上游34 Python、两边各35 JS、上游9／下游24完整浏览器、格式／构建及素材／地理核验已通过。本提交准备发布，部署成功和匿名访问结果完成后另记。开发日志／资产只在下游，方法在上游；排除用户附件、trace、原始大数据与 Blender 备份。

## 2026-10-31 — 本地待发布迭代 14：远景闪烁与不降质渲染评估

- **诊断／修复：**同一镜头在 near=0.08 米复现浅色屋顶条纹，只改为 16 米即可消除。查看器依据静态地图包围盒、8 米余量、盒外距离十分之一及向下二次幂量化自适应 Overview near，上限 64 米，初始校园视图为 32 米；Follow／First person 及盒内仍为 0.08 米。保留屋顶／铺装材质、几何、FOV 与 far。
- **默认优化：**63 个世界坐标标签使用独立小 CSS 场景，缓存 184 静态节点变换，小地图输入不变则不重画，坐标文字不变则不替换。活动角色、标签投影／固定／更新频率、路径失效、三视角、抗锯齿、像素比例、光照与人口均保留；不重建资产、不减面。
- **评估：**RTX5090 原生无头 Chrome 旋转标签 CPU 0.334→0.191 ms，约减少 43%；渲染提交 1.405→1.249 ms。统计网格顶点 1,585,723、稳定帧 947,049 三角面／229 绘制保持一致，像素比例不变。CPU 限速／DPR2 压力测试也降低标签开销。原生已近 120Hz 上限，不能称整体 FPS 提升 40%，也不等于内置浏览器或手机保证；独立原生环境未复现所报内置浏览器明显掉帧。
- **默认未采用：**静态雾缓存的 Toon／PBR 对照均仅一个像素一条通道差 1，但多次 GPU 收益小且不稳定，增加 5,166,728 字节属性、CPU／GPU 副本及载入计算。UO 明确 cache_static_haze=false，默认额外缓存顶点／属性为零；保留实验与精确记录，不称通用提速。
- **验证：**上游 34 Python／35 JS、下游 35 JS 通过；完整浏览器上游 9／下游 24 项通过。两边格式／生产构建通过；22 资产文件、17 图源、534 建筑身份核验通过。GLB／Blender／图源及旧证据不改，运行哈希与上游一致且 dirty=true。见[报告](docs/zh-CN/overview-performance.md)与[验证](data/metadata/phase14-verification.json)。保留 Vite 原大包提示。
- **归属／状态：**通用深度、缓存和按证据选择实验的方法进入上游本地方法日志；校园测量、截图、iteration14 与开发日志只在下游。仍未提交／push／部署，两边基准与线上不变。没有公开 profiling API 或新增统计，检查引用只注入独立测试页。

## 2026-10-31 — 本地待发布迭代 13：天空、晃动、绕行、重启与地表

- **行为：**蓝色渐变天幕、18 组合并柔边方块云，尊重系统减少动态效果。第一视角改成 No／Low／Mid／High，默认 Low；垂直幅度上限 0／3／6／10.5 毫米，侧向同比、无滚转，不改脚步和骨骼相位；系统减少动态效果优先置零。
- **碰撞恢复：**步行学生先等待，再于内缩的人行铺装中尝试绕行，按正常速度回归原固定路线。扣除孔洞、建筑和车行面，缓存高度、统一接触余量，每帧最多一个规划请求；空间不足继续让行，不跨生境脱困。
- **僵尸恢复：**考虑高度的接触只触发一次并暂停。UI 下方盖 30% 黑色场景遮罩，上方居中 You are dead；Escape 不能跳过。Restart 重载原面向 EMU 的 T 字路口与新开页面默认值，包括 Overview、Mid 密度、Low 晃动、Beta／开发者关闭。
- **地表开发：**归档第二张公共领域 USDA NAIP 参考，覆盖完整 2 × 2 公里，两幅源图均为 2024-06-08。平滑大范围颜色后推断草地、建筑周边、城市混凝土／沥青并加原创磨砂颗粒；日期、范围、许可和哈希留在图片库，Google 截图仅说明区域。新增独立可编辑地面 Blender 源及无照片纹理 GLB，增加 9,630,380 字节／320,000 三角面。保留原地形用于物理／检查，只绘制一层完整底面，解决重复底面深度闪烁。本批不改原道路或 534 建筑身份。
- **验证：**上游 34 Python／31 JS、下游 31 JS 通过；上游 8 浏览器、下游完整 21 浏览器项通过，再通过 2 个新增地面／材质／手机死亡窗用例。两边格式和生产构建通过。资产 22 文件、图源 17 张、语义路线 70／点位 20、建筑 534 通过；新底面相对原高程的最大浮点导出差 0.00000376 米，无嵌入照片纹理。见[本批说明](docs/zh-CN/phase13-environment-comfort.md)与[证据](data/metadata/phase13-verification.json)。保留 Vite 原大包提示，未宣称真实手机 FPS。 最后将遮罩与标签置于同一场景层，随后 4 个消费者浏览器项通过，并重新生成两边构建。
- **归属／状态：**通用环境、舒适度、绕行与终止恢复约定在上游本地维护，独立写方法日志。图片、分类、Blender／GLB、截图和开发日志只在下游。第 12＋13 批仍本地未提交、未 push、未部署，基准提交与线上页面不变，运行模板锁如实为 dirty。

## 2026-10-31 — 本地第 12 阶段：步态 bugfix、屋顶、语义模板与 Zombie Beta

- **Bugfix：**声音与模型改为真实位移驱动的同一步态相位。步行／跑步 1.7／4.6 m/s，落脚间距 0.95／1.5 米，普通步行约每秒 1.8 次，避免原来每秒超过 4 次的节奏。采样实际 GLB 的 65 个姿态，配置 0.15625 循环的落脚偏移，来源哈希及标记见 `data/metadata/gait-calibration.json`。第一视角最大垂直 3 毫米、侧向 1 毫米、零滚转，仍可关闭并尊重减少动态效果。手机增加按住 Run，松手／重置取消，便于跑离僵尸。
- **屋顶 dev：**534 个身份均有明确推测语法：坡顶／金属／瓦／石板，或平顶／女儿墙／分缝／采光与设备；外围预算更低。地标保留已有几何并处理屋顶颜色／浅构件，不宣称新照片证据。新源 `assets/roof-refinement/eugene-campus.blend` 保留 534 个独立建筑，旧源不变；重新打开确认没有使用旧灰色 roof 材质。GLB 仍 93 个语义网格，由 25,382,236 增至 34,638,580 字节，明确承担几何与下载成本；成功导出临时文件后原子替换。
- **路径 dev：**70 条预编译固定路径（14 人行、8 行车、40 草地、8 树上）及 20 个停车点位，对实际铺装／植被掩膜审核，不回退其他类别。归档旧活动 v1，新活动 v2 缓存高度和原始转角，导航保持 v1。树锚点存配置，无需忽略目录中的中间文件即可重建完全相同的活动数据。
- **模板 dev：**共享基础素材，仅生成当前实例；Mid 29、High 目标 74、No 零，实际销毁资源而非隐藏高档池。按版本化 seed 重放学生 m/f 形象、截断正态身高、连续肤色、六发型／五背包／颜色／速度及走跑状态；车辆、骑行者、松鼠也有变化。头发和背包按附着点合批；普通 NPC 每帧不再分类建筑和地形，不承诺未测的硬件 FPS。
- **开发入口：**About → Developer mode 默认关，点击无遮挡 NPC 查看／复制模板、seed、属性、路径／点位和当前状态；关闭入口或移除对象清空面板，Beta 怪物也可检查，保留未来扩展入口。
- **Beta dev：**Beta functions 与 Settings／About 一级并列。ZOMBIE SCHOOL!!! 主动开启，保存／恢复原密度，开启时销毁普通 NPC 和道具，在 160 米范围空地尝试生成 28 个统一原创 Q 版怪人。12 米圈内以 0.45 m/s 游荡，≤30 米吸引、2.2 m/s 追逐、>60 米脱离并重设中心。共享几何／材质，保留碰撞、限频绕障、对话框暂停和退出销毁；未加入攻击／伤害。
- **验证：**上游 34 个 Python、26 个 JS，下游 23 个 JS 通过；完整浏览器回归上游 6、下游 19 个通过，实际骨骼偏移校准后又通过声音专项。两侧格式及构建、20 个资产、16 张原参考图、语义路径／点位和地理不变量审核通过。检查屋顶、六种人物发型／背包、怪物和开发面板。首次触屏测试错用了 CDP 释放触点，纠正测试后原生松手检查通过。Vite 原有大分包提示仍在，未做实体设备 FPS 结论。
- **回流／状态：**通用编译器、seed 模板、步态偏移、开发入口、Beta 生命周期与 Zombie 模板已在相邻上游本地实现并写中英文方法；校园配置、资产和开发日志仅在下游。未提交、未 push、未部署，下游基于 `30b20091909811ffd003960bb5ddf4260b0b3c42`、上游基于 `c02f6cd3098dcff2635f4d9a347f9308639bc1f3`；模板锁 `dirty: true`，正式版本／网站保持不变。见[阶段说明](docs/zh-CN/phase12-npc-beta.md)。

## 2026-10-31 — 发布确认：上下游已 push，Pages 已更新

- **在线网页：**[Open Campus: UO](https://williamq96.github.io/open-campus-uo/) 已更新，无需登录。已部署实现为 [`b6a9cc54d8beac7a19574601faf4f94381d3afcb`](https://github.com/williamQ96/open-campus-uo/commit/b6a9cc54d8beac7a19574601faf4f94381d3afcb)，应用版本 0.11.0。
- **上游：**通用实现 [`6b15ce8`](https://github.com/williamQ96/open-geospatial-to-3d-reconstruction-pipeline/commit/6b15ce8878051dbbd0928d4332f507e6a5df4780) 与方法论发布记录 [`c02f6cd`](https://github.com/williamQ96/open-geospatial-to-3d-reconstruction-pipeline/commit/c02f6cd3098dcff2635f4d9a347f9308639bc1f3) 均已 push。干净的运行时锁有意指向实现提交，后续方法记录仅改文档。
- **GitHub 检查：**[上游实现](https://github.com/williamQ96/open-geospatial-to-3d-reconstruction-pipeline/actions/runs/41264186786)、[上游记录](https://github.com/williamQ96/open-geospatial-to-3d-reconstruction-pipeline/actions/runs/41264324084)、[下游检查](https://github.com/williamQ96/open-campus-uo/actions/runs/41264257199)、[Pages 部署](https://github.com/williamQ96/open-campus-uo/actions/runs/41264257127) 全部成功。已提交实现通过全部 16 个下游浏览器用例，以及资产／媒体／地理不变量审核。
- **线上实测：**匿名 HTTP 200、3D 场景就绪；25,382,236 字节校园 GLB 的 SHA-256 与本地一致。Mid 有 29 个活动／道具碰撞体，含 8 只松鼠；No 清空。三视角、建筑搜索与反馈窗口可用。音乐、脚步和松鼠文件与本地完全一致。390px 窄屏无横向溢出，无页面 JavaScript 报错。没有创建真实反馈 Issue。见[结构化发布证据](data/metadata/release-v011-verification.json)。
- **归属与来源：**项目开发及部署记录仅在本下游；上游只存方法论记录。历史重建／艺术来源哈希与真实生成状态保留；聊天附件和 Blender 备份未上传。
- **补记提交：**本次最后补记与当前状态文案仅改文档，不改变已测试上线代码；提交以 `[skip ci]` 避免对发布证据重复整套测试，上述实现和部署结果均对应明确的已测试提交。

## 2026-10-31 — 发布批次：Open Campus: UO 0.11.0

- **范围：**合并发布此前本地批次：固定步行导航起点；照片规律驱动的地标／校园细化、534 个风格化建筑及外围雾化；四档密度、开放松鼠与碰撞；音乐、实际地面位移脚步、支持减少动态效果的第一视角轻微晃动；下游 GitHub 反馈草稿。保留三视角、搜索、小地图、导航与手机操作。
- **归属：**开发日志与校园资产仅在下游；通用方法、模板与方法论记录进入上游。聊天附件、测试产物和 Blender 备份文件不上传。
- **上游锁：**通过哈希校验同步至干净的上游提交 `6b15ce8878051dbbd0928d4332f507e6a5df4780`（pipeline 0.10.0，模板 0.2.0），运行时锁如实为 `dirty: false`。历史生成锁、模型哈希及艺术层生成时的 dirty 记录保持原样，不假装重新生成。
- **验证：**发布前上游 32 个 Python、上游 19／下游 16 个 JS、格式与构建及资产／媒体／地理不变量检查通过；实现批次完整浏览器回归为上游 4、下游 16 个用例。GitHub Actions 将检查已提交文件并构建部署静态站点；完成后另记线上验证。
- **状态：**用户已授权这几批一起 push 并更新网页；上游实现已 push，本下游提交准备 Pages 发布。此前仅本地条目作为历史保留，确认上线状态见后续部署记录。

## 2026-10-31 — 本地第 11 次待发布迭代：密度、松鼠、声音与反馈

- **行为：**两组开关合为 No / Low / Mid / High，默认 Mid。No 清除移动 NPC、固定道具及碰撞体，保留角色与地图。增加开放松鼠模型、估计的固定路线和停顿；按类别设置胶囊体，角色分步检查，NPC 停止让行。目标数量受可用空间影响。
- **资产：**保留 Innerscene CC0 松鼠原始 GLB、IntelligentGene / Another Page Studio 的 CC0 Overworld (BGM) MP3、来源许可与哈希。改编松鼠为 900 三角面、单材质、无图片依赖的 93,480 字节 GLB，保留 Blender 源并清理未使用的导入材质和图片。脚步为原创确定性合成 WAV，CC0。About 和 NOTICE 同步署名，原始 CC0 不改协议。
- **声音／行走：**Directions 旁主声音按钮默认开；受浏览器自动播放限制时首次交互重试，后台暂停。第一和第三视角脚步依据真实地面位移；静止、受阻、空中、总览和对话框时停止。第一视角轻微晃动不改变角色和导航坐标，支持设置关闭与系统减少动态效果。
- **反馈：**按用户确认使用 GitHub 登录后确认创建。内容必填，标题与坐标可选；缺省标题含 UTC 草稿标识及迭代号，坐标默认空。预填本项目 Issue，反馈者在 GitHub 登录确认；保留草稿、弹窗备用链接、长内容复制，不宣称网页已创建，不发送内容或坐标到统计。未创建测试 Issue。
- **回流：**通用密度、碰撞、资产／音频配置、行走反馈与 Issue 草稿在上游模板实现并同步；上游中英文记录尽早白膜交互、中等精度、来源与推测结合、用户反馈和主动细化的循环。校园素材、路线和开发日志仅在下游。
- **验证：**下游 16 个 JS 单测、全部 16 个浏览器用例、格式及生产构建通过。上游 32 个 Python unittest、19 个 JS、4 个合成场景浏览器用例、格式与构建通过。19 个资产文件、16 张参考图、534 个建筑的地理不变量审核通过。重新打开 Blender 核验单个 900 面网格且无图片材质依赖；音乐原件与运行副本一致。验证四档 0/7/29/74 个碰撞体、No 清空、音频开关、实际位移脚步、减少动态效果、可选坐标反馈及 320px 窄屏。原三视角、双指手机操作、搜索和固定起点导航保留。测试使用 Chrome/SwiftShader，不代表实体手机性能；Vite 原有大分包提示仍存在。
- **证据：**[交互说明](docs/zh-CN/ambience-feedback.md)、[资产档案](data/asset-sources/campus-life/README.zh-CN.md)、新增单测和浏览器用例；本次未重建校园建筑与地理源二进制。
- **状态：**仅本地、未提交、未 push、未部署。下游基于 `7c6558d9272b315afad94d234db4778bc0f55d95`，上游基于 `0361592966089072333ce3bf6eea22772c5d3079`；模板锁保持 `dirty: true`。第 11 次迭代为本地反馈标识，并非已发布的软件版本。

## 2026-10-31 — 本地待发布批次：校园与外围背景分层细化

- **需求：**继续既有卡通建筑画风，从照片提炼规律而非照片级复刻；低成本升级外围白模，保持建筑坐标和道路／街区规划。
- **模型：**保留旧试验区源文件，用新归档的两张 CC BY 4.0 原照细化 Gerlinger Hall／Annex，并补充 Knight Library、EMU、Johnson Hall 的浅构件。534 个记录全部加入风格化外观，艺术重点区 135 个、背景 399 个；类型／配色／屋顶按稳定 ID 固定随机，原坐标、轮廓和高度记录不变。
- **景观：**保留原 300 棵航片线索引导的树，新增 300 棵明确标注为推测的树及校园草地，不声称使用了新航片提取。
- **维护与导出：**新 Blender 源保留 534 个独立建筑对象，共 542 个源网格；仅导出时把 470 个匿名 ID 合并为 21 个网格，运行 GLB 共 93 个网格，约 25.4 MB，无嵌入照片。旧精细源文件与旧模型保留。
- **浏览器：**默认开启固定区域的外围雾化、降饱和与淡色滤镜，重点区清晰；可用 Background haze 开关对比。顶点计算与高度场偏移元数据降低重复计算。保留全部交互、NPC／道具开关及上一条的固定导航起点。
- **证据：**[照片与许可](data/metadata/campus-expansion-photo-evidence.json)、[逐建筑审计](data/metadata/campus-expansion-audit.json)、[说明](docs/zh-CN/campus-expansion.md)。素材登记现有 16 项批准记录；二进制逐字节校验，文本原始 hash 外补 LF 标准化 hash，处理跨平台换行。
- **目前验证：**上游 32 项 Python、15 项 JS、4 项浏览器测试通过；下游 12 项 JS、全部 13 项浏览器测试及格式／构建通过。地理身份、旧源文件、素材许可／校验及零嵌入照片审计通过。最后再次检查按建筑独立保存的 Blender 源。
- **最终导出检查：**重新打开保存的 Blender，确认 542 个源网格及 534 个独立且唯一的建筑对象。最终 GLB／源文件校验值与全部运行时身份审计通过；针对最终导出再次运行的 13 项下游浏览器测试全部通过。共享运行时代码与本地上游文件、如实标记 dirty 的版本锁一致；HEAD 和跟踪版本未变。
- **范围与状态：**具体项目记录只在本日志；通用分层方法、算法、显示与验证实践记入上游方法论日志。下游基线仍为 `7c6558d9272b315afad94d234db4778bc0f55d95`，上游基线仍为 `0361592966089072333ce3bf6eea22772c5d3079`。全部本地未提交，未 push、未部署；运行时及新艺术层如实标记本地方法版本未提交。

## 2026-10-31 — 本地待发布批次：固定步行导航起点

- **原因：**蓝色起点跟随角色移动，视觉不舒适。
- **行为：**第一人称／Follow 在点击 Start route 时保存 A；之后行走不重算、裁短路线，也不移动蓝色圆点。角色与小地图定位点、白色箭头动画及到达检测继续更新。
- **视角：**第一／第三人称之间切换保留同一起点。Overview 的手动 A 独立保留，返回步行模式恢复原起点。再次 Start route 从当前位置开始新路线；Clear 或重选端点重置起点。
- **界面：**活动路线的英文 A 文案改为 “You · fixed starting point”；同步修正文档。
- **验证：**导航／活动专项浏览器测试 **3 项通过**，覆盖两种步行视角各移动超过 6 米后整条路线不变、视角切换、重新开始与 Clear。后续检查结果完成后补记。
- **完整检查：**下游 **10 项 JS 测试、全部 13 项浏览器测试**通过，覆盖手机触控、搜索与跳跃回归，格式检查及生产构建通过。上游共享模板 **12 项 JS 测试、4 项浏览器测试**及格式／构建通过。本地运行时代码与版本锁、上游文件校验一致。两个仓库 HEAD 和跟踪版本仍为上述基线，没有 commit、push 或部署。
- **日志：**从本条开始持续记录。先前工作保留在[校园活动／导航说明](docs/campus-life-navigation.md)、[视觉细化记录](docs/visual-refinement-v0.7.md)等现有文档。
- **状态：**下游基线 `7c6558d9272b315afad94d234db4778bc0f55d95`，上游基线 `0361592966089072333ce3bf6eea22772c5d3079`。本次为本地未提交修改，**没有 push 或部署**，等待与下一批一起发布。
- **版本锁：**本地 viewer lock 如实标记 `dirty: true`。下次获准发布时，先提交上游，再同步到干净版本并验证；历史地理重建与艺术模型生成的版本锁保持原有来源。

## 2026-11-03 — 自行车道具细化（本地，未发布）

细化通用自行车的镂空轮圈、辐条、座管、曲柄和踏板，保留原有布置与路线；重新导出运行时 GLB 和额外的可编辑 Blender 候选文件，保留原 Blender 文件。PROP-03 仍为 1 级；滑板车、骑姿比例和校园场景内审查仍待完成。生产构建、顶点有限值检查及独立浏览器近景检查通过，见[详情和证据](docs/bicycle-refinement.md)。共享 viewer 锁文件仍记录原 props 源文件，后续升级时需协调。

## 2026-11-03 — 环境资产批次（本地，未发布）

恢复现有推断地表图层的场景引用；为通用车辆增加轮毂、皮卡货斗，并细化滑板车。自行车已在校园场景中检查。保留共享 viewer 上游基线，并单独记录可校验的下游覆盖。生产构建、42 项单元测试、有限顶点检查、本地浏览器检查与覆盖哈希检查通过。重建脚本可能再次覆盖地表元数据；逐项实地核对及其他清单工作仍待完成。[证据](docs/environment-batch-2026-11-03.md)。

## 2026-11-03 — 植被净空筛查（本地，未发布）

新增可复现的保守二维树木与建筑轮廓筛查：树干中心均不在候选轮廓内；试点区域 7 棵树冠需进一步检查，扩展区域无候选。这不是三维相交检查或现状树木调查，没有修改几何或等级。已保存两处探索视角，见[方法和候选记录](docs/vegetation-clearance-audit.md)。恢复后的现有地表也通过完整检查（160801 顶点、320000 三角形，地形坐标保留）。

## 2026-11-03 — 云层形态细化（本地，未发布）

调整现有程序云团的尺度、方向和分块，保留合并网格及减少动态效果设置。ENV-07 仍为 1 级，季节和校园场景视角检查仍待完成。生产构建、42 项单元测试以及云层漂移／减少动态检查通过；见[前后对比](docs/sky-refinement.md)。下游天空文件哈希与上游 viewer 基线分开记录。

## 2026-11-03 — 环境资产排查与来源（本地，未发布）

记录了植物、台阶、铺装、家具和共用教室的场景视角，并检查推断入口与校园活动数量。Knight 示意台阶受到植被遮挡；完整重建试点资产可能覆盖地标细化，因此需隔离网格后修正。仅更新本次道具的来源清单大小、哈希和许可。完整资源检查现停在既有 campus-expanded GLB 与 roof Blender 哈希不一致，属于其他地标工作，未覆盖其记录。见 [13 条排查](docs/environment-triage-2026-11-03.md)。等级未变。

## 2026-11-03 — Knight 树木隔离修正（本地，未发布）

通过固定来源的运行时顶点修正与独立植被 Blender 候选文件，将一棵推断针叶树移出示意台阶。未重写建筑组合 GLB 或屋顶 Blender；修正前原子核对 68 个来源位置及 204 个拆分顶点，对照未发现其他植被顶点位置变化。校园场景检查、生产构建及 43 项单元测试通过。灌木仍有遮挡，入口并非现场测量；见[证据及重建限制](docs/knight-vegetation-correction.md)。

## 2026-11-03 — 配套灌木修正（本地，未发布）

通过第二个固定来源修正，将与先前 Knight 树木配套的推断灌木同步移开。隔离 Blender 对比显示仅 68 个树木顶点和 63 个灌木顶点平移，网格拓扑数量不变。浏览器检查、生产构建及 43 项单元测试通过；其余植物与真实通行仍未核实。[证据](docs/knight-vegetation-correction.md)。

两处 Knight 修正后的最终验证：完整校园加载与移动浏览器回归通过；灌木后续修正前校园／室内 9 项浏览器测试通过。完整 32 项浏览器运行因后续工作中断，未声称通过。覆盖记录与地表检查通过；全局资源检查仍报告先前地标资产哈希不一致。

## 2026-11-03 — 地标来源与环境重建保护（本地，未发布）

依据先前 Knight 构建记录、配置与审计中的哈希和大小、通过的扩展审计以及 Knight Blender/GLB 顶点零距离对比，更新两条过期来源记录并保留旧哈希；27 项开放资源检查通过。校园美术构建器现暂存 Blender 与 GLB 输出、核对现有环境资产，在 GLB 完全一致时保留地表和固定来源的植被补丁引用；补丁不匹配时在替换前停止。5 项保留逻辑测试通过；隔离 Blender 实际重建保留地表和两个补丁，模拟来源不符及现有资产不符时在替换前停止。其他重建路径和多文件事务不在该保护范围。见[来源记录](docs/landmark-provenance-2026-11-03.md)及[重建说明](docs/zh-CN/campus-expansion.md)。

## 2026-11-03 — 清单状态代码对齐（本地，未发布）

将 UO CSV 的状态代码统一为母仓库模板的 `existing`（现有）和 `planned`（待创建），中文说明保留共用教室回退的解释。逐行比较 1081 条记录，ID、等级及其他字段均未变；母仓库结构校验通过。该检查不验证资料真实性或质量等级。

环境修正后的最终回归：工作区副本使用本地 Chrome/SwiftShader 运行的 32 项浏览器测试全部通过，补完此前中断的测试。43 项 JavaScript 单元测试、5 项重建保留测试、27 项开放资源检查、地表与校园扩展审计、覆盖哈希及母仓库清单结构校验也均通过；不代表硬件性能测试。

## 2026-11-03 — 植被三维相交排查（本地，未发布）

新增可复现的只读 Blender BVH 检查，将此前 7 个二维候选逐一与对应手工建筑网格比较：3 棵出现表面相交（Knight 两棵、EMU 一棵），4 棵在此有限测试中未发现相交。原台阶树与 Knight 相交，修正候选未相交。未再移动其余树木：粗略净空候选约在 26–30 米外，需更好的资料和位置复核。[证据及限制](docs/vegetation-clearance-audit.md#read-only-3d-follow-up)。等级不变。

## 2026-11-03 — 航拍复核与骑手连接（本地，未发布）

对照已归档的 2024 年 NAIP 航拍及获许可的 Knight／EMU 照片检查三棵相交程序树；将位于当时开阔草坪／铺装边缘的一棵 EMU 示意树隐藏，未作 26–30 米的臆测迁移。两棵 Knight 树因树冠密集和遮挡仍待核实。原始组合 GLB 仍含 600 棵程序树，运行时显示 599 棵；新增固定来源的可撤销修正、独立可编辑候选及重建保护。调整通用自行车／滑板车骑手，使采样身高下手脚保持接触。集成前生产构建、45 项 JS 单元测试、6 项相关浏览器测试、6 项重建保留测试、隔离 Blender 构建和网格对比通过。证据与局限见[环境细化记录](docs/environment-refinement-2026-11-03.md)。等级未变。

环境恢复连接后的集成验证：先核对全部候选及目标哈希，仅执行一次写入。生产构建、45 项 JS 单元测试、6 项相关浏览器测试、6 项保留测试、28 项开放资产检查、参考媒体审计、扩展／地表审计、覆盖哈希及通用清单检查均通过；项目 Blender 网格复核与既有证据一致。仍仅为本地改动，未发布。


## 2026-11-03 — 建筑卡片资料与室外分批计划

为 32 个既有建筑 ID 接入 UO 官方来源的用途或已知使用单位，卡片显示来源和核查日期；未核实或数据不可用时明确显示未知。这是资料覆盖，不代表外观升级。新增室外资产分批计划及尚未获用户确认的对照检查项；Knight 仍为唯一 2 级建筑示例，其余等级不变。未修改各建筑内部或校园几何。隔离副本完成生产构建、45 项单元测试及 5 项浏览器测试（含手机尺寸与数据缺失）；已记录 viewer override 哈希。其余校园仍需按区域核实和逐批优化。


## 2026-11-03 — Johnson 后立面和种植细化

新增基于源资产哈希的可复用几何细节层，为 Johnson Hall 增加简化的后入口、石质门框、雨棚与台阶，以及参考照片启发的两侧灌木。2012 年 CC BY 4.0 归档参考、推断范围和前后对比记录于 docs/johnson-rear-refinement.md。未重建基础校园 GLB 或内部；建筑和 ENV-03 保持 1 级。隔离验证包括生产构建、46 项 JS 测试、7 项重建保护测试、6 项地标及卡片浏览器测试，以及固定视角场景检查。已记录细节层与 viewer override 哈希；仅本地，未发布。


## 2026-11-03 — Gerlinger Hall 和新增建筑卡片

依据归档照片新增 Gerlinger Hall 入口、栏杆和示意性的两侧灌木，作为第二个独立源哈希细节层；校园 GLB 与建筑内部未改动。来源、限制和对比图见 docs/gerlinger-refinement.md。重建保护已支持逐层验证，包括保留既有 Johnson 细节层。新增 6 条 UO 官方建筑资料，覆盖 38 个建筑。记录 Annex 照片/模型与 UO 2025 建筑调查之间待核实的不一致，未改其几何。未提升等级。隔离验证包括构建、46 项单元测试、8 项重建测试、6 项地标及卡片浏览器测试、视觉对照和哈希检查；仅本地，未发布。


## 2026-11-03 — 建筑资料补充

补充 10 条 UO 官方来源的建筑信息（总计 48 条），新增已知 ID、日期和官方 HTTPS 域名自动检查；浏览器核实 Straub 卡片。已知使用单位并非完整名单；未改变资产等级或内部。仅本地，未发布。


## 2026-11-03 — Gerlinger 身份与立面修正

对照 UO 调查与近似坐标后，Annex 的位置关系基本吻合，原拱窗老虎窗外观不符。新增可回退、绑定源哈希的现代平顶示意模型和局部花池，原 GLB 未改变。前次 Hall 细节使用东立面照片却放在北侧，现已停用并保留候选，等待准确重建。Annex 卡片补充舞蹈系官方来源。限制与视觉证据见 docs/gerlinger-annex-correction.md。未提升等级；仅本地未发布。隔离验证包括构建、48 项 JS 测试、8 项重建测试、6 项地标及卡片浏览器测试、Annex 选择测试和场景对照。


## 2026-11-03 — Gerlinger Hall 东立面

根据 UO 图纸与源网格采样确认东墙，新增绑定源哈希的山墙、窗、檐篷、入口、栏杆和示意灌木；此前错误置于北侧的候选保持停用。卡片补充 UO 人体生理学办公室资料。细节按语义类型与顶点颜色合批，解决浏览器绘制调用数超限并保留材质模式。来源、未知项与对照图见 docs/gerlinger-east-refinement.md。未提升等级，未修改基础 GLB 或内部。隔离构建、49 项 JS 测试、8 项重建测试、地标及 Annex 浏览器检查和视觉复核通过；仅本地，未发布。


## 2026-11-03 — EMU 第 216 棵程序树

依据归档 2024 NAIP 图像中该中心未见明确树冠，局部抑制一棵推断树；第 297 棵位于边界、证据不足，保持原样。源哈希补丁验证精确导出顶点并从固定 Blender 源逐字节复现，基础 GLB 未改动。源树 600 棵，可见 598 棵，包含此前第 273 棵的抑制。重建保护新增多补丁哈希和计数检查。未知项及对照见 docs/emu-tree-216.md。未提升等级，未修改建筑或内部。隔离构建、49 项 JS 测试、9 项保护测试、相关地标及 Annex 浏览器检查和视觉复核通过；仅本地，未发布。


## 2026-11-03 — 四条建筑卡片资料

新增 Computing Center、Jaqua Academic Center、Matthew Knight Arena 和 McArthur Court 的 UO 官方来源资料；现覆盖 53 个建筑 ID。数据验证及 Jaqua 浏览器检查通过；未修改几何或等级，仅本地未发布。


## 2026-11-03 — Johnson 北侧檐部铭文

依据历史调查及归档照片，使用可回退且绑定源哈希的运行时文字层，将北侧檐部修正为历史铭文 Administration Building。浏览器画布生成文字，不含照片像素；字体、比例和现状仍为近似。原 GLB、后立面层和内部未改动。来源及对照见 docs/johnson-frieze-refinement.md，建筑保持 1 级。隔离构建、50 项 JS 测试、9 项重建测试、视觉对照和地标/材质/调用数浏览器检查通过；仅本地，未发布。


## 2026-11-03 — 三条建筑资料

新增 Cascade Hall、Ford Alumni Center 及 Outdoor Program Barn 的 UO 官方信息；现覆盖 56 个建筑 ID，已知使用单位并非完整名单。资料验证和 Cascade 浏览器检查通过；未修改几何或等级，仅本地未发布。

### 2026-11-03：Friendly Hall 西立面

新增保留建筑身份的来源锁定外立面模型，归档 CC0 照片并记录学校历史资料；保留原 GLB 和 1 级状态。限制及验证见 docs/friendly-west-refinement.md。

### 2026-11-03：建筑资料卡

为 Bean、中央能源站、Collier House 和 Living Learning Center 南北两项添加五条学校官方来源资料。建筑身份及完整使用单位仍需核实。参见 docs/building-information-east-campus.md。

### 2026-11-03：Friendly 西立面及种植

依据已归档照片增加窗中梃、入口柱、水平饰带和六个示意灌木；场景选择、渲染模式及试点回归通过，等级不变。详见 docs/friendly-west-refinement.md。

### 2026-11-03：Villard Hall 东立面

以 CC0 照片及学校立面图为依据，增加保留建筑身份的简化东立面和示意种植；其他立面及尺寸待核实，维持 1 级。见 docs/villard-east-refinement.md。

### 2026-11-03：University Hall 外立面

新增来源锁定的简化双塔外观、示意种植和可复用收坡屋顶；历史资料和待核实事项见 docs/university-hall-refinement.md，等级维持 1。

### 2026-11-03：University 与 Villard 拱窗

新增可复用双朝向拱形几何，细化 University Hall 窗列和塔楼屋顶窗，以及 Villard 东立面底层窗；沿用已有历史资料与待核实说明，等级维持 1。

### 2026-11-03：University 入口与 Villard 屋顶

补充 University Hall 东西入口的示意拱门和台阶，以及 Villard 简化收坡屋顶；树木净空、通行与尺寸待核实，均维持 1 级。详见各自记录。

### 2026-11-03：Anstett 南立面

增加来源锁定的南立面及示意花坛、灌木、长椅；按学校资料补充资料卡，通用细节层支持道具语义。等级仍为 1，详见 docs/anstett-south-refinement.md。

### 2026-11-03：Peterson 南立面

复用成对建筑的通用立面语言，增加来源锁定的示意南立面及三丛灌木，并依据学校资料补充 Oregon MBA。主体接缝和尺寸尚待核实，维持 1 级。见 docs/peterson-south-refinement.md。

### 2026-11-03：长椅细节及 Knight Campus 资料卡

细化两把 Anstett 示意长椅靠背和扶手，按学校来源添加两张 Knight Campus 资料卡；Peterson 两种接缝候选因几何重叠被拒绝。等级不变，详见各自记录。

### 2026-11-03：Anstett 花坛

为两处示意花坛补充石边、土壤与分层低矮植被，并扩展可复用色板；物种和现状仍待核实，等级不变。见 docs/anstett-south-refinement.md。

### 2026-11-04：Tykeson 北侧外立面

为已有近似体量增加来源锁定的简化玻璃立面、雨棚和示意植物；来源、推断朝向、树冠遮挡及尺寸待核实事项见 docs/tykeson-north-refinement.md，等级维持 1。

### 2026-11-04：Susan Campbell Hall

增加可回退的来源锁定 L 形简化外观和折坡屋顶，以及可复用折坡屋顶组件；来源和待核实事项见 docs/susan-campbell-refinement.md，等级维持 1。

### 2026-11-04：Hendricks 外观资料核查

对照校方调查、航拍背景及候选屋顶；由于建筑边界未核实且候选遮挡现有细节，不合入候选，等级仍为 1。详见 docs/hendricks-exterior-audit.md。

### 2026-11-04：通用交通道具细节

增加车辆保险杠、后视镜、侧窗分隔及滑板车轮毂、握把、尾部反光细节；重新导出 GLB，等级仍为 1。详见 docs/prop-detail-2026-11-04.md。

### 2026-11-04：道具 Blender 版本快照

从当前 GLB 创建不覆盖旧文件的可编辑 Blender 快照，记录来源哈希，并与重新导入的五个网格比较坐标及变换。程序化源码仍是权威来源。

### 2026-11-04：Straub 西侧立面

依据校方调查增加可逆的西侧立面叠加；轮廓、窗列及入口仍为近似，屋顶与其他立面待核实，等级仍为 1。详见 docs/straub-west-refinement.md。

### 2026-11-04：Condon 东侧入口

增加依据校方资料的可逆入口、参考现有地形调整的示意台阶和灌木；建筑及环境条目仍为 1 级。详见 docs/condon-east-refinement.md。

### 2026-11-04：Fenton 南侧入口

增加依据校方资料的可逆入口叠加、示意台阶与灌木；原模型高度与轮廓仍为近似，建筑和环境条目保持 1 级。详见 docs/fenton-south-refinement.md。

### 2026-11-04：Chapman 西侧入口及建筑卡片

增加依据校方资料的可逆西入口和示意种植；建筑与环境条目保持 1 级。依据 UO 信息更新 Villard、Chiles 两张卡片的已知单位。详见 docs/chapman-west-refinement.md 和 docs/building-info-2026-11-04.md。

### 2026-11-04：Oregon Hall 立面与办公室卡片

增加依据校方资料的可逆西翼立面；最近屋顶身份与位置仍为近似，保持 1 级。依据 UO 资料更新 Lillis 和 Columbia 办公室卡片。详见 docs/oregon-south-refinement.md 和 docs/building-info-offices-2026-11-04.md。

### 2026-11-04：Oregon Hall 抬高草坪

增加依据校方调查的可逆示意草坪与边缘，尺寸、现状和通行仍未核实；ENV-05 与 ENV-06 保持 1 级。详见 docs/oregon-south-refinement.md。

### 2026-11-04：Collier House 外观及建筑卡片

增加依据校方调查的可逆外观替换，屋顶、门廊与附翼为近似；原 GLB 和室内保留，等级仍为 1。依据 UO 来源更新 Collier 与 Clinical Services 卡片。详见 docs/collier-house-refinement.md 和 docs/building-info-collier-clinical-2026-11-04.md。

### 2026-11-04：Collier 碰撞对齐

为重建外观增加经过验证的保守碰撞范围及路线检查，保留原有轮廓；示意门廊和台阶暂不可行走。图和浏览器检查通过，详见 docs/collier-house-refinement.md。

### 2026-11-04：场馆卡片及外观边界核查

依据 UO 资料更新 McArthur 与 Hayward 的场馆用途；记录 McArthur 与 Esslinger 的轮廓重叠，并拒绝未能可靠接合的 Clinical Services 屋顶候选。本轮核查未增加几何。

### 2026-11-04：Outdoor Barn 示意太阳能阵列与场馆卡片

增加依据 UO 资料的可逆示意太阳能板和可验证的几何旋转支持；屋顶身份及阵列现状未核实，保持 1 级。为 Matthew Knight Arena 卡片增加有来源的篮球主场信息。详见 docs/outdoor-barn-solar-refinement.md 和 docs/building-info-arena-2026-11-04.md。

## 2026-11-04 — Volcanology 待核身份

为 roof-399a0551 增加带源模型和轮廓校验的可选近似身份及有校方来源的教师办公室卡片；原始清单不变，仍为 1 级。立面候选因地形遮挡和屋顶穿透未合入。详见 docs/volcanology-identity-audit.md。62 项单元测试、6 项浏览器测试和生产构建通过。

## 2026-11-04 — Volcanology 示意南立面

根据校方历史照片，为待核地图匹配增加源模型校验的示意南立面，并采样地表和屋顶高度、检查正面及侧视。身份和尺度仍待核实，保持 1 级，入口与碰撞数据未改变。详见 docs/volcanology-identity-audit.md。

## 2026-11-04 — Anstett 前场景观家具

根据已归档的 2019 年参考照片，新增独立且校验源模型的两盏示意球形灯及季节性花篮。位置、物种和现状未核实，等级保持 1。详见 docs/anstett-south-refinement.md。

## 2026-11-04 — 四种通用道路车辆

统一细化四种程序化车型并修正皮卡挡风玻璃；导出增加 SUV 和对应的六模型 Blender 快照。场景位置和碰撞未改动，PROP-02 保持 1 级。详见 docs/vehicle-family-refinement-2026-11-04.md。

## 2026-11-04 — 试点长椅组

以源模型校验的顶点选择和可复用环境图层细化九张原有长椅靠背与扶手；保留座面、灯具、原位置及 GLB，并合批保持绘制预算。原步道和地面位置仍需核实；PROP-01 保持 1 级。详见 docs/pilot-bench-batch-2026-11-04.md。

## 2026-11-04 — 区域性蕨形植物

用可复用蕨形叶片及源模型校验细化三处原有示意种植，合入原林下植物批次；另八处因铺装或建筑局部冲突维持原状，位置和物种待核实，ENV-03 保持 1 级。详见 docs/pilot-ferns-2026-11-04.md。

## 2026-11-04 — 广场种植冲突

对照既有铺装和 2024 年 USDA NAIP 航拍，抑制三组广场上的推断植物，不另行猜测位置。新增可复用的源模型校验环境补丁列表及重建检查；另五处仍待核实，ENV-03 与 ENV-05 保持 1 级。详见 docs/plaza-plant-clearance-2026-11-04.md。

## 2026-11-04 — 试点球形灯组

以可复用底座和灯罩支座细化八盏原有示意灯，并合入现有金属批次；另三处位置待核，样式和位置未调查，PROP-01 保持 1 级。详见 docs/pilot-lamps-2026-11-04.md。

## 2026-11-04 — Anstett 南立面

依据历史照片连贯调整两侧窗列、砖柱、入口石框、中央竖向构件和双侧台阶侧墙。保留现有景观与原 GLB；比例及其他立面待核实，保持 1 级。详见 docs/anstett-south-refinement.md。

## 2026-11-04 — Collier 多立面外部

参考 UO 2018 年标注历史照片，补充两个示意东门廊、西侧烟囱和屋檐、门廊细节，并为新增可见实体增加保守碰撞范围；保留原足迹、GLB、植被和室内。尺度及现状未核实，保持 1 级。详见 docs/collier-house-refinement.md。

## 2026-11-04 - Villard 多立面外观

参考 UO 2017 年历史评估，补充示意性南北立面、四角屋顶、北侧台阶及保守碰撞范围。保留既有东立面、原建筑范围、GLB 和室内；尺寸及无障碍通行尚未核实，维持 1 级。详见 docs/villard-east-refinement.md。

## 2026-11-04 - Susan Campbell 多立面外观

参考 UO 历史调查，细化多格窗、六处翼楼屋顶窗及保守碰撞，并清理翼楼交界内被遮蔽的窗洞。保留原布局、GLB 和室内；入口、精确细节及无障碍通行尚未核实，维持 1 级。详见 docs/susan-campbell-refinement.md。

## 2026-11-04 - Condon 原入口与扩建立面

参考 UO 历史调查，补充示意性入口檐口、扩建外墙框架和平屋顶边缘。保留原模型、景观、导航和室内；尺寸、未见立面及无障碍通行尚未核实，维持 1 级。详见 docs/condon-east-refinement.md。

## 2026-11-04 - Friendly Hall 多立面外观

参考 UO 历史立面与屋顶图，补充示意性的南北东立面、折坡屋顶和保守碰撞范围。保留既有西立面、植被、源 GLB 与室内；翼楼体量、地形衔接及无障碍通行尚未核实，维持 1 级。详见 docs/friendly-west-refinement.md。

## 2026-11-04 - Chapman 多立面外观

参考 UO 历史评估及现有玻璃网格，细化示意性的南北檐口和多格窗。保留原平屋顶、西入口、GLB、植被、导航及室内；入口、地形和无障碍通行尚未核实，维持 1 级。详见 docs/chapman-west-refinement.md。

## 2026-11-04 - Fenton 入口方向纠正与书库

州历史档案确认此前按南侧处理的主入口照片实际为东立面，现将示意入口移至东侧，因地形待核实而移除台阶，并补充示意性南西书库窗列及屋顶栏杆。保留原 GLB、景观与室内；真实标高、细节和无障碍通行尚未核实，维持 1 级。详见 docs/fenton-south-refinement.md。

## 2026-11-04 - Gerlinger 多立面外观

参考 UO 历史照片补充示意性南侧窗户、百叶和屋顶窗及北侧翼部窗户。保留既有东立面、GLB、植被、导航与室内；原网格北侧山墙来源、标高、通行与现状细节待核实，维持 1 级。详见 docs/gerlinger-east-refinement.md。

## 2026-11-04 - Oregon Hall 东翼外观

参考 UO 调查补充示意性东翼四层横窗及屋顶边缘；未见照片的东立面为推断。保留西立面、花池、GLB、植被、导航和室内；建筑匹配、边界及通行尚未核实，维持 1 级。详见 docs/oregon-south-refinement.md。

- 2026-11-04: Added source-pinned schematic McKenzie Hall west/east exterior overlays; see docs/mckenzie-exterior-refinement.md for sources, visual checks, collision caveats and remaining level-1 gaps.

- 2026-11-04: Added source-pinned schematic Allen Hall west exterior overlay and consolidated adjacent Anstett vegetation and prop draws; see docs/allen-west-exterior-refinement.md for sources, visual checks, collision caveats and remaining level-1 gaps.

- 2026-11-04: Added source-pinned Carson Hall schematic exterior, source-checked wall recolor and rebuild preservation; see docs/carson-exterior-refinement.md for evidence and level-1 limitations.

- 2026-11-04: Added source-pinned PLC tower facade and nearby planting batching; corrected Carson navigation test axes. See docs/plc-tower-refinement.md and docs/carson-exterior-refinement.md.

- 2026-11-04: Added source-pinned schematic museum west exterior and pointed-arch geometry, with nearby planting batching; see docs/museum-west-refinement.md for evidence and level-1 limitations.

- 2026-11-04: Added source-pinned Bean exterior study and wall recolor with nearby planting batching. See docs/bean-exterior-refinement.md for sources and level-1 limitations.

- 2026-11-04: Added source-pinned LLC North exterior study, wall recolor and guarded source-building mesh consolidation. See docs/llc-north-refinement.md for references and level-1 limits.

- 2026-11-04: Added source-pinned LLC South facade, wall color and guarded local roof reconstruction. See docs/llc-south-refinement.md for references and level-1 limits.

- 2026-11-04: Added source-pinned natural and cultural history museum exterior study and wall recolor. See docs/natural-museum-refinement.md for evidence and level-1 limits.

- 2026-11-04: Added source-pinned central power station exterior study and wall recolor. See docs/power-station-refinement.md for evidence and level-1 limits.

- 2026-11-04: Refined the reusable generic scooter and regenerated its prop export; see docs/scooter-detail-2026-11-04.md for evidence and level-1 limitations.

- 2026-11-04: Refined the generic bicycle and saved verified six-prop Blender snapshot; see docs/bicycle-drivetrain-2026-11-04.md.

- 2026-11-04: Refined nine illustrative pilot bench seats with source-pinned slats; see docs/pilot-bench-seats-2026-11-04.md.

- 2026-11-04: Refined reusable fern fronds at three existing sites; see docs/fern-arched-2026-11-04.md for evidence and limitations.

- 2026-11-04: Added reversible source-pinned color variation to the pilot canopy batches; see docs/pilot-canopy-tone-2026-11-04.md for scope and limitations.

- 2026-11-04: Added subtle cloud underside shading without changing cloud geometry; see docs/cloud-shading-2026-11-04.md.

- 2026-11-04: Added source-pinned Knight Law Center western exterior study and wall recolor. See docs/knight-law-refinement.md for evidence and level-1 limits.

- 2026-11-04: Added source-pinned Clinical Services roof slope study with rebuild protection; see docs/clinical-roof-refinement.md.

- 2026-11-04: Added source-pinned Cascade Hall wall color study. See docs/cascade-wall-study.md for evidence and level-1 limits.

- 2026-11-04: Added source-pinned Miller Theatre Complex western study and wall recolor. See docs/miller-west-study.md for evidence and level-1 limits.

- 2026-11-04: Added source-pinned thin overlay collision for the Miller west facade, with footprint-adjacency and route safeguards. See docs/miller-west-study.md.

- 2026-11-04: Added editable Blender snapshot and verified single-mesh GLB for the nine pilot bench detail overlays; see docs/pilot-bench-editable-overlay.md for source and exclusions.

- 2026-11-04: Added an illustrative source-pinned Ford Alumni Center north/east exterior study and route-screened collision; see docs/ford-alumni-study.md. Local only.

### 2026-11-04 — 科学建筑群足迹筛查（仅本地）

新增可复现的清单二维足迹筛查及 Huestis、Global Scholars 来源记录。Huestis 与现有 Willamette 候选足迹相交 746.09 平方米；63 个已命名候选中 13 个存在筛查重叠。此结果不是已证实的网格碰撞。Global Scholars 当前是矩形占位，而校方资料描述两个封闭庭院。本批未改变建筑、室内、碰撞、等级或线上版本；筛查对固定哈希的清单复现，详见 `docs/science-and-global-footprint-audit-2026-11-04.md`。

### 2026-11-04 — 低帧率导航有限补偿候选（仅本地）

线上浏览器失败轨迹与本地约每秒一帧的复现显示逐帧时间上限丢失了移动时间。本地候选将可见状态水平移动时间限制在每帧最多 0.25 秒，保留碰撞子步，并以移动时间判断步行与跑步。原有 6 米 / 15 秒测试不变。修正首次候选造成的移动端状态回归后，导航、低帧率及移动端浏览器测试 8 项通过；117 项单元测试、构建、格式及 viewer 哈希校验通过。渲染帧率低的根因仍未解决，GitHub 未运行该候选。详情与限制见 `docs/github-browser-regression-2026-11-04.md`。未推送或部署。

### 2026-11-04 — 通用道路车辆轮廓（仅本地）

对共用的轿车、SUV 和皮卡车身增加倾斜的车头和车尾轮廓，保持原有尺寸包络、位置和碰撞形状；面包车、自行车和滑板车几何未变。已重新导出 GLB 并更新哈希，六类模型的位置数组与程序源码一致。117 项原有单元测试及一项新增轮廓测试通过；5 项浏览器测试（含原绘制调用限制）、生产构建、格式和 106 项开放资产检查通过。保留旧 GLB；当前环境未找到 Blender，新版可编辑快照尚未生成，旧快照不含本次修改。详见 `docs/vehicle-profile-2026-11-04.md`。PROP-02 保持 1 级，未部署。

### 2026-11-04 — Jaqua 建筑外部（仅本地）

在 Jaqua 近似包络上增加可选择的四面玻璃和金属分格示意层，102 个构件合并为一个网格，并增加八段周边碰撞薄盒。保留地形、建筑源和室内；检查了建筑师参考及两个场景视角，119 项单元测试、14 项重建保留测试、构建、107 项开放资产和 viewer 哈希通过。浏览器批次覆盖选择、渲染模式、导航和原绘制调用预算。真实边界、屋顶、水景与尺寸未核实，等级保持 1；未找到 Blender，尚无新的可编辑 Blender 快照。详见 `docs/jaqua-exterior-2026-11-04.md`。未发布。

### 2026-11-04 — Knight Campus 2 东立面（仅本地）

在现有近似包络东侧添加受来源哈希保护的玻璃和竖向遮阳分格，合并为一个网格并附四段窄碰撞盒；保留选择和地形。现有包络长 85 米，短于校方公布的约 107.6 米；实际错位体量、其他立面、屋顶、连桥和周围环境仍待核实，等级保持 1。来源哈希、路线筛查、120 项单元测试、14 项重建保留测试、构建、108 项开放资产及浏览器选择、导航和原绘制预算检查通过。保留可编辑运行时 JSON，未生成新版 Blender 快照。见 `docs/knight-campus2-east-2026-11-04.md`。未部署。

### 2026-11-04 — Lillis 南侧入口（仅本地）

在近似最近屋顶匹配的 Lillis 候选南墙增加受来源哈希保护、可选择的示意玻璃入口与浅色门框，以及示意光伏板和一段周边碰撞盒；参考照片仅用于观察，未嵌入校徽或第三方几何。校园源、周边和室内不变。检查了七处模型墙面射线采样及同角度前后画面；121 项单元测试、14 项重建保留测试、构建、格式、109 项开放资产、源码哈希和 5 项浏览器选择、导航及预算测试通过。真实边界、几何和其他立面仍未核实，等级保持 1；可编辑运行时 JSON 尚无新版 Blender 快照。见 `docs/lillis-south-2026-11-04.md`。未发布。

### 2026-11-04 — 学生运动中心东立面（仅本地）

在运动中心近似候选的一段经采样倾斜东墙增加受来源哈希保护、可选择的示意玻璃立面，保留原几何、地形、植被和室内。初始独立网格候选达到 180 次绘制，未通过原有小于 180 的限制；最终使用现有受检查的源建筑网格合并。6 项浏览器测试覆盖源位置、颜色与法线、选择、导航和原绘制预算；122 项单元测试、14 项重建保留测试、构建、格式、110 项开放资产及 viewer 哈希通过；40 个当前细节层另做了元数据保留模拟。真实边界、入口和其他立面未核实，等级保持 1。旋转盒运行时 JSON 尚无独立 Blender/GLB 快照，现有仅支持无旋转盒的导出器不能直接忠实生成。详见 `docs/rec-east-2026-11-04.md`。未部署。

### 2026-11-04 — 支持旋转的外立面导出（仅本地）

新增可复用的运行时盒体立面 GLB 导出器，烘焙 XYZ 旋转并检查来源哈希、输入稳定性和禁止覆盖。为运动中心、Jaqua、Knight Campus 2 与 Lillis 生成新的独立叠加层 GLB，保留旧资产；四个落盘文件的位置、法线、颜色和单位变换均与运行时一致，三轴旋转合成测试及运动中心左右画面对比通过。原建筑与碰撞数据独立，新版逐对象 Blender 快照尚未生成；运行时及资产等级不变。见 `docs/rotated-exterior-export-2026-11-04.md`。未发布。

### 2026-11-04 — Knight Campus 1 南立面局部（仅本地）

在现有南侧包络约 61 米增加来源哈希保护的示意折叠玻璃图案，并在模型坐标中距未解决的无名相邻足迹至少约 4 米处停止。通过既有受检查的合并机制保留源网格，未移动建筑、地形、树木或室内。独立旋转叠加层 GLB 的 2,808 个顶点、法线、颜色与变换已独立比对；9 项浏览器、123 项单元、14 项保留测试、构建、格式、116 项开放资产及 viewer 哈希通过，41 个层通过元数据保留模拟。真实双体量、连桥、边界和剩余立面未解决，等级保持 1；尚无逐对象 Blender 快照。见 `docs/knight-campus1-south-2026-11-04.md`。未部署。

### 2026-11-04 - HEDCO 建筑外部（仅本地）

根据校方和建筑师资料，为现有近似建筑体量的两个外立面增加示意红砖与竖窗，并合并网格、增加六段经路径筛查的薄碰撞条。现有矩形和平屋顶并未还原实际庭院建筑群，窗列位置也未经测绘，等级保持 1。独立 GLB 仅包含新增外墙构件，其 6,984 个顶点的位置、法线和颜色与运行时一致；未生成新 Blender 快照。建筑主体、布局和室内保留。详见 `docs/hedco-exterior-2026-11-04.md`。未部署。

### 2026-11-04 - 蕨类有限形态变化（仅本地）

为三个现有示意蕨类簇使用的可复用叶片加入确定性的长度、高度及方向变化；位置、拓扑、原始 GLB 和合批方式不变。新独立单株 GLB 的 2,040 个顶点位置和法线与运行时一致并记录源码哈希。物种和位置尚未实测，等级保持 1，未生成新的 Blender 快照。计算中心近似轮廓与 Chiles 候选重叠，暂缓其立面细化。详见 `docs/fern-variation-2026-11-04.md`。未部署。

### 2026-11-04 - 共用估计入口组件（仅本地）

为原有两组实例化入口标记增加中缝和双侧把手，覆盖 534 个估计入口，不改变位置、推断、交互、碰撞或室内。每实例增加 60 个三角面，保持原有外接范围；局部第一人称视角测得 190 次绘制调用，既有固定视角预算测试另行验证。新双网格独立 GLB 记录源码哈希，不含放置数据，未生成 Blender 快照。入口不是测绘结果，PROP-04 保持 1 级；Pacific Hall 暂缓立面处理，等待候选模型可靠配准。详见 `docs/shared-entrance-portal-2026-11-04.md`。未部署。

### 2026-11-04 - 入口性能对照与云层导出（仅本地）

同视角比较显示入口改动前后均为 190 次绘制调用；通过平面细节将初版新增 32,040 个三角面降至 6,408 个，保留外观和两组实例化网格。既有固定视角预算测试保持不变。重新导出优化入口 GLB，保留旧版。另新增独立云层网格 GLB，与现有运行时几何及受控画面一致；它不包含天空穹顶、漂移和相机跟随，雾效与色调映射默认值需由使用方配置。未新增 Blender 快照或提升等级。详见 `docs/entrance-performance-2026-11-04.md` 和 `docs/cloud-standalone-2026-11-04.md`。未部署。

### 2026-11-04 - 外部轮廓筛查与灯具细节导出（仅本地）

将 63 个具名项目候选与 664 个俄勒冈州公开参考轮廓做二维筛查，仅保留重叠指标和编号。Pacific Hall 校方平面与州轮廓提示 Lawrence/Pacific 可能存在模型合并或误绑定；州数据部分编号重复且来源日期缺失，未直接改名或改几何。新增限定于盒体和柱体的可复用环境导出器，并为八处既有示意灯具的 40 个配件生成独立校验 GLB；原灯具主体未包含，场景画面不变。未生成 Blender 快照或提升等级。详见 `docs/oregon-footprint-screen-2026-11-04.md` 和 `docs/pilot-lamp-overlay-export-2026-11-04.md`。未部署。

### 2026-11-04 - 试点区铺装材质（仅本地）

为既有试点区铺装添加基于世界坐标的细微示意接缝，卡通和 PBR 模式均可见；不改变网格、路径、地形、建筑或室内。NAIP 仅提供有日期的硬铺区域背景，网格并非实测，ENV-05 保持 1 级。独立 GLB 与旧 Blender 文件不包含运行时着色器。同机位卡通画面前后均为 71 次绘制调用；逐像素开销未做设备性能基准。127 项 Node 测试、17 项 Python 测试、五项浏览器检查、构建、格式和哈希检查通过；仅元数据模拟保留了 42 个细节层及此补丁。详见 `docs/pilot-paving-joints-2026-11-04.md`。未部署。

### 2026-11-04 - 未放置的自行车架候选（仅本地）

参考 UO 公开尺寸制作原创参数化低多边形圆环车架，并生成源码哈希固定的三环独立 GLB。UO 地图 A27 表示 Tykeson 附近有遮蔽停车设施，但附近测试范围落在现有模型草坪上，且灌木与建筑配准尚不确定；未修改场景或放置车架。来源、范围与坐标检查见 `docs/bike-rack-candidate-2026-11-04.md`。128 项 Node 测试、17 项 Python 测试、四项浏览器检查、构建、格式和哈希检查通过。PROP-01 保持 1 级，未生成新 Blender 快照，未部署。


## 2026-11-04 — pilot lawn and bike rack screening

本地：为试点区现有草坪增加来源锁定的示意色调，支持 Toon 与 PBR，不改变几何和导航；ENV-05 保持 1 级。核对 UO F50、F20、A12 停车点与场景，因现有草地或建筑冲突暂不放置车架。证据、限制及独立导出缺口见 docs/pilot-lawn-tone-2026-11-04.md。


## 2026-11-04 — campus lawn extension

本地：将来源锁定的草坪色调扩展到现有顶点着色校园草坪，保留几何及原顶点色；ENV-04 和 ENV-05 仍为 1 级。相同视角前后均为 39 次绘制；来源、验证及仅运行时生效的导出限制见 docs/campus-lawn-extension-2026-11-04.md。未发布。


## 2026-11-04 — context tree trunks

本地：将 300 棵推断外围树木的方形树干替换为来源锁定的八边形几何，保留位置、树冠及导航；ENV-02 仍为 1 级。同视角绘制次数保持 39，三角形增加 1,200。来源、测试和仅运行时生效的导出限制见 docs/context-tree-trunks-2026-11-04.md；Esslinger 和 Chiles 因边界不确定未修改。未发布。


## 2026-11-04 — Unthank west facade

本地：为 Unthank 近似建筑西侧增加来源锁定的示意立面及独立叠加导出，保留现有轮廓与室内；等级仍为 1。三段西墙碰撞已检查导航边；近似轮廓、与 Bean 的重叠、其他立面和导出限制仍待核实。来源与验证见 docs/unthank-west-2026-11-04.md。未发布。


## 2026-11-04 — arena north facade

本地：为 Matthew Knight Arena 近似模型增加来源锁定的示意北侧幕墙及独立叠加导出；既有示意入口和模型导航保持不变，等级仍为 1。真实曲面和其他立面尚未核实；Yasui 南立面因模型几何与碰撞重叠暂缓。来源与导出限制见 docs/arena-north-2026-11-04.md。未发布。

验证：修正首版约 2 厘米入口偏移后，严格对比通过；132 项 JavaScript、19 项 Python、13 项浏览器测试以及构建、格式和 136 项资产哈希检查通过。仅元数据模拟保留 44 个外立面图层，未做完整 Blender 重建；仅本地。

最终 v3：视觉检查后分离入口附近重合面；严格入口对比及 13 项浏览器测试通过。重新验证 132 项 JavaScript 测试、构建、格式、viewer 哈希及 137 项资产；元数据模拟保留 44 个图层。仅本地。


## 2026-11-04 — context tree export and Hayward screening

本地：将现有 300 棵细化外围示意树导出为来源锁定的单网格 GLB，并核验几何及独立渲染；ENV-02 保持 1 级，逐树 Blender 源仍缺。Hayward 屋顶候选因原实心看台产生类似仓库的误导性外观而隔离，未改场景。详见 docs/context-trees-standalone-2026-11-04.md 和 docs/hayward-west-screen-2026-11-04.md。未发布。

验证：132 项 JavaScript、19 项 Python、5 项浏览器检查，以及构建、格式、viewer 哈希和 139 项资产检查通过；仅元数据模拟保留 44 个图层并确认 Hayward 候选未合入。未做完整 Blender 重建，仅本地。


## 2026-11-04 — shared planting material

本地：修复 40 丛试点示意灌木因树冠调色误改共享材质而显示全黑的问题；启用树冠顶点色前复制材质，灌木几何和树冠数值不变。ENV-03 保持 1 级。证据及导出影响见 docs/planting-shared-material-fix-2026-11-04.md。未发布。

验证：133 项 JavaScript 测试（含共享材质隔离）、19 项 Python 测试、6 项浏览器测试，以及构建、格式、viewer 哈希和 139 项资产检查通过；元数据模拟保留 44 个图层，未进行完整 Blender 重建。仅本地。


## 2026-11-04 — bounded pilot shrubs

本地：为两组共 40 丛既有示意灌木增加来源锁定的边界内形态变化，不扩大原有范围、不移动位置或改变树冠；导出并核对单网格 PBR GLB，ENV-03 仍为 1 级。来源、两处画面对照及 Blender/导出限制见 docs/pilot-shrub-variation-2026-11-04.md。未发布。

验证：133 项 JavaScript、20 项 Python、7 项浏览器测试及构建、格式、viewer 哈希和 141 项资产检查通过；元数据模拟保留灌木层及 44 个外立面图层，未进行完整 Blender 重建或设备性能测试。仅本地。

## 2026-11-04 - 隔离的林下灌木候选

核查 71 组既有低灌木，发现此前名称含 fern 的补丁还隐藏了其中三组。试制 64 组原范围内变化，但前景缩小后暴露尖锐底层叶片，整体效果不足，因此隔离候选、不接入场景。证据见 local-only research notes 和前后截图。资产维持 1 级，未生成独立导出；仅保留本地。
隔离后验证：构建、两项现有浏览器测试、20 项 Python 测试、viewer 哈希和 141 个归档资产检查通过。Vite 仍提示已有的大体积 chunk 警告。

## 2026-11-04 - 完整试点长椅导出

本地：将九张示意试点长椅的原始金属支架与细化木制座背合并为独立 GLB；运行场景与位置未变，PROP-01 保持 1 级。导出为校园坐标下的两个网格，并非九个可独立编辑对象。Cedar/Yasui 占位重叠仍未解决，未修改立面。来源、对照、溯源与限制见 docs/pilot-benches-complete-2026-11-04.md；未发布。

验证：133 项 JavaScript、20 项 Python、5 项浏览器测试、构建、格式、viewer 哈希、142 条资产记录及 1081 行清单检查通过。未做完整重建、Blender 快照或硬件性能测试；构建仍有既有大 chunk 提示。

## 2026-11-04 - Alder 暂定北立面

本地：为 Alder Building 地址附近的未命名 roof-ee63827c 候选增加 42 个示意立面及门廊构件；身份仍待核实，维持 1 级。未合批版本超出既有固定视角绘制预算；经校验的静态合批保留 179 次调用，测试点的原几何和选择行为保持一致。不修改室内、不发布。来源、画面对照、碰撞/入口测试和独立覆盖层限制见 docs/alder-north-provisional-2026-11-04.md。

验证：134 项 JavaScript、20 项 Python、3 项浏览器测试、构建及 45 个立面层的仅元数据保留通过；未做完整 Blender 重建或硬件基准。
补充验证：格式、viewer 哈希、144 条归档资产及 1081 行清单检查通过。

## 2026-11-04 - University–Villard 灌木合批

本地：合并两组兼容、来源固定且不可选择的灌木，建筑网格、布局和材质不变。1440 × 1000 初始全景由 179 降至 178 次绘制，三角形数不变；七组对照图逐像素一致。两个近景因剔除粒度变粗分别多绘制 640/320 个三角形，画面不变。全部 534 条入口记录及两栋建筑搜索选择保持一致；等级不变。证据和限制见 docs/shrub-batching-performance-2026-11-04.md。未发布。

验证：135 项 JavaScript、20 项 Python、3 项浏览器测试及构建通过；未做硬件帧时测试或完整重建。

## 2026-11-04 - 隔离的 Agate 立面研究

灌木合批验证通过后，依据校方调查、历史照片和归档航拍筛查可能的 Agate Hall 西立面；未命名 roof-b068940e 的身份仍属暂定。候选虽保持数值入口记录，却在相同场景视角遮住绿色入口标记，因此保持隔离、不加载；等级、碰撞和校园几何未变。首版超出原有合批范围保护，未修改该限制。详见 docs/agate-west-candidate-2026-11-04.md。仅本地。
Agate 隔离后补充检查：格式、viewer 哈希、145 条归档资产、1081 行清单和七组对照图哈希通过。
补充：能清楚看到 University 的标准材质对照也完全一致（共八组）；合批前后均可通过实际点击选择 University 与 Villard。

## 2026-11-04 - Agate 暂定西立面

更正：此前称 Agate v1 候选遮住入口标记，是视觉复核错误；原始截图的入口局部一致，射线也显示标记在前。v1 继续隔离。采用第二版 77 构件来源固定的西立面，填补入口周围棕色接缝，保留原估计入口与未确认身份，维持 1 级。立面合并至现有三建筑静态批次，并核验原几何与独立导出。来源、图像/射线证据、导航及限制见 docs/agate-west-provisional-2026-11-04.md。仅本地，不修改室内或发布。

验证：136 项 JavaScript、20 项 Python、4 项浏览器测试、构建及 46 个立面层的仅元数据保留通过；固定全景维持 178 次调用，阈值不变。未做硬件基准或完整 Blender 重建。
补充验证：格式、viewer 哈希、147 条归档资产、1081 行清单、六张图片哈希和五条入口射线记录通过。

## 2026-11-04 — Longhouse 区域暂定外部细化

- 对 Many Nations Longhouse 附近的未确认对象 `roof-f736712f` 添加 23 个南立面构件及受范围约束的配色。UO 参考资料、近似定位、前后画面及身份、屋顶和入口的证据缺口见 `docs/longhouse-south-provisional-2026-11-04.md`。对象仍为未确认、1 级；未改室内和位置。
- 配色先核对原模型和顶点颜色，仅更改 20,148 个批次顶点中的 92 个，保留原始 GLB 与 22 个对象身份。独立 828 顶点立面 GLB 的位置、法线及颜色往返误差为零，但不包含原建筑和运行时配色；未生成 Blender 快照。
- 138 个 JavaScript 测试、21 个 Python 测试、构建、格式、150 个归档资产与查看器哈希、1,081 条清单检查，以及真实 GLB 合并、入口点击/导航、Agate 和植被选择回归通过。三视角绘制调用前后均为 44/167/17；原总览预算检查为 178（<180）；534 条入口记录不变。先前临时测试重复注入已整合候选导致初始化失败，已修正为检查真实场景，阈值未变。没有执行设备帧耗时测试或完整 Blender 重建。修改仅在本地，未发布。

## 2026-11-04 — Lokey 教育楼候选墙面配色

- 使用现有源文件固定的配色流程，仅为近似候选 `roof-74ecc113` 的 120 个竖直墙顶点添加示意红砖色。校方资料、2013 年参考照片、多视角对比，以及身份、屋顶、入口和独立导出的限制见 `docs/lokey-wall-color-2026-11-04.md`。候选仍为 1 级；原 GLB、校园布局和室内未变，没有生成 Blender 快照或烘焙后的独立导出。
- 真实 GLB 浏览器检查确认其余位置、法线、索引、材质和对象身份不变，错误的预期数量会被拒绝。修改前后建筑选择、估计入口和 534 条入口记录一致；四视角绘制调用均为 28/89/23/67，既有总览预算测试为 178（<180）。138 项 JS、21 项 Python、3 项浏览器测试、构建、格式、查看器哈希及 151 个源/模型哈希检查通过。未进行硬件性能测试或完整 Blender 重建。仅本地保存，未发布。

## 2026-11-04 — 厢式车外形与 Onyx Bridge 候选核查

- 为现有通用厢式车增加下倾引擎盖，保持位置、碰撞、行驶路径和可见边界不变。重新导出六种道具 GLB 并保留前一版本；中性场景对比、校方车辆背景和新版 Blender 快照缺口见 `docs/van-profile-2026-11-04.md`。PROP-02 仍为 1 级。
- 校方历史调查将 Onyx Bridge 描述为带外露桁架的四层建筑，而现有近似屋顶候选仅 166 平方米、高 4.14 米。已在 `docs/onyx-candidate-screen-2026-11-04.md` 记录身份、尺度和附近候选距离的不确定性；未修改桁架、几何、身份或碰撞。
- 139 项 JS、21 项 Python、7 项针对性浏览器测试、构建、格式、查看器哈希及 152 个归档资产哈希检查通过。六种导出道具的位置与程序源一致，其他五种道具的位置、法线、颜色和变换与旧版一致；厢式车由 2,184 增至 2,196 个顶点。固定总览仍为 178 次绘制（<180）；未进行硬件帧耗时或校园场景内厢式车视觉验证。没有新 Blender 快照或部署；工作仅本地保存。

## 2026-11-04 — 外延树木树干变化

- 对 300 棵现有推断树木的树干增加源文件固定的第二层处理：顶端半径为既有底部的 78%，树皮颜色稳定变化不超过 ±6%。树冠各属性和索引、树木中心及高度、地形、布局和室内均未变。参考、限制及前后/PBR 画面见 `docs/context-trunk-variation-2026-11-04.md`；ENV-02 仍为 1 级。
- 新增不覆盖旧版的 300 棵树独立 GLB；位置、法线、颜色往返误差为零，索引一致。原独立 GLB 保留，其原浏览器测试仍通过。两个导出均为单一网格而非逐树 Blender 场景；没有新建 Blender 快照。仅元数据的重建保留检查验证了新层及其对原树干层的依赖。
- 139 项 JS、22 项 Python、6 项针对性浏览器测试通过，包括未更改的树冠保护、旧/新导出、选择和原 <180 总览预算（178）。对应近景前后均为 39 次绘制、749,989 个三角形；已检查 PBR。构建、格式、154 个资产哈希、查看器哈希及 1,081 条清单检查通过。未进行完整重建或硬件性能/峰值内存测试。修改仅在本地，未发布。

## 2026-11-04 — EMU 前场圆形铺装

- 在现有试点铺装着色器中添加有限范围的圆形错缝铺装。已归档的 2017 年 CC0 照片和 2024 年公有领域 NAIP 航片支持其大体外观与近似位置；具体砖块、尺寸、台阶及现状仍未核实。来源和 Toon/PBR 对照见 `docs/emu-radial-paving-2026-11-04.md`。ENV-05 仍为 1 级；未修改几何、校园布局或室内。
- 141 项 JS、22 项 Python 和 6 项浏览器测试通过，包括 534 条入口记录、模型碰撞、无关画面区域及导航检查。对应近景维持 71 次绘制、819,257 个三角形；固定总览为 178（<180）。构建、格式、155 项归档资产哈希、查看器哈希、1,081 条清单及仅元数据保留检查通过。独立 GLB 和 Blender 不含运行时着色器；没有新的烘焙导出、Blender 快照、完整重建或设备性能测试。仅本地保存，未发布。
- 另依据归档航片筛查远北背景地表：792 顶点的隔离修正候选在既有空间雾下几乎不可见，因此未合入或导出。

## 2026-11-04 — 圆润云层体积

- 将运行时现有 90 个云瓣改为低多边形圆润轮廓，保留各云瓣水平中心和底部高度，以及 18 组云的位置、运动、配色和材质。NWS 参考、校园与 PBR 对照、限制及可复现导出见 `docs/rounded-cloud-volumes-2026-11-04.md`；ENV-07 仍为 1 级。原天空生成器与旧独立云层导出保留。
- 新增 27,000 顶点独立云层 GLB，重导入的位置、法线及颜色误差为零；不含天空穹顶和动态行为，也未生成新 Blender 快照。两个对应校园视角分别维持 71 和 70 次绘制，各减少 18,000 个三角形。固定总览仍为 178（<180）；未做设备帧耗时或峰值内存测试。
- 143 项 JS、22 项 Python 和 7 项浏览器测试通过，覆盖新旧导出、减弱动态效果、导航和原预算；构建、格式、查看器哈希、156 项归档资产检查及 1,081 条清单检查通过。既有构建大块警告仍在。仅本地保存，未发布。
- 根据校方资料与 2024 航片筛查 Frohnmayer：现有命名的 505 平方米屋顶候选似乎只覆盖多翼建筑的一部分，限制见 `docs/frohnmayer-candidate-screen-2026-11-04.md`；未修改建筑几何、身份、碰撞或室内。

## 2026-11-04 - 可独立编辑的试点长椅导出

- 新增 `assets/exterior-refinement/pilot-benches-individual-2026-11-04.glb`，将九张长椅分别设为独立组，保留原金属支架与木件；导出过程校验源码及 18 个网格的世界坐标，旧合并导出保留。来源、对照及复现步骤见 `docs/pilot-benches-individual-2026-11-04.md`。PROP-01 保持 1 级；运行场景及校园布局未改变。没有新增 Blender 快照，单块木件仍合并。
- 筛查 UO 地图 A20 自行车停车区域：近似场景范围内 25 个采样点均落在模型草坪上，因此未放置通用车架；坐标误差和未核实事项已记录，不将其当作现场清点。
- 143 项 JavaScript 测试、生产构建及两项定向浏览器测试通过；几何对比完全一致，截图允许少量栅格差异（最大通道差 44）。构建原有大包警告仍在。仅本地保存，未发布。

## 2026-11-04 - 景观参考资料筛查

- 在 `docs/landscape-reference-screen-2026-11-04.md` 记录 Gerlinger Field Green 和 Science Walk 的 UO 原始资料。历史描述可支持后续调查，但不足以确定模型内单株树木的位置，或制作具有可靠坐标和许可的艺术铺装。科学区建筑重叠问题仍待解决。本轮未改变资产、运行场景、清单等级或发布状态；仅文档筛查，未新增运行时测试。

## 2026-11-04 - 草地细节候选筛查与清单核对

- 在两批既有草坪上试验近景程序化草纹，两项定向浏览器检查通过，包括原固定视角绘制预算及 Toon/PBR 材质加载；但视觉上仍像重复地面条纹，未达到采用标准。已恢复原 `src/lawn-tone.js`，候选代码和截图保存在项目外的任务工作区。本次筛查未改变运行时画面、几何或性能阈值。
- 更新 `docs/asset-refinement-inventory.csv` 的 PROP-01，补记此前完成的九张可独立分组长椅及单块木件、Blender 快照限制，等级维持 1。恢复运行时代码后，CSV 核对为 1,081 行，143 项 JavaScript 测试通过。仅本地保存，未发布。

## 2026-11-04 - 松鼠眼部细节

- 给既有通用松鼠增加两侧眼部细节并合并到共享网格，保留原身体几何、活动数量、路径、碰撞、建筑和室内；不宣称物种，LIFE-01 保持 1 级。俄勒冈州参考、CC0 来源、三视角对照、生成器和限制见 `docs/squirrel-eyes-2026-11-04.md`。
- 新增源码校验的独立 GLB，重导入的位置、法线和颜色一致；原 GLB 与 Blender 快照保留，没有新 Blender 快照。每只可见松鼠增加 160 个三角形，仍为单网格；未测量真实硬件帧时间。
- 143 项 JS 测试、构建、格式检查及两项定向浏览器检查通过，包括原固定视角绘制预算和默认 8 只松鼠；最终保护条件修改后复跑了松鼠测试和构建。清单核对为 1,081 行。原有构建大包警告仍在。仅本地保存，未发布。

## 2026-11-04 - University Hall 老虎窗与檐口

- 依据已存照片细化 University Hall 的老虎窗山花和侧框，并在四面及双塔檐口增加连续线脚和简化托架。保留原 210 个构件、先前规格、布局、室内和既有植被；来源、四张校园对照、隔离视图及未核实事项见 `docs/university-hall-refinement.md`。整体证据尚不足以认定与 Knight 相当，University Hall 保持 1 级，不自定等级标准。
- 新增含原四丛示意灌木的独立完整外部 GLB，位置、法线和颜色导出往返一致；原校园 GLB 和 Blender 快照未改，没有新的 Blender 快照或逐构件可编辑层级。隔离视角绘制次数维持 2 次，三角形由 10,004 增至 12,420；两组校园视角前后绘制次数一致，未测量真实硬件帧时间。
- 143 项 JS、22 项 Python 和三项相关浏览器测试通过；调整摄影机后复跑校园对照。原固定视角 <180 绘制预算、建筑选择、渲染模式、534 个入口记录和两点碰撞检查通过；生产构建及格式检查通过。首次 Python 测试路径和格式检查失败，修正后通过；原有大包警告仍在。清单保持 1,081 行，仅本地保存，未发布。

## 2026-11-04 - Villard 外立面檐口与塔顶栏饰

- 依据归档 CC0 照片和 UO 调查，细化 Villard 东立面圆窗拱饰、东及两端檐口托架、入口阳台侧栏与四角塔顶栏饰。原 206 个构件、校园布局、灌木、碰撞及室内不变。中央屋顶栏杆候选因画面衔接不可靠而未采用；西面与剧场连接及其他历史细节仍需核验。来源、匹配视图和限制见 `docs/villard-east-refinement.md`，Villard 保持 1 级。
- 新增含原八丛示意灌木的源码校验独立外部 GLB；位置、法线和颜色往返误差为零。原校园 GLB 和 Blender 源未改，没有新 Blender 快照、碰撞或逐构件编辑层级。隔离视角绘制次数保持 2 次，三角形从 6,948 增至 9,780；两组校园视角绘制次数不变，未测真实硬件帧时间。
- 143 项 JS、22 项 Python 和三项浏览器测试通过，包含选择、双渲染模式、原固定视角 <180 绘制预算、534 个入口记录及两处采样碰撞。构建及格式检查通过，原有大包警告仍在。清单保持 1,081 行，仅本地保存，未发布。

## 2026-11-04 - Johnson Hall 浅坡屋顶与檐口

- 在 Johnson 既有平屋面上增加有来源支撑的浅坡四坡屋顶，并为后侧与两端添加连续檐口和托架。原有三个屋顶标记被新屋面遮住，在相同水平坐标的较高处用简化构件表示；其真实身份尚未核实。保留旧后立面层、正面柱廊和铭文、建筑 ID、植被、室内及布局。UO 调查、2024 年公共领域航拍、2012 年 CC BY 4.0 照片、匹配画面和山墙加四坡屋顶仍不准确等限制见 `docs/johnson-rear-refinement.md`；Johnson 保持 1 级。
- 导出含既有示意灌木的源码校验屋顶/后立面叠加 GLB，不含原建筑、正面铭文、导航或碰撞；位置、法线和颜色往返误差为零，没有新 Blender 快照。隔离场景绘制次数保持 13 次，三角形从 8,480 增至 9,660；两组校园视角前后绘制次数一致，未测真实硬件帧时间。
- 143 项 JS、22 项 Python 和两项浏览器测试通过；原固定视角 <180 绘制预算、建筑选择、534 个入口记录和两处采样碰撞通过。构建及格式检查通过，原有大包警告仍在，清单保持 1,081 行。Friendly 山墙屋顶候选与既有老虎窗明显冲突，已留在项目外，未改变其运行时。仅本地保存，未发布。

## 2026-11-04 - Johnson Hall 山墙与四坡屋顶修正

- 依据 UO 历史调查所述屋顶类型及 2024 年航拍，替换上一轮截顶四坡屋顶为有中央屋脊和两端斜面的浅坡形式。两侧示意屋顶标记降低并旋转以贴合新坡面；水平中心、其余外立面、植被、碰撞和室内保持不变。来源、匹配画面及未核实细节见 `docs/johnson-rear-refinement.md`；Johnson 仍为 1 级。
- 新增带尺寸保护的可复用 `gable-hip` 几何及屋脊、坡面、标记接触射线测试。保留旧规格和生成器；新的源码校验叠加 GLB 位置、法线、颜色往返一致。原底模、旧叠加层和 Blender 快照保留；没有新 Blender 快照，叠加 GLB 不含完整建筑或碰撞。隔离视角绘制保持 13 次，三角形从 9,660 变为 9,652；两组校园视角绘制次数一致，未测硬件帧时间。
- 144 项 JS、22 项 Python 和两项浏览器测试通过；建筑选择、入口记录、采样碰撞和原固定视角 <180 预算通过，构建及格式检查通过。标记测试首次误设 0.10 米间距，修正为既有 0.12 米支撑厚度后通过。原有大包警告仍在，清单 1,081 行。仅本地保存，未发布。

### 2026-11-04 — Collier 北立面上层凸窗研究（本地）

参考链接中的 UO 照片，为 Collier House 增加两处上层梯形凸窗及示意阳台栏杆；保留建筑锚点、碰撞配置和室内。旧规格和生成器已保留，独立 GLB 的位置、法线与颜色往返一致；下层凸窗、门廊屋顶关系及现状尺寸仍需核实，建筑继续标为 1 级。同视角校园北/东画面绘制次数维持 60/93；选择、入口、碰撞采样、既有 toon/PBR 预算浏览器测试、145 项 JS 测试和生产构建通过。来源、画面及局限见 `docs/collier-house-refinement.md`。Friendly 屋顶与老虎窗候选经视觉检查后仍隔离。仅保存本地，未发布。

### 2026-11-04 — Collier 下层凸窗与中央门廊（本地）

依据参考照片增加与上层对齐的两处示意下层凸窗，将原整宽门廊收至中间并移除与凸窗冲突的外侧构件；保留建筑锚点、室内和保守碰撞矩形。比例、门廊结构与现状尚未实测，等级仍为 1。三个对应视角的绘制次数维持 60/60/93；建筑选择、入口、碰撞采样、既有 toon/PBR 预算、146 项 JS 测试及生产构建通过。独立 GLB 的位置、法线、颜色往返一致；尚无新版 Blender 快照。来源、对照图和限制见 `docs/collier-house-refinement.md`。仅保存本地，未发布。

### 2026-11-04 — University Hall 双塔细化研究（本地）

参考 UO 资料及许可明确的历史照片，将两端塔楼原示意单拱窗改成三联窄拱窗，并增加简化塔顶栏饰。保留建筑锚点、入口、周围场景、碰撞与室内，以及旧版规格。曼萨德屋面、烟囱、比例、入口通行及现状仍需更多证据，建筑继续标为 1 级。三个校园视角的绘制次数维持 80/36/26；建筑选择、入口记录、碰撞采样、原 toon/PBR 预算、147 项 JS 测试和生产构建通过。独立 GLB 的位置、法线、颜色往返一致，但不是新版 Blender 快照。详见 `docs/university-hall-refinement.md`。仅本地保存，未发布。

### 2026-11-04 — University Hall 曼萨德屋顶研究（本地）

将三处单坡屋顶近似替换为可复用的双坡曼萨德形态，并调整四组塔窗使其与坡面相交且保持可见。早期候选误改了入口构件，现已恢复，并通过逐对象回归验证最终范围。建筑锚点、入口、周围场景、室内和碰撞均保留。坡度、塔窗、烟囱及现状尚未测量，建筑继续标为 1 级。四个对应视角绘制次数维持 80/36/26/121；屋面与塔窗几何、选择、入口记录、碰撞采样、既有 toon/PBR 预算、149 项 JS 测试和生产构建通过。GLB 的位置、法线、颜色往返一致，尚无新版 Blender 快照。详见 `docs/university-hall-refinement.md`。仅本地保存，未发布。

### 2026-11-04 — Friendly 外挑檐口屋顶研究暂缓（本地）

将外挑檐口山墙与 17 个延长顶盖的候选和现有 Friendly 模型对照。UO 2025 调查与初步历史评估对屋顶类型的术语不同；候选远侧顶盖在高角度形成明显块状轮廓。候选、生成器和图片已保留以供审阅，运行时生成器已恢复，Friendly 锁定图层及 1 级状态不变。早期候选西、南视角绘制次数均为前后 77、34；东侧遮挡、北侧相机回退，因此不构成完整场景验证。来源和局限见 `docs/friendly-west-refinement.md`。未导出或发布。

### 2026-11-04 — Villard 屋顶轮廓研究（本地）

依据引用的 UO 调查和立面资料，将主体及四角塔顶共五处单坡屋面改为既有可复用的示意双坡轮廓；保留屋顶包围范围、其余构件、碰撞、入口、植被和室内，并保留旧版规格。西侧与剧院衔接、屋面曲线、精确尺寸和现状尚未核实，建筑继续标为 1 级。东、北、南对应视角绘制次数维持 27/133/21；尝试的西侧相机回退，不能算有效视觉检查。五处屋面几何、选择、入口、碰撞采样、原 toon/PBR 预算、150 项 JS 测试和生产构建通过。独立 GLB 的位置、法线、颜色往返一致，但不是新版 Blender 快照。详见 `docs/villard-east-refinement.md`；仅本地保存，未发布。

### 2026-11-04 — Villard 西侧相机与连接处排查（本地）

确认原西侧视点位于剧院碰撞范围内，触发现有返回逻辑回退；从无碰撞位置建立四个可复现的第一人称视角，并增加原坐标受阻及视点位置的浏览器回归。模型显示一条空隙，但 UO 2025 调查称剧院与建筑相连；2017 年提议连接图不足以证明翻修后的实际构造。等待现状影像或实测图前，保留几何、碰撞和 1 级状态。详见 `docs/villard-east-refinement.md`；仅本地保存，未发布。

另依据 2016 年评估和本地无碰撞视点排查 Chapman 北入口；前景几何遮挡视野，入口与模型的精确对应关系仍未确定，本轮未修改 Chapman 几何。详见 `docs/chapman-west-refinement.md`。

### 2026-11-04 — Susan Campbell 砖砌屋顶山墙研究（本地）

依据 UO 调查和许可明确的 2011 年照片，为长立面增加两处示意砖砌屋顶山墙，并调整相应既有窗框。已验证屋面相交和玻璃可见，其余构件、锚点、碰撞和室内保持不变，旧规格已保留。位置、比例、朝向、庭院入口与现状仍需核实，等级仍为 1。三个软件渲染视角绘制次数维持 87/58/45，部分受遮挡；选择、入口记录、碰撞采样、原 toon/PBR 预算、151 项 JS 测试和生产构建通过。仅含建筑的独立 GLB 位置、法线与颜色往返一致，尚无新版 Blender 快照。详见 `docs/susan-campbell-refinement.md`；仅本地保存，未发布。

### 2026-11-04 — 外部资产来源哈希对账（本地）

核对五座已细化建筑规格及共用外立面生成器的过期下游哈希：逐一确认旧建筑哈希与保留的旧快照一致，再核验当前场景与基础 GLB 锁定并更新记录；保留原来源记录，登记已校验的快照及新版 GLB，未修改场景几何。101 个追踪输出及 169 个归档资产的哈希均与记录一致，22 项 Python 测试通过；以源树数量 600 调用保留逻辑，47 个外部图层通过验证。首次直接探测遗漏重建统计，按预期被输入验证拒绝；补齐后通过。详见 `docs/exterior-source-pin-reconciliation-2026-11-04.md`。仅本地保存，未发布。

### 2026-11-04 — Susan 庭院入口研究（本地）

参考 UO 调查的庭院照片及近似场景映射，在内侧立面增加示意门廊、门和两个较小的保守柱体碰撞盒，并移除冲突的示意窗。精确位置、朝向及无障碍通行尚未核实；原位于南侧的估算互动入口标记未移动，新门不是已接通的互动入口，等级仍为 1。新增碰撞盒与现有导航边在 0.5 米缓冲下无交叉。三个软件渲染视角绘制次数保持 47/47/88；几何、柱体碰撞、选择、入口记录、既有 toon/PBR 预算、152 项 JS 测试与构建通过。仅建筑 GLB 的位置、法线和颜色往返一致；没有新版 Blender 快照。详见 `docs/susan-campbell-refinement.md`。仅本地保存，未发布。

### 2026-11-04 — Fenton 入口与栏杆连接（本地）

依据 UO 调查和州档案，修正东入口装饰拱与矩形门的层次，并连接原先悬空的屋顶栏杆和入口檐口。原建筑轮廓、植被、碰撞和室内不变。参考照片中的台阶因当前地形与门槛高程关系未核实而未建模；体量、尺寸、通行与现状仍有不确定性，等级保持 1。东、斜、南三个软件渲染视角绘制次数维持 54/77/36；几何、选择、入口记录、碰撞采样、原 toon/PBR 预算、153 项 JS 测试与生产构建通过。仅叠加层 GLB 的位置、法线和颜色往返一致，并非新版 Blender 快照。来源及输出哈希和旧记录已更新，详见 `docs/fenton-south-refinement.md`。仅本地保存，未发布。

## 2026-11-04 — Straub 西翼屋顶与顶层研究

参考所链接的 UO 调查，在已有来源锁定的西立面覆盖层添加近似西翼山墙屋顶与浅色顶层带；保留原建筑、既有覆盖几何及碰撞数据。检查三个地面视角与一个俯视视角；西侧与西北侧浏览器对比保留选择、入口数据、采样碰撞与绘制次数，既有草坪性能预算测试通过。导出独立追加式 GLB，重导入的位置、法线与颜色属性一致；来源和导出哈希已登记，保留修改前规格。屋顶确切形态与后翼衔接尚未核实，等级仍为 1，详见 `docs/straub-west-refinement.md`。未发布。

## 2026-11-04 — Fenton 东立面候选暂缓

对照 UO 调查记载的东侧两层原建筑与现有三排通用窗列，试验了隔离立面候选。候选仍露出原窗并产生檐口断裂，故未合入；两个浏览器视角分别保持 54 和 77 次绘制，这只是视觉筛查而非完整导航或性能验证。详见 `docs/fenton-south-refinement.md`；运行时资产和等级不变，仅本地保存，未发布。

## 2026-11-04 — Fenton 源网格过滤与 Anstett 朝向复核

在隔离浏览器实验中从 Fenton 网格移除 144 个索引三角形，两处视角维持 54/77 次绘制；端部立面仍不完整，候选缺少安全校验与交互回归，未合入运行时。另记录 UO 调查的 Anstett 西向入口描述与当前南向覆盖层之间的差异，没有移动入口。详见对应细化记录；未生成新 GLB 或 Blender 快照，仅本地保存，未发布。

## 2026-11-04 — Fenton 东立面受保护窗列修正

逐项验证 144 个待移除旧窗三角形及其 288 个源顶点签名后，合入来源锁定的东立面修正。运行时只克隆并过滤网格，保留其余索引、原 GLB 和建筑身份；来源哈希、几何或目标不匹配时在修改前拒绝。原檐口、入口和碰撞保持不变；转角旧窗及真实比例仍待核实，Fenton 仍为 1 级。浏览器前后对比保留选择、入口数据、采样碰撞和绘制次数，既有绘制预算与步行导航回归通过；构建、156 项 JS、23 项 Python 测试及格式检查通过。独立追加覆盖层导出属性往返一致，但不含基础网格或源三角形过滤；未生成新版 Blender 快照。详见 `docs/fenton-south-refinement.md`，仅本地保存，未发布。

## 2026-11-04 — Fenton 转角低窗及加载测量

依据历史照片，在两处现有斜向转角将最下层过大的通用窗替换为较小低窗；来源校验过滤范围由 144 扩至 168 个三角形。保留修改前规格、上层窗、屋顶、建筑身份、原 GLB 与碰撞。三个核对摄像机位置的前后视角、源文件篡改拒绝、绘制预算和步行导航回归通过，157 项 JS、23 项 Python 测试以及构建、格式检查通过。现有屋顶的替换边界证据不足，本轮未动。当前浏览器对 34.8 MB GLB 进行六次 SHA-256 的耗时为 22.0–23.4 毫秒；少量整体加载对照不能单独量化总开销。导出的追加覆盖层不含基础网格或源过滤，未生成 Blender 快照。Fenton 保持 1 级，详见 `docs/fenton-south-refinement.md`；仅本地保存，未发布。

## 2026-11-04 — University Hall 东西入口台阶

参考所链接的 UO 历史评估，为已有东西入口台阶增加示意实体混凝土翼墙与中央扶手。首版翼墙在斜视中悬空，修正为可复用楔形几何后合入；既有模型构件、屋顶、建筑位置、碰撞、导航和室内保持不变。三个核对摄像机位置的前后视角保留选中、入口记录、采样碰撞和绘制次数；原性能预算及步行导航回归通过。158 项 JS、23 项 Python 测试、构建与格式检查通过。独立替换模型往返校验通过，但不含地形、导航或碰撞，未生成新版 Blender 快照。尺寸与通行性仍待核实，等级仍为 1；详见 `docs/university-hall-refinement.md`。仅本地保存，未发布。

## 2026-11-04 — University Hall 入口台阶碰撞

为两端模型翼墙和中央扶手添加六个受限的全高二维碰撞框，保留修改前规格。按 0.42 米玩家半径模拟，两侧通道仍可通行；以 0.5 米余量筛查，现有导航边均未与碰撞框相交。浏览器前后对比保留全部入口记录及 Johnson 至 University 的 38 点路线，既有步行回归通过。真实台阶通行、垂直运动和无障碍仍未核实；独立 GLB 不含碰撞。等级保持 1，详见 `docs/university-hall-refinement.md`。仅本地保存，未发布。

## 2026-11-04 — Tykeson 上部立面

参考已归档照片与设计方项目资料，将既有来源锁定正面覆盖层调整为两排上部窗列，并调整玻璃立面比例；保留原入口雨棚、植被、基础占位模型、屋顶、碰撞、校园位置和室内。三个核对摄像机位置的视角维持 68/69/98 次绘制，俯视候选维持 82 次；选中、入口、采样碰撞、Toon/PBR 和原性能预算检查通过。追加式覆盖层往返校验通过，不含基础建筑、地形、导航或碰撞，未生成新版 Blender 快照。真实三部分体量及其他立面仍缺失或未核实，等级保持 1；160 项 JS、23 项 Python 测试及构建通过。详见 `docs/tykeson-north-refinement.md`，仅本地保存，未发布。

## 2026-11-04 — Gerlinger 东入口门廊

依据 UO 历史评估和已归档照片，在已定位的 Gerlinger 东立面增加示意柱式入口门廊，保留原覆盖层、门、上层窗、植被、屋顶、基础 GLB 和室内；弧形门廊顶部与真实标高仍待处理。三个核对摄像机位置的视角保留选中、入口数据、采样碰撞及 62/43/101 次绘制，南侧视角受遮挡；几何测试确认门玻璃可见且檐部低于上窗。原 Toon/PBR 绘制预算通过。追加式 GLB 往返校验通过，但不含基础建筑、地形或碰撞，未生成 Blender 快照；新柱仅为视觉几何，不保证通行。等级保持 1，详见 `docs/gerlinger-east-refinement.md`。本地待发布审查。

## 2026-11-04 - 路灯叠加资产生成器哈希更新

共享生成器变更后重新导出既有路灯叠加层，保留旧文件，并验证 3,840 个顶点的位置、法线、颜色及场景合并和材质一致性。运行时几何未变，PROP-01 仍为 1 级。详见 `docs/pilot-lamp-overlay-export-2026-11-04.md`。

## 2026-11-04 - Johnson 后立面上层窗与横带

依据既有历史照片，为后立面增加示意性中央上层窗、遮阳篷及横带。两个视角保持 56/71 次绘制、选择、入口和采样碰撞；独立叠加 GLB 的位置、法线和颜色重导一致。保留旧源码，未修改室内或碰撞；尺寸及现状未实测，仍为 1 级。详见 `docs/johnson-rear-refinement.md`，仅本地保存。

## 2026-11-04 - 固定人物原型（本地）

在 Deschutes 附近加入有来源标注的风格化人物原型，包括经过碰撞采样的短路径与端点停顿、地图标记、轻量交互标签、接近台词和含资料链接的人物卡。复用骨骼角色并程序化制作格纹与配饰；用户给出的台词为游戏脚本，外貌尺寸未经测量。详见 `docs/fixed-person-dan-carrere.md` 与预览图。仅本地保存，等待用户审核，暂停上线。

## 2026-11-04 - 固定人物建筑遮挡（本地）

为人物标签和气泡增加限频的两点建筑遮挡判断，未改变已审核人物外观。真实场景中的桌面和触控遮挡／无遮挡视角、人物卡、路径、178 次绘制预算及低帧率回归通过；局部遮挡为近似处理，尚未检查树木。详见 `docs/fixed-person-dan-carrere.md`。仅本地保存，等待气泡参考图核对。

## 2026-11-04 - 固定人物对话气泡参考

按用户提供且由母线程目视核对的参考调整为白色圆角气泡、柔和阴影和左下尾巴；放在人物右上方并避开姓名。参考图未再分发，已审核的人物外观不变。详见 `docs/fixed-person-dan-carrere.md`，上线验证待完成。

## 2026-11-04 - 六视角测试夹具效率

CI 模式完整浏览器回归中 168 项通过，Gerlinger、Tykeson 和 University Hall 的六视角比较各触发原 90 秒超时；原始用例独立复测有两项复现。每项比较复用一个浏览器上下文、两版各用新页面并清理本地存储及 Cookie，全部镜头、截图、断言和 90 秒限制保持不变。三项隔离 CI 复测通过；失败轨迹保留在本地任务工作区，上线前重跑完整回归。

## 2026-11-05 - 固定人物悬浮卡（本地）

人物资料卡改为人物旁的非模态悬浮卡，依据可用空间左右或下方避让并限制在视口内。卡片打开时人物路径仍暂停；玩家或相机移动时卡片跟随，人物离开视野或被遮挡时关闭。保留 Escape、关闭、焦点恢复、模型和标签点击及触控，台词与资料不变。本地验证：164 项单元测试、生产构建、格式检查、4 项人物桌面／触控与遮挡浏览器测试和 5 项现有建筑卡浏览器测试通过。未重跑完整浏览器套件；此前 Linux CI 超时仍未解决。已获用户授权准备发布。

## 2026-11-05 - 总览缩放和角色移动速度（本地）

将建筑与固定人物标签上的总览滚轮事件转发给现有轨道控制，避免平移后标签移到鼠标下方吞掉缩放。键盘默认速度改为原奔跑速度 4.6 米/秒，Shift 奔跑为 9.2 米/秒；触控摇杆仍为连续速度，上限 9.2 米/秒，步行动画阈值同步更新。室内共用移动逻辑。验证通过：165 项单元测试、生产构建、格式检查、平移前后桌面滚轮边界及标签滚轮、平移后触屏捏合、4 项移动端控制、5 项建筑卡，以及每秒一帧奔跑测试。两项人物卡测试两次失败；使用 HEAD 版本的本次改动运行时模块对照时，在相同断言处失败，人物卡问题仍待解决；没有重跑完整浏览器测试及 Linux CI。HEAD 原有 wildlife.js 模板锁哈希不一致，本次未修改。仅隔离分支本地修改，未发布。


## 2026-11-05 - 触屏缩放边界与人物卡排查（本地）

扩展浏览器回归，使用真实双指手势分别在平移前后到达原有的轨道距离 12 和 6000；桌面和触屏两项测试通过。两项已有固定人物测试使用 HEAD 版本的本次修改运行时模块仍可复现：人物行走使标签移动，Playwright 在悬停可暂停人物之前等待目标稳定；手机卡片打开时先处于 (0, 0)，下一次画面更新才定位到人物旁（50 毫秒时观察到）。这些问题尚未解决；没有修改人物行为或测试断言。43 个模板锁文件中，本次三个修改文件的覆盖哈希和上游锁均匹配；仅 wildlife.js 不匹配，其实际哈希与 HEAD 一致且未登记覆盖项。未推送或部署。

## 2026-11-10 - 松鼠近景细节及人物卡首帧定位（本地）

为既有 CC0 衍生通用松鼠增加原创炭色鼻尖和克制的胸部／毛色顶点色。源几何、轮廓、布置、路线和原 GLB 均不变；细化后仍为一个绘制对象、1,060 个三角形，并释放合并用临时几何。新增独立 GLB 经重新导入核验，3,180 个位置、法线和颜色值误差均为零；旧导出保留。限制与前后图见 `docs/squirrel-eyes-2026-11-04.md`，LIFE-01 保持一级。

人物卡打开后立即同步计算人物旁的锚点，消除先出现在左上角再下一帧定位的闪现；后续更新复用同一计算。新增桌面／手机同一任务内即时断言，原实现 0/2，修复后 2/2；相关人物卡与遮挡浏览器回归共 6/6 通过。既有移动目标测试先聚焦标签暂停行走，再真实点击，未删减交互断言。

目前验证：169 项 JS 单元测试、23 项 Python 单元测试、生产构建、语义活动、校园扩展和地表校验通过；松鼠校园批处理浏览器回归通过。恢复既有天空归档的 LF 工作副本字节后，189 个源／模型文件校验通过（无 Git 内容变更）。明确登记此前漏记的 wildlife 下游覆盖，未改变上游模板锁。全目录格式检查使用自动行尾通过；默认检查仍报告既有 Windows CRLF 工作副本差异，未批量改动无关文件。保留既有声音大包警告。未运行完整浏览器套件或 Linux CI，未推送／部署；剩余额度不可见。

## 2026-11-10 - Knight 图书馆实心阳台轮廓（本地）

依据已归档 CC-BY-4.0 照片，为北立面三个阳台增加实心石栏板、侧回墙、压顶和渐收底部。源哈希固定附加层含 21 件并合为一个网格。原建筑 GLB、轮廓、窗户、入口与碰撞不变。前后浏览器测试通过：绘制调用 42→43，采样碰撞与入口不变，无页面错误。图像和限制见 `docs/knight-refinement.md`：尺寸、雕刻和当前状况未核实，此为单视角验收。Knight 保持二级。未推送／部署。

## 2026-11-10 - 集成复验与归档字节保护（本地）

14 项选择性浏览器集成测试全部通过：建筑卡 5 项、Overview 平移缩放 2 项、低渲染频率奔跑 1 项、人物打开／交互／遮挡 6 项。使用 direct-node Vite 和唯一严格端口，避免误测其他工作副本；没有放宽浏览器或运行时断言。缺失信息警告由通过的容错测试主动模拟。本结果替代此前网络中断的局部导航测试，不代表完整浏览器套件或 Linux CI。为已有校验值的天空历史 JS 归档增加精确的 `-text` Git 属性，防止 Windows 检出转换其字节；归档内容和哈希未改变。未推送／部署。

## 2026-11-10 - Knight 高窗深度与可复用分层导出（本地）

增加七扇高窗的来源支持砖石窗侧／顶壁，独立源哈希固定图层，42 件合为一个网格；保留玻璃开口、空白学科牌和完成的阳台。这是围绕现有窗面向外增加厚度的解释性造型，并非实测窗洞；Knight 保持二级。正／斜角前后浏览器检查增加实际人物坐标与朝向断言，防止被拒视点回落到默认出生点后产生伪验收。纠正后的两视角均通过，采样碰撞／入口不变，无页面错误，绘制调用分别 44→45、41→42。保留既有树木遮挡。见 `docs/knight-refinement.md`。

阳台和窗洞层各导出为独立可复用 GLB，记录来源／生成器哈希与真实生成时间。重新导入位置、法线、颜色误差均为零，本地与浏览器构造一致，材质和身份亦通过。导出器只接受两个固定 Knight 图层、显式 localhost 端口及新文件；不包含原建筑、碰撞或 Blender 场景。保留原证据，可分享核验记录移除工作站路径。见 `docs/knight-standalone-export-2026-11-10.md`。

本轮最终检查：173/173 项 JS 单元测试、生产构建、自动行尾格式检查及 191 个归档源／模型校验通过。另有上文 14/14 集成浏览器回归及 Knight 专项视图通过；未运行完整浏览器套件或 Linux CI。既有几何与证据保留。未提交、推送或部署。

## 2026-11-10 - Gerlinger 砖饰、Johnson 柱头及证据纠正（本地）

Gerlinger 东立面新增 36 块中央交错浅砖饰和 15 件克制窗冠，保留窗洞和遮阳棚。目视发现悬空的外角候选后已剔除，保留部分按实际源网格定位。正／斜检查入口与采样碰撞不变，绘制调用 64→65、44→45。Johnson 北面六柱增加十二个原创简化涡卷，保留牌文与原柱体；2,832 三角形图层正／斜验证为 81→82、86→87。两者保持一级，独立 GLB 和属性零误差重导入证据已保存，见各自日期文档。整体场景预算另行检查：全量诊断随后测得 182 次绘制，超过既有 <180 阈值，正在实现严格验证的图层合批，不抬高阈值。

Johnson 扶手审查纠正此前候选前提：实际生成器和 GLB 已有两道扶手，不能再无依据增成四道，因此没有改扶手。库存补充证据但未改变状态／等级，总数核对为 1,082 行，包含后来新增的固定人物。另将本地登记的 Knight 阳台 output digest 改为原始 JSON 精确字节哈希，而非 LF 归一化值；源 JSON、presentation pin 与导出本来一致，均未改变。

Windows autocrlf 改变了未修改的自行车架、天空和随机模板生成器工作字节，导致精确导出来源检查失败。GLB 内嵌哈希与 Git HEAD／LF 源字节一致。只恢复这些规范 LF 字节并增加精确文件属性保护，没有改变几何、导出校验值或断言。稳定浏览器复验待完成。未推送／部署。

## 2026-11-10 - Tykeson 雨棚、键盘访问及绘制预算恢复（本地）

将 Tykeson 两块既有雨棚板细化为框肋／玻璃色分格，并增加避开窗洞的上部竖向板缝。原 52 对象 JSON 完整保存，其余 50 件完全不变。两个实际视点均保持 71 次绘制、入口和碰撞不变，新独立 GLB 重导入零误差。玻璃色材质仍不透明、间距为推断、隐藏体量未解决，均如实记录；保持一级。

建筑卡打开／切换时同步定位；桌面／手机同任务即时回归在旧实现失败、修复后通过。键盘 Enter／Space 可原生激活标签与按钮，不再被全局移动快捷键吞掉；键盘打开卡片接收焦点，关闭安全恢复，pointer 打开不抢焦点，Tab 不被非模态卡片困住。10 项相关浏览器测试通过，并通过加强后的键盘进入测试。

不删几何、不抬阈值，恢复整体绘制预算：三对固定来源同建筑图层仅在 JSON 精确哈希、生成几何、静态变换、材质和唯一资源所有权全部验证后合批。位置／法线／颜色与射线命中身份保留，植被和独立导出保留。实测优化前 182、后 179，既有 toon／PBR <180 测试通过。合法历史配置 pin 不参与新合批，仍独立显示；当前支持 pin 下的损坏则事务性拒绝。历史前后测试保留所有非绘制字段的精确断言，只允许绘制减少或相等，而非强迫冗余工作。

Git 属性固定规范源行尾，Windows 下严格 viewer 哈希和默认格式检查通过；三个原本以 CRLF 保存的历史导出器作为精确字节例外保留。旧生成 receipt 原始字节哈希未改，见 `docs/source-byte-normalization-2026-11-10.md`。全量套件仍为诊断，须在稳定版本复验变化／HMR 导致的失败后才能结论。未提交、推送或部署。

## 2026-11-10 - 冻结版本当前浏览器套件验收完成（本地）

当前 144 文件中的 186 项浏览器测试全部通过：稳定主批 182/182，另补四项固定人物测试，零跳过、零 flaky。两个稳定批次之间源码／场景／测试的原始 SHA-256 全树均无变化。这是同一冻结状态的两批完整覆盖，不冒称单次 186 项调用。此前非冻结诊断的 163 通过／14 失败报告原样保留，14 项均在上述修复与稳定复验后通过。真实时间与报告哈希见 `docs/browser-validation-2026-11-10.json`。

配套检查通过：183 项 JS 单测、23 项 Python 测试、生产构建、默认格式检查、全部 43 项 viewer 基线／覆盖原始哈希、登记输出与 195 个源／模型文件校验。保留既有声音大包警告。Windows Chrome／SwiftShader 验收不等同 Linux CI、真实移动 GPU 性能或线上部署验证；隔离导出测试人为移除 DOM 后的 console 警告保留在原日志。未提交、推送或部署。后续 Susan Campbell 来源支持候选仍是计划，不是已完成几何。

## 2026-11-10：后续本地细化批次（进行中）

在上一批冻结代码通过 186 项浏览器测试后，继续获授权的 UO 细化。Susan Campbell 两个有历史照片支持的小拱形细节正在加入现有合并层，并保留完整修改前规格。已更新本地来源哈希，视觉、导出和回归验收仍待完成。此前验收仅适用于上一检查点，不自动覆盖新几何。未提交、推送或部署。

### Susan／人物控件本地结果（集成复测前）

- Susan：原有 463 个构件全部保留，按归档 2011 年照片增加两个浅拱饰的 8 个部件，保留原始规格快照，仍为 1 级。真实相机正面／斜角对照通过，draw calls 为 81→81 / 79→79，入口与碰撞不变。独立 GLB 642704 字节，SHA-256 `40b507d808bab0d438e7481b572a0f03631a409fa68bb7e882c08b27efaffb25`；17808 个位置／法线／颜色属性回读误差为零。初始被树干遮挡的正面证据已替换为无遮挡的局部立面近景，不声称完整建筑视图。不确定的凸窗暂缓。
- 人物控件：标签／关闭按钮按空格原先错误触发角色跳跃。两项新增测试在修复前失败；小范围保留按钮原生空格激活并阻止传播至移动后，8 项相关浏览器测试通过，Enter／Escape 仍受验证。
- 本地生产构建及标准格式检查通过，冻结定向集成回归正在运行；此前完整测试记录独立保留。未提交、推送、部署。

### Susan／人物批次验收

冻结后的定向浏览器回归 **27/27 通过**，无失败／跳过／不稳定用例，耗时约 4.7 分钟；源码、浏览器测试与场景前后哈希一致。全局 draw calls 维持 **179（小于 180）**，错误来源哈希的负向测试仍有效。当前全部 JS 单测 **186/186**、Python **23/23** 通过，构建、格式、viewer 哈希及 **197** 项归档资源记录验证通过。见 `docs/browser-validation-2026-11-10-round2.json`。此次定向复测补充而非替代上一批 186 项完整浏览器记录。仅本地未提交。

## 2026-11-10：Friendly Hall 圆柱批次（进行中）

在 Susan／人物控件验收检查点之后，四根照片明确支持的独立门廊柱仅从方柱改为现有八边形圆柱。所有位置、尺寸、材质及另外 486 个对象保留，原规格与嵌套来源记录已保存。已更新本地来源哈希，最终视觉、导出及回归验证尚待完成。未提交、推送、部署。

### Friendly 批次验收及有依据的收口

语义上仅修改四根柱的 shape；另外 486 个对象、尺寸、材质、位置、碰撞和导航完全不变。新规格序列化为 LF，同时完整保留原始字节快照，因此 Git 文本差异比语义改动大。建筑仅增加 80 个三角形，不增加 draw calls。三处真实相机对照通过；独立 building-only GLB（796100 字节；`cc96fee2b2bf1564a3deb81335557cb1a3e9e9d87bc955fc5f862e1ea2f4311a`）的 22068 组位置／法线／颜色属性回读精确一致。导出 stdout 凭证后补记录真实记录时间，不虚构未知导出时间。

最终冻结定向浏览器回归 **7/7 通过**，零失败／跳过／不稳定用例，源码、测试和场景哈希未变；固定场景预算仍为 **179**。见 `docs/browser-validation-2026-11-10-round3.json`。全部 **187 项 JS 单测**、构建、标准格式检查通过；**43** 项模板／覆盖原始哈希及 **199** 项归档资源记录均验证通过。未改动的 Python 范围已在上一批通过 23/23。

限定复核 University Hall、Villard Hall、Gerlinger Annex 后，没有可靠的新小改动：可见饰件多已实现，剩余屋顶映射需要更好证据，Annex 照片已有建筑身份警告。见 `docs/refinement-candidate-audit-2026-11-10-c-stop.md`。本批据此收口，不编造几何或无意义消耗额度。无法读取剩余额度。全部改动仍为本地未提交，未推送、部署或宣称新 upstream pin。

## 2026-11-10：继续资料与交互质量复核（进行中）

几何检查点后，按持续工作要求检索新的公开来源，不重复耗尽的旧照片候选，并复现实际交互缺陷。照片归档 README 数量陈旧：已按原始字节核验全部 23 条 manifest 记录，双语数量修正为 15 个照片文件、2 个航片子集、5 个设计图和 1 个纹理。保留文件不全是当前有效建筑参考，Gerlinger Annex 既有身份警告继续明确保留。未新增或改许可图片。新复现的人物标签鼠标／键盘焦点冲突正在限定范围修复与验证。未发布。

### 新来源 Annex 与人物焦点结果（集成待完成）

- 重新查证 UO 官方调查，并独立查看照片楼牌与方位图，确认现代 Annex 北面，与误标的既有 Commons 图区分。官方图片未核实开放图片许可，仅保留链接，不新增源图片或纹理。5 条深 0.03 米的浅槽是基于现有模块的风格化解释，不宣称实测缝数／间距。仅重分上部面板，另外 83 个对象、立面包络、碰撞和入口记录不变，实际射线验证 0.03 米槽深。环境／斜视／近景 draw calls 39/38/36 均不增加，未移动或隐藏树木。
- Annex 导出 179300 字节，SHA `9572877db1ce9a010e09f87eddb953926bd38faaf4bcb782ba7bd30776ed7bf8`；建筑 2700、植被 2208 个顶点的位置／法线／颜色回读精确一致。保留原 stdout，未知导出时间保持 null。
- 复现人物标签鼠标离开误清键盘焦点状态（修复前 0/1）。分离模型悬停、标签悬停及焦点后，10/10 相关浏览器检查通过，包括反向 blur、隐藏／销毁清理及不抢其他输入焦点。
- 全部 189 项 JS 单测、构建及标准格式检查通过。冻结 16 项集成回归正在运行，未发布。

### Annex／人物批次验收

冻结集成 **16/16 通过**，144.9 秒，无失败／跳过／不稳定用例，runtime／scene／browser 测试哈希无漂移。全局 draw calls 仍 **179**；Annex 环境／斜视／近景维持 **39/38/36**。当前 189 项 JS 单测、构建／格式、43 项 viewer／模板原始记录、201 项资源注册记录及 23 项参考图片归档记录均验证通过。见 `docs/browser-validation-2026-11-10-round4.json`。仅本地未提交；此检查点后继续独立来源研究。

## 2026-11-10：Chapman 西面浅浮雕批次（进行中）

独立复核确认西入口凸出部缺少照片可见的浅拱节奏，其他立面既有饰件不在此次范围内，限定 10 米范围，用原有生成器并完整保留 144 个对象。使用 UO 官方资料仅链接参考；新低清照片为 attribution-only，不在固定归档白名单内，聚焦检索的 CC／公有领域替代均为其他大学同名楼。未伪标许可、放宽 CI 或公开入库照片。本地来源哈希已更新，视觉／导出／回归待验。固定参考资料检查器的现有 23 项记录通过，语义活动、校园身份和地表检查亦通过。

### Chapman 与原生按钮结果（集成待完成）

Chapman 原有 144 个对象完整保留，新增 121 个部件，形成连续浅石带和 12 个深 4 厘米的拱形浮雕。首版独立拱看似悬挂马蹄，已拒绝，未因测试通过就接受。等价旋转规约至现有校验范围，未放宽校验；近景／斜视相机也已修正，真正显示檐带。最终三视角局部 draw calls 109/44/41 均不变。原 144 对象测试改为精确保留前缀与明确新增数，并非宽松不等式。

独立 overlay GLB 为 419904 字节，SHA `90ebcc700a8809c30242066f3f8877344f53c6e7cf8d56e726e7c5c704d5573d`，建筑 10872、灌木 720 个顶点，位置／法线／颜色回读误差零。原 stdout 保留，未知生成时间保持 null。

再复现一个真实键盘缺陷：Follow 和 Settings 按钮把空格当成世界跳跃（修复前 0/2）。全局键处理仅对原生按钮目标的 Space 返回，保留原生激活；viewport 空格仍跳，鼠标点 Follow 后 W 仍走。8 项本地相关测试通过。upstream 基线未变，本地覆盖已明确记录哈希。冻结 15 项集成回归正在运行。未提交／推送／部署。

### Chapman／原生按钮批次验收

冻结集成 **15/15 通过**，132.5 秒，无失败／跳过／不稳定用例，源码／场景／浏览器测试哈希未变。Chapman 视角预算 **109/44/41** 不变，全局 **179**。原生按钮激活、viewport 跳跃、W 移动、人物／建筑键盘操作以及 overview 滚轮／捏合／慢帧回归通过。当前 **191 项 JS 单测**、构建／格式、43 项 viewer 原始哈希、203 项开放资源记录及全部 23 项参考图片记录通过。见 `docs/browser-validation-2026-11-10-round5.json`。此次补充既有完整／定向记录，不宣称再次全量浏览器测试。未提交、推送或部署。

## 发布收口，2026-11-10T22:09:23.045485+00:00

用户要求结束当前批次、记录、推送部署后停止。未再启动实现。最新 Carson 候选明确保持未实现；搜索／触屏只读复核 6/6 通过，无代码改动。额外合批候选因语义桶不兼容或已有合批而否决，没有安全新增收益。

从现有 main 基线 `8cbb19b71268090c086a8ec2eb25ed8476137fb3` 发布已本地验证的 11 月 10 日完整批次。刚 fetch 确认与 origin/main 无 ahead/behind 分歧。使用已有 GitHub Pages 流程，不改变凭证、权限或托管设置。发布 commit 及实际 workflow／部署结果由此记录之后的 GitHub 记录，不在这里预先宣称成功。此前 local/pending 描述为历史。发布验证后不再继续细化。
