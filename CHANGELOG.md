# 更新日志

本项目遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.1.0] - 2026-12-27

### 新增
- `--version` 命令行版本标志
- `tests/test_cedar.py` 零依赖 unittest 测试套件（CLI、快照帧、画布、游戏逻辑、安装脚本、仓库一致性）
- `Makefile`：`build` / `test` / `check` / `snapshot` / `install` / `uninstall` / `clean`
- GitHub Actions CI（Python 3.10 / 3.11 / 3.12 / 3.13）
- `LICENSE`（MIT）、`CONTRIBUTING.md`、`.gitignore`

### 改进
- `install.sh` 增加 Python >= 3.10 版本校验
- `README.md` 补充版本参数、开发测试与贡献说明
- 规范仓库结构，初始化 Git 历史

## [1.0.0] - 2026-11-01

### 初始版本
- 单文件、零依赖的终端像素冬夜小游戏与屏保：`NO.25 · 松 (Cedar)`
- TrueColor 半块字符渲染、四相奔跑小雪狐开场、键盘 + SGR 鼠标交互
- 墨 / 纸昼夜主题、三种肌理模式、屏保与闲置自动进入屏保
- 一键安装脚本 `install.sh`
