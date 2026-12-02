# PC2005 深深资源接收记录

基线为 `imal1/dsh-pet-indesktop` 的 `local-test@6e3ccfc`，上游为 [PC2005-cloud/dsh-pet 的固定提交](https://github.com/PC2005-cloud/dsh-pet/tree/bea9f734ae540a5815db0dacee38093fd79c9a02)。[清单](../upstream/pc2005-dsh-pet/manifest.json) 中的 `source` 和 `local` 分别从两个仓库根目录解析，`size` 单位为字节，`blob` 为原始 Git 对象 ID。`reuse` 指向已有文件，`archive` 指向新入库的原件。

## 修改文件说明

| 资源 | 上游 | 匹配 | 缺件 | 哈希不符 | 同名异版 | 复用 | 新增 | 新增原件字节 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 动画 WebM | 115 | 115 | 0 | 0 | 1 | 105 | 10 | 4,314,753 |
| 动作预览 GIF | 110 | 110 | 0 | 0 | 0 | 0 | 110 | 69,620,326 |
| 表情 PNG | 27 | 27 | 0 | 0 | 0 | 0 | 27 | 4,854,395 |
| 交互 PNG（含 baifan） | 11 | 11 | 0 | 0 | 0 | 0 | 11 | 573,062 |
| logo.png、main-character.png | 2 | 2 | 0 | 0 | 0 | 0 | 2 | 1,200,616 |
| 点击音效 WAV | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 30,514 |
| 生成提示词 Markdown | 3 | 3 | 0 | 0 | 0 | 0 | 3 | 304,133 |
| **合计** | **269** | **269** | 0 | 0 | 1 | **105** | **164** | **80,897,799** |

- 新增 `upstream/pc2005-dsh-pet/manifest.json`（+1,931）供工具定位原件和人工查阅。原件的每条 `archive` 记录给出新增文件路径。161 个媒体文件的 Git numstat 均为二进制 `-/-`。
- 新增相邻的 `.gitattributes`（+3），保证归档原件在不同 Git 行尾设置下仍能按字节还原，并保留上游提示词的 Markdown 换行空格。三份上游提示词分别为「桌面宠物 10 秒动作」+2,719 行、「睡觉动作」+57 行、「系统通知图标 AI 生成」+52 行。
- 新增 [离线完整性测试](../tests/test_pc2005_asset_snapshot.py)（+41），同时校验固定清单、全部字节与现用异版。更新[第三方声明](../THIRD_PARTY_NOTICES.md)（+7）记录作者与逐件待确认项，在[文档索引](INDEX.md)（+2）登记本报告。

## 实现要点

完整快照的逻辑大小为 134,816,100 字节。基线 106 个 WebM 中有 105 个 Git blob 与上游相同，部分本地文件已改名。9 个新增动作和 1 个异版原件进入归档。同名动画的两个落点为：

- 现用版 [深度思考碎碎念.webm](../assets/characters/shenshen/videos/random/深度思考碎碎念.webm)。
- 上游版 [深度思考碎碎念.webm](../upstream/pc2005-dsh-pet/dsh-pet/assets/webm/深度思考碎碎念.webm)。

上游路径与 blob 清单的 SHA-256 为 `72db032855fa644fba76b3c30b56bf78ede85bbaa8c69b72f8c2f4dbab439abc`。其输入来自 GitHub Contents API 在固定提交下的目录条目：按源路径排序，每行依次为 blob ID、一个空格、UTF-8 路径和 LF。逐文件断言从本地原始字节重新计算 Git blob ID，可以发现清单删行、改名、字节损坏或缺件。

## 性能分析

桌面三端的 PyInstaller 数据根由 `scripts/build_{macos,linux}.sh` 和 `scripts/build_onedir.ps1` 明确列出，WebM 和 GIF 角色根分别为 `assets/characters` 与 `assets/characters_gif`。归档在仓库根的 `upstream/`，三端新增媒体入包均为 **0 个文件、0 字节**。共同随包的 `THIRD_PARTY_NOTICES.md` 增加 1,375 字节（压缩前）。本机未制作三端安装包。相关采集规则见[打包说明](ONEDIR_PACKAGING.md)。

桌宠启动和时钟循环没有新增代码、磁盘读取、联网或线程入口；没有新增运行时缓存。完整性校验仅在执行测试时读取 269 项原件及现用异版，逐文件处理。仓库新增原件占用见上表，Git 压缩后的传输量随对象打包方式变化。

本机同一 Python 进程连续执行两个离线断言 5 次，用 `time.perf_counter()` 计时分别为 128.0、48.6、47.9、48.1、48.1 ms。该校验进程的峰值 RSS 为 26,820,608 字节（macOS `resource.getrusage`）。复测命令如下。

```python
import runpy, time
checks = runpy.run_path("tests/test_pc2005_asset_snapshot.py")
for _ in range(5):
    start = time.perf_counter()
    checks["test_every_pinned_original_is_available"]()
    checks["test_same_name_variant_preserves_the_playable_original"]()
    print(round(1000 * (time.perf_counter() - start), 1), "ms")
```

## 实机运行记录

macOS 27.2.1 arm64、Python 3.13、PySide6 6.12.0。以临时 `Config(base=...)`、`MovieLibrary(character_id="shenshen", asset_dir="assets/characters/shenshen/videos", prewarm_enabled=False)` 构造真实 `PetWindow` 并调用 `show()`。让 Qt 事件循环运行至 `lib.movie(catalog.IDLE).currentFrameNumber() >= 2`，上限 12 秒，再关闭窗口并调用 `lib.shutdown()`。在原生 Cocoa 平台得到 `platform cocoa clips 106 anim 待机呼吸休闲 frame 2 visible True`。

失败路径已复现：首次运行 `.venv/bin/python -m pytest -q tests/test_pc2005_asset_snapshot.py` 报 `FileNotFoundError: manifest.json`；只有清单时报告缺少 `logo.png`；加入异版定位之前独立用例报告 `KeyError: preserved_local`。

导入后再用 `MovieLibrary(character_id="shenshen", prewarm_enabled=False)` 走默认发现路径，原生 Cocoa 窗口再次输出 `clips 106 anim 待机呼吸休闲 frame 2 visible True`。比对测试结果为 `2 passed`，涵盖 269 项的清单摘要、字节数及 Git blob，缺件 0、哈希不符 0。

在仓库根目录复测原生窗口：

```sh
QT_QPA_PLATFORM=cocoa .venv/bin/python - <<'PY'
import tempfile, time
from PySide6.QtWidgets import QApplication
from pet import catalog
from pet.config import Config
from pet.library import MovieLibrary
from pet.window import PetWindow

app = QApplication([])
lib = MovieLibrary(character_id="shenshen", prewarm_enabled=False)
with tempfile.TemporaryDirectory() as user_dir:
    win = PetWindow(lib, Config(base=user_dir))
    win.show()
    idle = lib.movie(catalog.IDLE)
    end = time.monotonic() + 12
    while idle.currentFrameNumber() < 2 and time.monotonic() < end:
        app.processEvents()
        time.sleep(0.01)
    print(len(lib.names()), win.anim, idle.currentFrameNumber(), win.isVisible())
    assert win.isVisible() and win.anim == catalog.IDLE and idle.currentFrameNumber() >= 2
    win.close()
    lib.shutdown()
PY
```

对清单中全部 164 个 `archive` 原件做内容验收，单次耗时 1.293 s。对 10 个 WebM 逐个运行 `ffmpeg -nostdin -loglevel error -xerror -c:v libvpx-vp9 -i <文件> -map 0:v:0 -f null -`，均以 0 退出。Pillow 13 对 110 个 GIF 和 40 个 PNG 逐帧执行 `seek(i); load()`，读到 13,167 帧；Python `wave.readframes` 读到 15,235 个完整 PCM 帧；3 份提示词均可按 UTF-8 解码。暂存后再从 Git 索引比对 269 个路径，对象 ID 一致率为 269/269。

## 测试与验证

- `.venv/bin/python -m ruff check pet tests scripts`、`mypy --check-untyped-defs tests/test_pc2005_asset_snapshot.py`、两项离线完整性测试均通过。三份提示词经 `git -c core.autocrlf=true cat-file --filters` 读回，仍与固定 blob 完全一致。
- 全量命令为 `QT_QPA_PLATFORM=offscreen PYTHON_KEYRING_BACKEND=keyring.backends.null.Keyring TMPDIR=/private/tmp .venv/bin/python -m pytest -q`（另开启 pytest 诊断日志）。结果为 **9,124 通过、83 跳过、10 失败**，耗时 720.09 秒。
- 将 `git archive 6e3ccfc` 解包至独立目录，用同一个解释器在该目录按失败 node ID 分组复跑，**10/10 在导入前也失败**。分别来自余额/节日定价 2 项（lunar-python 1.4.9 已识别 2027 元旦）、聊天记忆归档 2 项、音乐菜单/播放器/会话探针 5 项、设置文案中的 QQ 1 项。完整性测试与这些路径独立。
- 首个接收提交共 170 个文件，全部增量均无删行。该提交中报告自身新增 92 行；其余文本增量与全部二进制对象已在修改文件说明和清单登记。

## 提交后审查修正

- 在逐类验收表补齐匹配数、缺件数、哈希不符数和同名异版数。上文 numstat 与 1,375 字节为首个接收提交的统计。
- 根 `LICENSE` 补充素材许可范围（+7），`THIRD_PARTY_NOTICES.md` 增加固定上游媒体与提示词的公开入口（+1/−1），`docs/INDEX.md` 在既有声明条目登记分发前的核对场景（+1/−1）。最终随包声明相对基线的增量为 LICENSE 288 字节、THIRD_PARTY_NOTICES.md 1531 字节；新增媒体仍为 0 字节。
- 测试共用 Git blob ID 计算函数（+6/−3）。修正后复跑资源完整性、声明打包和报告测试、ruff、mypy 及 Git 空白检查。依据仓库推送门禁，前述全量既有失败仍须处理后再行推送。
