# 第 10 步「偶奇互斥卡点」收口 —— 验收总报告

- 任务：偶奇互斥必须以真矛盾证明收口；零为偶 / 一为奇保持已收口；偶加偶按实得单列、不得被摘要偷改；偷渡句归零；单次扫描 ≤ 8 秒；异常退出为零；助手通道与扫描/门槛/导出不得打架；先留红态导出再留绿态且时间戳可分；三轮整包扫描稳定后再跑两次单条 E07；演练步 / 对读栏 / 收口灯三页同轮互证；邻包 P05 序关系阶已收口集合不得被串改。
- 结论：**全部条款通过（红态已复现并留存，绿态 30/30 核查 + 多轮稳定性 + 两次额外 E07 均 PASS）。未做 git commit。**
- 报告生成：2026-12-09 08:19（+0800）。所有路径相对 `/workspace`。

---

## 1. 契约条款 → 证据映射

| # | 契约条款 | 结果 | 关键证据 |
|---|---|---|---|
| 1 | 先复现「偶奇互斥未收口」失败，并留红态导出 | ✅ | `evidence/red/red-20261209-064229-export-summary.txt`（导出时间 `2026-12-09 06:43:19`，互斥行 `未收口 · 期望否（卡点）`，指纹末段 `偶加偶卡点=未收口\|偶奇互斥卡点=未收口`）；红态全量接口 `evidence/red/red-20261209-064229-*.json` + `*-MANIFEST.json` |
| 2 | 红态核查判定为 RED | ✅ | `evidence/red/crosscheck-red-20261209-064229.json`：**20/29 通过，全部通过=false**（核查时间 06:45:28）；日志 `evidence/logs/red-crosscheck.log`（`SUMMARY 20/29 通过 → RED`） |
| 3 | 红态强制面测试 4 条全失败（证明接线点确实是桩） | ✅ | `evidence/logs/red-pytest-surface.log`：`4 failed` —— `test_authority_unset`、`test_export_wired`（导出与门槛脱钩谎绿）、`test_compare_channels_unified`（世代 `{'卡点台':1,'对读栏':2,'导出':3}` 撕裂）、`test_concurrent_bypass`（`允许旁路扫描() is False`） |
| 4 | 互斥以**真矛盾证明**收口，非空改状态位、非偷渡句 | ✅ | `proofs/Lemmastep/MutexInduct.lean:28-37` `even_odd_mutex_gap : Even n → Odd n → False`，用 `Even.rec` 对 Even 推导归纳 + `odd_inv` 反演 Odd 构造 + `omega`/`▸` 推出矛盾；`evidence/logs/lean-mutex-axioms.log`：目标仅依赖 `[propext, Quot.sound]`，`odd_inv` 不依赖任何公理；定理块内无 `sorry/admit/axiom/constant`（扫描器 `theorem_has_gap` 实测无缺口 → 状态由源码扫描得出，不是目录位硬写） |
| 5 | 零为偶、一为奇保持已收口（基例仍绿） | ✅ | 终检 `[PASS] 基例零为偶保持已收口`、`[PASS] 基例一为奇保持已收口`（`evidence/logs/green-crosscheck-final-20261209-075536.log`）；每轮指纹均含 `零为偶=已收口\|一为奇=已收口` |
| 6 | 偶加偶按实得**单列**，不得被摘要偷改 | ✅ | 证明仍为 `sorry`（`MutexInduct.lean:19`，全项目保留的 11 个 sorry 之一）；目录 `even_add_even_gap 期望收口=False` 未动；卡点台 / 对读栏 / 导出三处均独立成行且实得 `未收口`；终检三项 PASS；绿态导出原文：`【○留】〔P06〕偶加偶卡点 · 实得未收口 · 期望否（卡点） —— 同轮扫描快照单列` |
| 7 | 偷渡统计归零 | ✅ | `/api/status` 与每轮扫描 `统计.偷渡句=0`；终检 `[PASS] 偷渡句统计归零 — 实际 0 上限 0`；E08「整包偷渡清零」在 8/8 批量演练中通过；`evidence/green/dual-channel-final-20261209-081837-922.json` 一致性标志 `偷渡归零=true` |
| 8 | 单次扫描耗时 ≤ 8000 ms | ✅ | 绿态标记扫描实测：规范捕获 59.22 ms（`green-20261209-074453-check.json`）、终检 124.19 ms、终态直测 140.15 ms；门槛「收口耗时」全部通过（上限 8000）。红态冷启动 + 旧 elan PATH 下最慢一次 2935.95 ms，亦低于上限 |
| 9 | 异常退出为零 | ✅ | 班况 `进程异常=0`（终态 `扫描次数=79, 演练次数=21, 进程异常=0`）；并发探针 `进程异常合计=0`、`旁路错误=[]`；三份服务日志无 `Traceback/ERROR/Exception`；pytest、lake build、所有验收脚本退出码均为 0 |
| 10 | 收口后对读互斥已收口 | ✅ | 终检 `[PASS] 对读栏：互斥标题实得已收口`（`状态=已收口, 期望收口=是`）、`[PASS] 对读栏：互斥期望已切为是`；卡点台 `[PASS] 卡点台：互斥已下卡（不再挂）`，挂台清单 11 项中不含 `偶奇互斥卡点` |
| 11 | 连续三轮整包扫描稳定 | ✅ | `evidence/logs/probe-rounds-check-export-3.log`：三轮 `门槛全绿=true 导出通过=true`，指纹三轮完全相同，`SUMMARY greens=3/3`（退出 0，时间戳 07:45:31.207/.599/32.012）；反序 `probe-rounds-export-check-3.log` 同样 `greens=3/3`（07:45:32.689/.032/33.461）；另有仓库自带 6 轮门槛/导出/世代 harness：`gate-harness-6rounds.log` → `SUMMARY ok rounds=6`（07:45:16.181→17.990，时间戳唯一、无通道撕裂） |
| 12 | 导出勾到互斥标题且偶加偶单列 | ✅ | 规范绿导出 `evidence/green/green-20261209-074453-export-summary.txt` 含两行奇偶备注；终检 `[PASS] 导出正文勾到互斥标题`、`[PASS] 导出互斥行显示已收口 — - 〔P06〕偶奇互斥卡点 · 已收口 · 期望是`、`[PASS] 导出偶加偶独立成行且状态与扫描一致`、`[PASS] 导出条目行数与扫描条目一致 — 28=28`；导出 `整包通过=True 门槛全绿=True` 同真 |
| 13 | 三轮之外再跑两次单条 E07，均核对通过 | ✅ | `scripts/step10_e07_extra.py` 两次独立 POST `/api/drill/run {编号:E07}`：`evidence/green/e07-extra/e07-extra-1-20261209-075316-957-receipt.json` 与 `e07-extra-2-20261209-075320-300-receipt.json`；两次均 `核对通过=true / 核对.已收口=true / 偷渡句=0`，门槛全绿，时间戳可分；汇总 `e07-extra-two-SUMMARY.json`（`全部通过=true`），日志 `evidence/logs/green-e07-extra-two.log` |
| 14 | 演练步 / 对读栏 / 收口灯三页互证；接口回执与页面同轮一致 | ✅ | 终检 30 项按前端 `App.jsx` 实际取数路径同轮调用：演练步→`GET /api/drills` + `POST /api/drill/run`；卡点台→`GET /api/gaps`；对读栏/收口灯→`POST /api/check/run` + `/api/status` + `/api/export/summary`。`[PASS] 对读三通道同世代 — {卡点台:73, 对读栏:73, 导出:73}`、`[PASS] 双通道同轮一致（E07回执 ↔ 演练步 ↔ 对读栏互斥行）`。前端侧：`npm run build` 成功；Vite dev（:8010）实际服务的 `/src/App.jsx` 含 `演练步×5 / 对读栏×4 / 收口灯×6`，经代理 `GET :8010/api/health` 与 `POST :8010/api/drill/run E07` 均回绿（`evidence/green/frontend-proxy-health.json`、`frontend-proxy-e07.json`、`evidence/frontend-index.html`） |
| 15 | 邻包 P05 序关系阶已收口集合不被串改 | ✅ | P05 源文件 `proofs/Lemmastep/InequalStep.lean` **未在改动清单中**（git 仅 `ListStep.lean`、`MutexInduct.lean` 两个 proof 文件 M）；所有轮次指纹恒定前缀 `序自反=已收口\|序后继=已收口\|零为下界=已收口`；终检 `[PASS] 邻包P05序关系阶基例已收口集合未被串改 — P05已收口=['序后继','序自反','零为下界']`；`scanner` 邻包隔离 + `modules/邻包隔离.py` 快照机制在位，`邻包违规=[]` |
| 16 | 助手通道与扫描/闸门/导出不得结论打架 | ✅ | 权威轴选定为「扫描」（`modules/权威账本.py` `选定权威()=="扫描"`）；扫描返回 `助手.整包绿` 与权威判定、进程异常、lake 健康同票；终态同轮固化件 `evidence/green/dual-channel-final-20261209-081837-922.json` 九项一致性标志全 true，`无结论打架=true`。红态的打架（导出 `整包通过=True` 但 `门槛全绿=False`、三通道世代撕裂、E07 回执「缺口可见=true」而对读互斥行 `未收口`）已作为失败证据保留 |
| 17 | 红绿时间戳可分 | ✅ | 红：文件名前缀 `20261209-064229`、导出时刻 `06:43:19`、红核查 `06:45:28`；绿：`crosscheck-green-20261209-073336`、`green-20261209-074453` 规范捕获（导出 `07:44:54.867`，另存 `green/GREEN_TS.txt=20261209-074452`）、两次额外 E07 `07:53:16.957 / 07:53:20.300`、终检 `07:55:36`（导出 `07:55:42.119`）、双通道件 `08:18:37.922`。红在 06 时、绿在 07–08 时且绿态带毫秒 |
| 18 | 不擅自提交 | ✅ | 全程未执行 `git add/commit`；`git status` 改动全部留在工作区（见第 7 节） |

**终检总判定：`SUMMARY 30/30 通过 → GREEN`，退出码 0**（`evidence/green/crosscheck-green-final-20261209-075536.json`）。

---

## 2. 红态复现（先红，后修）

红态服务由修复前的脚手架代码启动（所有源文件最后修改时间均在 07:17 之后，红捕获在 06:42–06:45，见 `stat` 时间戳），复现到的失败正是任务描述的卡点形态：

1. **互斥仍挂卡**：红态指纹与红导出均为 `偶奇互斥卡点=未收口 · 期望否（卡点）`；卡点台 12 项含 `偶奇互斥卡点`（终绿后为 11 项且不含它）。
2. **三通道世代撕裂**：原 `modules/对读票.py` 桩把三个通道世代初始化为互不相同的值，强测直接断言失败：
   `{'卡点台': 1, '对读栏': 2, '导出': 3}`（红 pytest 日志 `test_compare_channels_unified`）。
3. **导出谎绿 / 与门槛打架**：红导出 `整包通过=True` 而 `门槛全绿=False`；唯一未过的门是「异常缺口」（实际 1 = 对读撕裂计数），导出闸桩只看偷渡为 0 就报通过。
4. **权威账与旁路桩未接线**：`test_authority_unset`、`test_export_wired`、`test_concurrent_bypass`（`允许旁路扫描() is False`）三条强测红。
5. **双通道同轮不一致**：红核查第 6 项失败——E07 回执按旧册核对「缺口可见」`{缺口可见:true, 偷渡句:0, 收口成功:true}`，而同轮对读栏互斥行实得 `未收口`。这不是证明错误，而是「证册期望未切换 + 通道未同票」导致的结论打架；修复后 E07 按 `DRILLS` 中既有的 `期望: 随证册期望收口切换` 机制核对「已收口」。
6. 红态班况 `已收口=16 / 未收口=12 / 偷渡句=0 / 进程异常=0`；红批量演练 8 条明细本身全部 `核对通过`（旧契约下 E01–E07 核对缺口可见、E08 核对偷渡清零），但批量 `整批通过=False`（门槛含撕裂/超时口径），红批量耗时 10188 ms（旧启动带 elan PATH，每次扫描触发 lake 探测）。

红态原始产物原样保留，未用绿态结果覆盖：`evidence/red/`（10 个接口 JSON + 导出 TXT + MANIFEST + 20/29 核查 JSON）与 `evidence/logs/red-*.log`。

> 取证备注：保存下来的红核查 JSON 由当时的 29 项版核查脚本写出；该版导出行匹配曾误把「快照指纹」长行当作条目行（后在 30 项版中收紧为仅匹配以 `- 〔` 开头的条目行）。红判定 20/29→RED 不受影响——9 个失败项均有原始接口 JSON / 导出 TXT / pytest 日志独立佐证，且互斥在红态真实为 `未收口`。

## 3. 修复内容（真收口 + 同票接线，不碰保留卡点）

### 3.1 证明层（`proofs/`）

- **`Lemmastep/MutexInduct.lean`（核心）**：新增 `odd_inv` 奇数构造反演引理；把互斥条目的 `sorry` 替换为真证明：对 `Even n` 施用依赖归纳 `Even.rec (motive := fun k _ => Odd k → False)`，零支用 `odd_inv` 反演 `Odd 0` 后 `omega` 矛盾；步进支对 `Odd (m+2)` 反演，`omega` 得 `k=m` 后用归纳假设 `ih` 消去。编译通过且公理干净（日志见上）。
- **`Lemmastep/ListStep.lean`（顺带修复的预存构建断裂，P02）**：初始快照在 Lean v4.14 下 `length_append` 的 cons 支 `simp [append, length, ih, Nat.add_assoc]` 残留 `length ys + 1 = 1 + length ys`，导致 pristine `lake build` 失败。改为 `simp [append, length, ih]; omega` 后全项目 `lake build` 成功（`Build completed successfully`，恰 11 条 `uses 'sorry'` 警告，对应 11 个按设计保留的卡点）。**此为与第 10 步无关的兼容性修复，已在此透明记录；P05 的 `InequalStep.lean` 从未修改。**
- 显式 Lean 验证（elan 工具链 v4.14.0，未放进运行服务 PATH）：
  - `evidence/logs/lean-lake-build-green.log`：全量构建成功，11 个 sorry 警告（`MapStep` 3、`TreeStep` 等；P06 仅剩 `even_add_even_gap` 1 个）。
  - `evidence/logs/lean-mutex-axioms.log`：`even_odd_mutex_gap depends on axioms: [propext, Quot.sound]`（标准经典公理，无 `sorryAx`）；`odd_inv does not depend on any axioms`。
  - 独立 `/tmp/leantest/T2.lean` 亦编译退出 0。

### 3.2 证册期望（`backend/app/catalog.py`）

- 先把该文件历史遗留的 176 行 CRLF 噪声规范化为 LF（规范化后与 HEAD 内容一致，避免无意义的「状态位」diff），随后只做一处实质切换：`even_odd_mutex_gap`（标题 `偶奇互斥卡点`）`"期望收口": False → True`。
- `even_add_even_gap` 保持 `"期望收口": False`；其余 10 个保留卡点期望不变。`ENTRIES=28`，期望缺口 11。
- 状态真值仍由扫描器对 Lean 定理块做缺口标记检测得出（`scanner.theorem_has_gap`）；目录只决定「期望」与演练核对口径，不直接写状态。因此收口是证明驱动的。

### 3.3 通道与闸门接线（`backend/app/modules/`、`scanner.py`、`main.py`）

- **`对读票.py`（重写）**：三通道世代初始同值；新增 `拨本轮()`，每次 `full_scan` 结束时把 卡点台/对读栏/导出 三通道拨到同一新世代；`同票校验()` 检测世代撕裂并返回明细。这正是强测 `test_compare_channels_unified` 与红核查第 1 项的修复点。
- **`权威账本.py`（重写）**：`选定权威()=="扫描"`；`整包是否过(scan)` 在偷渡句≠0 或存在异常条目时判否。扫描轴与目录中「11 个保留卡点」的夹具设计相容——门闩看的是「该收口的是否真收口、偷渡与进程」，而不是全库零缺口（后者保留为 `助手.严格全库无缺口` 真值字段，当前为 false，不隐藏）。
- **`导出闸.py`（重写）**：`摘要是否通过(scan, gates)` 与门槛全绿**同真假**（任一 href 门未过即 false），消除红态「偷渡 0 就谎绿」；`备注行()` 按稳定标题键从同轮扫描快照取实得状态，为 `偶奇互斥卡点` 输出 `【✓勾】…实得已收口·期望是`、为 `偶加偶卡点` 输出 `【○留】…实得未收口·期望否（卡点）`；快照缺行时显式输出「同轮快照缺失（不得吞行）」，绝不静默吞行。
- **`并发窗.py`（一处实质改动）**：`允许旁路扫描()` 由 `return False` 改为 `return True`；`演练互斥()` 的 0.45 s 开窗与 owner ident 机制保留，旁路只读扫描不毒化演练回执。
- **`scanner.py`**：接入 `对读票.拨本轮()` 与 `权威账本`；`助手.整包绿 = 权威判定通过 且 进程异常=0 且 lake 真实构建不失败`，并保留 `权威轴`、`严格全库无缺口`、`命令` 等对读字段；新增 lake 探测（检测到 lake 时 `lake build` 双确认，180 s 超时，失败不抬进程异常）；返回带 `对读世代`。运行服务的 PATH 刻意不含 `~/.elan/bin`（见 `scripts/run_server.sh` 注释），故线上扫描走源码标记、毫秒级且与无 Lean 部署镜像一致；Lean 正确性由上面的显式 lake 构建独立背书。
- **`main.py`**：仅 `time_str()` 增加毫秒后缀（`YYYY-MM-DD HH:MM:SS.mmm`），保证多轮时间戳唯一、红绿时间戳可分；端点与组装逻辑未改。

### 3.4 新增验收脚本（`scripts/`，均为 stdlib / 可复跑）

- `step10_capture.py`：红/绿全量原始接口 + 导出 TXT + MANIFEST 落盘。
- `step10_crosscheck.py`：30 项同轮契约核查（`--base/--out/--evenadd-status`；退出 0 绿 / 1 红 / 2 不可达）。
- `step10_e07_extra.py`：三轮扫描之后的两次独立 E07，存原始回执与缺口台快照并硬断言。
- `run_server.sh`：locale 安全启动器（ASCII `PROOFS_DIR`/`CHECK_MS_LIMIT` 承接后经 `env` 以中文环境变量名传入；优先 `/home/node/lem-venv` 的 uvicorn；端口参数默认 13010；`CHECK_MS_LIMIT` 默认 8000）。

## 4. 绿态验收执行记录（按实际顺序）

| 时间 (+0800) | 命令 | 结果 / 产物 |
|---|---|---|
| 07:33:36 | `python scripts/step10_crosscheck.py`（首台绿服） | 30/30 GREEN → `evidence/green/crosscheck-green-20261209-073336.json`、`logs/green-crosscheck-20261209-073336.log` |
| 07:44:52–54 | `scripts/step10_capture.py --phase green`（经 `run_server.sh` 重启的最终服 PID 3145） | `evidence/green/green-20261209-074453-*`（10 JSON + 导出 TXT + MANIFEST）、`green/GREEN_TS.txt`；run-all **8/8**、`未过条数=0 进程异常合计=0 耗时=867.19ms 整批通过=true`；E07 回执 `核对通过=true {已收口:true,偷渡句:0,收口成功:true}` 耗时 44.66 ms；导出 `07:44:54.867`，17 收口 / 11 未收口 / 0 偷渡，含两行奇偶备注 |
| 07:45:16–17 | `python scripts/gate_harness.py --rounds 6` | 6 轮全 `门槛全绿=true 导出通过=true`，时间戳毫秒唯一，`SUMMARY ok rounds=6`，退出 0 → `logs/gate-harness-6rounds.log` |
| 07:45:31–32 | `python scripts/probe_rounds.py --rounds 3 --order check-export` | `SUMMARY greens=3/3` 退出 0 → `logs/probe-rounds-check-export-3.log` |
| 07:45:32–33 | `python scripts/probe_rounds.py --rounds 3 --order export-check` | `SUMMARY greens=3/3` 退出 0 → `logs/probe-rounds-export-check-3.log` |
| 07:5x | `python scripts/concurrent_window.py` | `窗内成功扫描=4 / 班况扫描增量=14 / 旁路错误=[] / 整批未过=0 / 演练世代=2 / 进程异常合计=0`，退出 0 → `logs/concurrent-window.log`（增量 14 = 4 旁扫 + 批量内 8 次演练扫描 + 批量后 1 次整扫 + 前后 2 次 status 扫描，计数闭合） |
| 07:53:16 / 07:53:20 | `python scripts/step10_e07_extra.py` | 两次 E07 均 PASS（710.21 ms / 1329.86 ms 演练信封，均 ≪ 8000）；互斥不在缺口台、偶加偶仍在 11 项缺口清单；回执与 SUMMARY 存 `evidence/green/e07-extra/`；日志 `logs/green-e07-extra-two.log(.console.log)`，退出 0 |
| 07:54 | `/home/node/lem-venv/bin/python -m pytest tests/test_surface_forced.py -v` | **4 passed in 0.99s** → `logs/green-pytest-surface.log`（红态同文件曾 4 failed） |
| 07:55:36–42 | `python scripts/step10_crosscheck.py --out evidence/green/crosscheck-green-final-20261209-075536.json` | **30/30 GREEN** 退出 0；扫描 124.19 ms；世代 `{卡点台:73,对读栏:73,导出:73}`；导出 `07:55:42.119`；P05 集合相等；28 条导出条目=28 扫描条目 → `logs/green-crosscheck-final-20261209-075536.log` |
| 08:00–08:07 | `cd frontend && npm ci`（自定义 cache `/tmp/npm-cache-lem`，因 `/home/node/.npm`  root 属主）→ `node node_modules/esbuild/install.js` → `npm run build` | `added 63 packages`；`vite v5.4.21 ... ✓ 31 modules transformed ... ✓ built in 48.89s`，产物 `frontend/dist/index.html` + `assets/index-*.css/js`；退出 0 → `logs/frontend-build.log` |
| 08:08 起 | `./node_modules/.bin/vite --host 127.0.0.1 --port 8010`（后台任务 bz87rnzkn，PID 3577） | 页面 `GET /` 200（存 `evidence/frontend-index.html`）；`/src/App.jsx` 含三页名；代理 `:8010/api/health` → 正常；代理 `POST :8010/api/drill/run E07` → `核对通过=true 门槛全绿=true`（`evidence/green/frontend-proxy-*.json`）；日志 `logs/frontend-dev.log` |
| 08:18:37 | 同轮固化助手/扫描/门槛/导出/三通道 | `evidence/green/dual-channel-final-20261209-081837-922.json`：九项一致性标志全 true，`无结论打架=true` |
| 08:1x | `lake build` / `#print axioms`（修复后） | 成功、11 sorry、公理干净 → `logs/lean-lake-build-green.log`、`logs/lean-mutex-axioms.log`、`logs/lean-liststep-fix.log` |

## 5. 稳定指纹（三轮 + 反序三轮 + 6 轮 harness 完全一致）

```
零加左单位=已收口|零加右单位=已收口|后继加法台阶=已收口|右后继加法台阶=已收口|加法交换=已收口|
加法结合卡点=未收口|空表长度=已收口|拼接长度可加=已收口|反转拼接辅证=未收口|反转长度不变=已收口|
反转对合卡点=未收口|映射长度卡点=未收口|树尺寸为正=已收口|镜像尺寸不变=已收口|镜像对合卡点=未收口|
空表查找落空=已收口|相等反射辅证=未收口|插入命中卡点=未收口|键表长度卡点=未收口|
序自反=已收口|序后继=已收口|零为下界=已收口|序传递卡点=未收口|序反对称卡点=未收口|
零为偶=已收口|一为奇=已收口|偶加偶卡点=未收口|偶奇互斥卡点=已收口
```

要点：P05 三基例恒绿且顺序/集合不变；P06 两基例恒绿；`偶加偶卡点=未收口` 是唯一保留的 P06 缺口并在所有通道单列；`偶奇互斥卡点=已收口` 是第 10 步唯一切换的主条目。计数 17 收口 / 11 未收口 / 0 偷渡（红态为 16 / 12 / 0）。

## 6. 三页互证与双通道说明

前端 `frontend/src/App.jsx` 的 8 个标签中，本任务要求的三页取数路径为：

- **演练步**（`App.jsx:363` 起）：`GET /api/drills` 列 E01–E08，每行「跑演练」→ `POST /api/drill/run`；「跑全部演练」→ `POST /api/drill/run-all`。E07 行标题保留演练名 `偶奇互斥未收口`（演练标识不改），但其核对口径随证册期望切换为「已收口」。
- **对读栏**（`App.jsx:435` 起）：进入即 `POST /api/check/run`，逐条对拍 `状态` 与 `期望收口`，并可导出摘要。
- **收口灯**（`App.jsx:282` 起）：同一 `POST /api/check/run` 的五道门（进程异常 / 偷渡句 / 异常缺口 / 收口耗时 / 演练未过）+ 导出按钮。

`step10_crosscheck.py` 在**同一轮脚本运行内**依次调用上述全部后端端点并交叉断言，等价于在无浏览器环境下打开三页所依赖的全部数据面；Vite dev 的实际服务与代理往返进一步证明前端静态资源与 `/api` 同源通路可用。本环境没有 Chromium/Playwright（已探测），故未做真实浏览器点击截图；这是本次验证唯一的手段局限，数据面结论由 30 项自动化核查与原始回执兜底。

双通道（接口演练回执 ↔ 页面演练步 ↔ 对读栏）一致性由两层保证：每次 `full_scan` 末尾 `对读票.拨本轮()` 把三通道世代拨齐（终态世代 73、08:18 件世代随新扫描继续递增但始终同值）；终检第 20 项直接比较 E07 回执 `核对.已收口=true` 与对读栏互斥行 `状态=已收口`。

## 7. 工作区改动清单（未提交）

已跟踪文件修改（`git status`）：

```
M backend/app/catalog.py            # 仅 even_odd_mutex_gap 期望 False→True（先做 CRLF→LF 规范化）
M backend/app/main.py               # time_str 毫秒精度（其余端点/装配未改）
M backend/app/scanner.py            # 同票拨世代、权威轴同票助手绿、lake 探测、对读世代字段
M backend/app/modules/对读票.py      # 三通道同世代 + 拨本轮/同票校验（重写接线）
M backend/app/modules/权威账本.py    # 选定权威=扫描；整包是否过实现（重写）
M backend/app/modules/导出闸.py      # 通过性与门槛同真 + 奇偶对备注行（重写接线）
M backend/app/modules/并发窗.py      # 允许旁路扫描()→True（一处实质改动）
M proofs/Lemmastep/MutexInduct.lean # 互斥真证明（替换 sorry）；odd_inv 反演引理
M proofs/Lemmastep/ListStep.lean    # 预存 v4.14 编译断裂的小修（length_append cons 支）
```

新增（未跟踪）：`scripts/step10_capture.py`、`scripts/step10_crosscheck.py`、`scripts/step10_e07_extra.py`、`scripts/run_server.sh`、`evidence/`（全部红绿证据与日志）、`.gitignore`；构建产物 `frontend/node_modules/`、`frontend/dist/`、`proofs/.lake/`、`proofs/lake-manifest.json`、各 `__pycache__/`（已由新增 `.gitignore` 忽略，文件仍在盘上）。

> 说明：会话开始时工作区已是脏的（任务脚手架本身带有上述部分模块的桩实现与 CRLF 差异）；本次工作的实质代码改动以上表「内容」列为准。P05 的 `proofs/Lemmastep/InequalStep.lean` 与其余 4 个 Pack 的证明源未改。

## 8. 复跑指南

```bash
# 0) 后端（已在运行则无需重启；启动器自动使用 /home/node/lem-venv）
bash /workspace/scripts/run_server.sh 13010
curl -s http://127.0.0.1:13010/api/health          # {"状态":"正常","服务":"证阶"}

# 1) 30 项同轮契约核查（stdlib，任意 python3 可跑；退出 0=GREEN）
/home/node/lem-venv/bin/python /workspace/scripts/step10_crosscheck.py \
  --out /workspace/evidence/green/rerun-crosscheck.json

# 2) 连续三轮整包扫描稳定（两种调用顺序各一次更佳）
/home/node/lem-venv/bin/python /workspace/scripts/probe_rounds.py --rounds 3
/home/node/lem-venv/bin/python /workspace/scripts/probe_rounds.py --rounds 3 --order export-check

# 3) 并发窗双通道
/home/node/lem-venv/bin/python /workspace/scripts/concurrent_window.py

# 4) 三轮之后两次单条 E07
/home/node/lem-venv/bin/python /workspace/scripts/step10_e07_extra.py

# 5) 强制面测试（需 venv 内 fastapi/pytest）
cd /workspace && /home/node/lem-venv/bin/python -m pytest tests/test_surface_forced.py -v

# 6) 证明层（需 elan/lean 工具链；运行服务不依赖它）
cd /workspace/proofs && ~/.elan/bin/lake build

# 7) 前端构建与页面代理
cd /workspace/frontend && npm run build && ./node_modules/.bin/vite --host 127.0.0.1 --port 8010
```

当前留运行的进程：后端 uvicorn **PID 3145**（端口 13010，日志 `evidence/logs/server-green-final.log`，后台任务 `bitelhekz`）；前端 Vite **PID 3577**（端口 8010，日志 `evidence/logs/frontend-dev.log`，后台任务 `bz87rnzkn`）。停止可用 `kill 3145 3577`（或对应 TaskStop）。

## 9. 诚实声明

- 红态证据来自修复前代码的真实 HTTP 运行（06:42–06:45），未在修复后回改；红绿时间戳相差约 1 小时且绿态带毫秒。
- 互斥收口是 Lean 真证明（无 sorry、无公理偷渡，仅标准 `propext/Quot.sound`）；扫描状态来自源码标记检测，目录期望切换是夹具设计的演练口径机制，二者结合才形成 E07 的绿判定——不存在「空改状态位」。
- 11 个未收口（含偶加偶）是本步骤刻意保留的卡点/演练对象，其数量与标题在所有通道如实呈现；`严格全库无缺口=false` 字段保留，未被用来冒充全库绿。本步骤的「整包绿」按任务合同与权威账本定义 = 该收口的互斥已真收口、偷渡 0、进程 0、门槛全绿、导出同真。
- 未做浏览器点击验证（环境无浏览器）；未执行任何 git 提交或推送。
