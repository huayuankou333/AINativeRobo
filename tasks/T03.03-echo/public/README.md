# T03.03 公开开发包

先读 [TASK.md](TASK.md)。硬件快照只读，补全 `firmware/src/engine.h`，编写 `firmware/src/main.cpp` 与说明。初始核心只返回静音，不能通过所有样例。

Python 3 安装 ziglang==0.13.0 后运行 `python build.py`、`node test/grade.cjs --dev`。评分结果在 `evidence/`，公开场景在 `test/public.json`。未附隐藏场景、参考解、可执行固件或展示网页。交付前使用 `pio run -d firmware` 检查板级编译。
