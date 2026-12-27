# NO.25 · Cedar

**A pixel winter night TUI game & screensaver for your terminal — zero dependencies, pure Python 3.**

[English](#english) · [简体中文](#简体中文)

![NO.25 · Cedar — a pixel winter night in your terminal](docs/screenshot.png)

---

## English

A single-file **Python 3 terminal TUI game & screensaver**, ported and enhanced from the web version `web/NO_25-cedar.html`. It renders with TrueColor half-block characters (`▀`) for double vertical pixel density and opens with a re-animated, articulated snow fox running in across four gait phases. Everything runs on the standard library — no `pip install`, no dependencies.

### Project Layout

- `bin/cedar` — ready-to-run executable (synced from `src/cedar.py` by `make build`)
- `src/cedar.py` — full source code (Python standard library only)
- `web/NO_25-cedar.html` — original web reference version
- `tests/test_cedar.py` — zero-dependency unittest suite (29 tests)
- `docs/screenshot.png` — gameplay screenshot (160×45 terminal, 1920×1080)
- `Makefile` — dev commands (`build` / `test` / `check` / `snapshot`, etc.)
- `install.sh` — one-step install / uninstall script
- `CHANGELOG.md`, `CONTRIBUTING.md`, `LICENSE` — release notes, contribution guide, MIT license

### Requirements

- Linux / macOS / Termux
- Python **3.10+**
- A UTF-8 terminal with true color (`COLORTERM=truecolor`) or 256 colors; terminals supporting the SGR mouse protocol get hover reticles and drag interactions

### Installation

**Install script (recommended)**

```bash
git clone https://github.com/hajcklll/cedar-tui.git
cd cedar-tui
./install.sh
```

The script installs the game to `~/.local/share/cedar/cedar.py` and creates the launcher at `~/.local/bin/cedar`. If `~/.local/bin` is not in your `PATH`, add `export PATH="$HOME/.local/bin:$PATH"` to your shell rc file and reopen the terminal.

Uninstall with `./install.sh --uninstall`.

**Release archive**

Download the latest `cedar-<version>.tar.gz` from [GitHub Releases](https://github.com/hajcklll/cedar-tui/releases/latest), then extract it and run the installer:

```bash
tar -xzf cedar-<version>.tar.gz
cd cedar-<version>
./install.sh
```

**Manual / no-install**

```bash
cp bin/cedar ~/.local/bin/cedar && chmod +x ~/.local/bin/cedar
# or just run it in place
./bin/cedar
```

### Command-line Options

| Command | Description |
| --- | --- |
| `cedar` | Start the interactive game (plays the snow fox intro first; press any key to skip) |
| `cedar -s` | Screensaver mode (hides the HUD, auto-spins slowly, any key or click exits) |
| `cedar -s --clock` | Screensaver mode with a minimal clock and date in the top-right corner |
| `cedar --idle 60` | Enter the screensaver after 60s of inactivity (`0` disables, default `60`) |
| `cedar --demo-fox` | Loop the snow fox intro animation |
| `cedar --paper` | Start with the warm paper daytime theme |
| `cedar --mode bayer` | Set the texture mode (`pixel` / `bayer` / `wire`) |
| `cedar --no-intro` | Skip the intro animation |
| `cedar --intro` | Also play the intro in screensaver mode |
| `cedar --fps 24` | Target frame rate (default `24`) |
| `cedar --snapshot 2` | Render one frame to stdout after N simulated seconds and exit (for testing) |
| `cedar --version` | Print the version |
| `cedar --help` | Show all options |

### Controls

**Keyboard**

- `←` / `→` (or `a` / `d`): rotate the Christmas tree (with inertia)
- `Space` / `g`: blow a gust of wind and snow (random 4–8 second gust)
- `w`: brush snow off the tree
- `b`: pack a snowball / keep rolling it bigger
- `n`: stack two snowballs into a snowman in a hat (waves and sprays snow to spell `MERRY CHRISTMAS`)
- `[` / `]`: push the last snowman left or right (colliding with another shatters both)
- `f`: pet the snow fox (hops, squints, hearts float up)
- `l`: toggle the lantern on the left
- `x`: pull out / put back the shelf support stick on the right
- `m` / `1`: cycle pixel / woodcut / wireframe texture
- `t` / `2`: toggle ink / paper day–night theme (Bayer grain transition)
- `r` / `3`: toggle auto-spin
- `o` / `5`: toggle orbiting lettering (`SILENT NIGHT · NO.25 · 2027`)
- `p` / `6`: toggle horizontal cross-section scanlines
- `c`: toggle the minimal clock
- `i`: replay the snow fox intro
- `s`: enter screensaver mode
- `?`: toggle the key help
- `q` / `Esc`: quit (restores cursor, screen and mouse state)

**Mouse**

- Hover over snowballs, ornaments, snowmen, the support stick or the tilted board to show a white four-corner selection box
- Drag the tree to rotate it; brush over branches to sweep snow off with fading trails
- Drag on snow to pack a snowball (ground snow is conserved; bare ground only rolls it without growing); push it along the ground to grow it, or lift and throw it for a parabolic arc
- Drag a snowball onto another (or drop it from above) to merge them into a snowman; hitting the tree makes it jiggle elastically; hitting the fox gives it X eyes and a snow shake; rolling one too big bursts it into snow mist
- Click a snowman to make it wave and replay the sky lettering; drag to move or throw it — dropping from high up shatters it, and two colliding snowmen shatter both
- Drag the 8 ornaments (bauble / prism / ribbon `ribbonL` / bow / bell / snowflake / star / streamer `ribbonR`) onto the tree or back onto the shelf
- Click or pull out the stick on the right to tilt the shelf and slide ornaments off; click the tilted board or the stick on the ground to prop it back up
- Click the easel to change texture, the wind-up key to toggle auto-spin, the mailbox flag to toggle lettering, the star on top to force a 15-second gust, the moon/sun to switch day/night, and the lantern to toggle its glow

### Development & Testing

Only edit `src/cedar.py`, then run `make build` to sync `bin/cedar`:

```bash
make build     # sync bin/cedar
make test      # run the full test suite (stdlib only)
make check     # build + test
make package   # build the release archive and SHA-256 checksum
make snapshot  # render one frame to the terminal
```

The suite covers CLI options, snapshot frames for every theme / texture, `NO_COLOR` fallback, non-TTY fallback, canvas rendering, key interactions, the snowball-to-snowman flow, idle screensaver and the install script. CI runs the same suite on Python 3.10 / 3.11 / 3.12 / 3.13.

### License

[MIT](LICENSE)

### Contributors

- [@hajcklll](https://github.com/hajcklll)

---

## 简体中文

**终端里的像素冬夜小游戏与屏保 —— 零依赖，纯 Python 3。**

基于网页版 `web/NO_25-cedar.html` 移植增强的单文件 **Python 3 终端 TUI 小游戏 & 屏保**。使用 TrueColor 半块字符（`▀`）实现双倍竖向像素密度，并重制了四相奔跑的关节小雪狐开场动画。仅使用 Python 标准库，无需 `pip install`，无任何外部依赖。

### 目录结构

- `bin/cedar` — 可直接运行的成品（由 `make build` 从 `src/cedar.py` 同步）
- `src/cedar.py` — 完整源代码（仅标准库）
- `web/NO_25-cedar.html` — 原始网页版参考文件
- `tests/test_cedar.py` — 零依赖 unittest 测试套件（29 项）
- `docs/screenshot.png` — 游戏截图（160×45 终端，1920×1080）
- `Makefile` — 常用开发命令（`build` / `test` / `check` / `snapshot` 等）
- `install.sh` — 一键安装 / 卸载脚本
- `CHANGELOG.md`、`CONTRIBUTING.md`、`LICENSE` — 版本记录、贡献指南与 MIT 许可

### 环境要求

- Linux / macOS / Termux
- Python **3.10+**
- 支持 UTF-8 与真彩色（`COLORTERM=truecolor`）或 256 色的终端；支持 SGR 鼠标协议的终端可获得悬停选择框与拖拽交互

### 安装步骤

**一键脚本安装（推荐）**

```bash
git clone https://github.com/hajcklll/cedar-tui.git
cd cedar-tui
./install.sh
```

脚本会把成品安装到 `~/.local/share/cedar/cedar.py`，并在 `~/.local/bin/cedar` 创建启动入口。如果 `~/.local/bin` 不在 `PATH` 中，把 `export PATH="$HOME/.local/bin:$PATH"` 加进 `~/.bashrc` 或 `~/.zshrc` 后重开终端。

卸载：`./install.sh --uninstall`。

**发行包安装**

从 [GitHub Releases](https://github.com/hajcklll/cedar-tui/releases/latest) 下载最新的 `cedar-<version>.tar.gz`，解压后运行安装脚本：

```bash
tar -xzf cedar-<version>.tar.gz
cd cedar-<version>
./install.sh
```

**手动安装 / 免安装**

```bash
cp bin/cedar ~/.local/bin/cedar && chmod +x ~/.local/bin/cedar
# 或直接运行
./bin/cedar
```

### 启动参数

| 命令 | 说明 |
| --- | --- |
| `cedar` | 启动交互式游戏（先播放小雪狐开场动画，按任意键可跳过） |
| `cedar -s` | 屏保模式（隐藏底栏、自动慢转，按任意键或点击退出） |
| `cedar -s --clock` | 屏保模式并在右上角显示极简时钟与日期 |
| `cedar --idle 60` | 闲置 60 秒自动进入屏保（传 `0` 关闭，默认 `60`） |
| `cedar --demo-fox` | 循环播放小雪狐跑入动画 |
| `cedar --paper` | 启动时使用暖纸白天主题 |
| `cedar --mode bayer` | 指定肌理模式（`pixel` / `bayer` / `wire`） |
| `cedar --no-intro` | 跳过开场动画 |
| `cedar --intro` | 屏保模式下也先播放开场动画 |
| `cedar --fps 24` | 设置目标帧率（默认 `24`） |
| `cedar --snapshot 2` | 模拟指定秒数后渲染一帧到 stdout 并退出（测试用） |
| `cedar --version` | 显示版本号 |
| `cedar --help` | 查看全部参数 |

### 交互说明

**键盘操作**

- `←` / `→`（或 `a` / `d`）：手动旋转圣诞树（带惯性）
- `Space` / `g`：起风吹雪（4~8 秒随机阵风）
- `w`：拂树扫雪
- `b`：揉雪球 / 继续滚大
- `n`：将两个雪球叠成戴帽小雪人（挥手撒雪拼 `MERRY CHRISTMAS`）
- `[` / `]`：左右推动最后一个雪人（撞到另一个会双双散架）
- `f`：轻抚小雪狐（蹦跳、眯眼、冒爱心）
- `l`：开关左侧提灯
- `x`：抽掉 / 扶回右侧置物架木棍
- `m` / `1`：切换像素 / 版画 / 镂空肌理
- `t` / `2`：墨 / 纸昼夜交替（Bayer 颗粒过场）
- `r` / `3`：开关自动慢转
- `o` / `5`：开关环绕题字（`SILENT NIGHT · NO.25 · 2027`）
- `p` / `6`：开关水平剖面扫描线
- `c`：开关右上角极简时钟
- `i`：重播小雪狐开场动画
- `s`：进入屏保模式
- `?`：开关按键帮助
- `q` / `Esc`：退出（自动恢复光标、原屏幕及鼠标状态）

**鼠标操作**

- 悬停在雪球、装饰物、雪人、支撑木棍、倾斜木板上会显示四角白色选择框
- 拖树身可旋转圣诞树；拂过树枝可扫落积雪并留下淡出拖尾
- 拖雪地揉雪球（守恒地面积雪，裸地只滚不长大）；贴地推着滚大，拎空甩出有抛物线
- 雪球拖到或从上方掉在另一个雪球上会自动合成雪人；砸树会按部位弹性抖动；砸雪狐会让它冒 X 眼抖雪；滚太大自动爆成雪雾
- 轻点雪人会挥手重放天空拼字；拖动雪人可移动或抛掷，高处摔落散架，两个雪人相撞会双双散架
- 拖 8 件装饰物（Bauble / Prism / Ribbon / Bow / Bell / Snowflake / Star / Streamer）挂树或放回木架
- 点击或抽离右侧木棍可倾斜木架滑落装饰；点倾斜木板或地上木棍即可扶平复位
- 点击画架换肌理、发条钥匙开关自转、信箱立小旗开关题字、树顶星强制起风 15 秒、月亮/太阳切换昼夜、提灯开关光晕

### 开发与测试

只改 `src/cedar.py`，改完用 `make build` 同步 `bin/cedar`：

```bash
make build     # 同步 bin/cedar
make test      # 运行全部测试（仅标准库）
make check     # build + test
make package   # 构建发行包与 SHA-256 校验文件
make snapshot  # 终端里渲染一帧快照
```

测试覆盖 CLI 参数、各主题 / 肌理快照帧、`NO_COLOR` 降级、非 TTY 回退、画布渲染、按键交互、雪球→雪人流程、闲置屏保与安装脚本，共 29 项。CI 在 Python 3.10 / 3.11 / 3.12 / 3.13 上运行同一套测试。

### 许可

[MIT](LICENSE)

### 贡献者

- [@hajcklll](https://github.com/hajcklll)
