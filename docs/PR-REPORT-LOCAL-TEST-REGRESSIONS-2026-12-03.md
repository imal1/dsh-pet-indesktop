# 本地分支十项回归修复

基线为 `local-test@1c558ca`。十项失败来自[上次资源验收](PR-REPORT-PC2005-ASSETS-2026-12-02.md)。本次按相同 node ID 复跑，修复前 10 failed（31.48 秒）。

## 修改文件说明

| 路径 | 增/删 | 改动与原因 |
|---|---:|---|
| pet/chat/memory.py | +1/−1 | 读取话题使用创建实例时指定的时钟，归档和恢复依据同一时间。 |
| pet/festival/calendar.py | +4/−3 | 更新数据范围说明，节假日库升级后截止年会变化。 |
| tests/test_balance.py | +15/−10 | 采用仓库已有修订 a168413，用表外远期工作日和周末覆盖定价回退。 |
| tests/test_memory_recall.py | +4/−10 | 分组排序的测试时钟可以连续取时，覆盖读取和写入。 |
| tests/test_menu_layout.py | +3/−0 | 使用 Windows 播放器路径的菜单测试指定 Windows 会话标识分支。 |
| tests/test_music_player_cache.py | +3/−0 | 在 worker 解析 .exe 的用例中同样限定平台。 |
| tests/test_now_playing_session_probe.py | +2/−0 | 伪造 WinRT 时同时选择 Windows 分支；平台替身仅替换被测模块内的引用。 |
| tests/test_settings_copy_lint.py | +4/−1 | 识别完整播放器名“QQ音乐”，仍检查独立 QQ 和紧邻品牌的技术缩写。 |
| docs/PR-REPORT-LOCAL-TEST-REGRESSIONS-2026-12-03.md | +53/−0 | 新增本报告，记录复现、实测与推送门禁结果。 |
| docs/INDEX.md | +2/−0 | 登记本报告。 |

## 性能分析

受影响的执行入口为 `ChatMemory.load()`，每次读取选择一次实例时钟，默认时钟仍取本机当前时间。没有新增文件读取、网络、线程或缓存。其余变更均为测试与说明。

在同一台 Mac 上，默认时钟读取 16 条话题，5 组 × 每组 500 次，基线中位数 1,407.64 µs/次，修复后 1,405.29 µs/次。两次差异约 0.17%，本测量只用于核对量级。复测命令如下。

```sh
.venv/bin/python - <<'PYBENCH'
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from timeit import repeat
from pet.chat.memory import ChatMemory
with TemporaryDirectory() as folder:
    mem = ChatMemory(Path(folder) / 'memory.json')
    for i in range(16):
        mem.add(str(i), layer='topic')
    print(median(repeat(mem.load, number=500, repeat=5)) * 2000, 'µs/load')
PYBENCH
```

## 实机运行记录

macOS arm64，本地 Python 3.13 和 lunar-python 1.4.9。实测时使用临时目录中的真实记忆文件，将实例时钟设为 2026-01-01 UTC，写入一个话题，推进 16 天，再显式恢复。基线在新建、过期、恢复三次读取时均返回归档。修复后依次返回 False、True、False。开发机已识别 2027 年元旦为法定假日；2099 年的样本落在该版本的内置安排表之外。

原 Windows 音乐探针用例在 macOS 上曾调到另一套后端。修订后，真实探针线程、Qt 信号与事件循环照常运行，操作系统接口使用各用例原有的替身。macOS 音乐路径继续由 test_mac_media.py 单独验证。八个相关测试文件合计 336 项通过（30.11 秒）。

## 推送前验证

测试使用本地克隆的独立副本，只叠加本次提交的改动。固定 `QT_QPA_PLATFORM=offscreen`、`PYTHON_KEYRING_BACKEND=keyring.backends.null.Keyring` 和短路径 `TMPDIR=/private/tmp`。

- `.venv/bin/python -m ruff check pet tests scripts` 通过。
- 以 12 个 CPU 忙循环加载本机 12 个逻辑核。运行 `python -m pytest -q tests/test_chat_memory.py tests/test_memory_recall.py tests/test_menu_layout.py tests/test_music_player_cache.py tests/test_now_playing_session_probe.py` 三次，每轮 278 项均通过。三轮 pytest 用时分别为 36.99、39.26、36.68 秒。
- 全量 `python -m pytest -q` 结果为 **9,132 passed、83 skipped、0 failed**，耗时 710.38 秒。
