# NO.25 · 松 (Cedar) — Linux 终端像素冬夜小游戏 & 屏保

基于单文件网页版 `web/NO_25-cedar.html` 移植增强的 **零依赖 Python 3 终端 TUI 小游戏 & 屏保**，使用 TrueColor 半块字符（`▀`）实现双倍竖向像素密度，并重制了流畅的四相奔跑小雪狐开场动画。

## 目录结构

- `bin/cedar`：可直接运行的成品可执行脚本（由 `make build` 从 `src/cedar.py` 同步）
- `src/cedar.py`：完整源代码（仅使用 Python 标准库，无 pip 依赖）
- `web/NO_25-cedar.html`：原始网页版参考文件
- `tests/test_cedar.py`：零依赖 unittest 测试套件
- `Makefile`：常用开发命令（`build` / `test` / `check` / `snapshot` 等）
- `install.sh`：一键安装 / 卸载脚本
- `CHANGELOG.md`、`CONTRIBUTING.md`、`LICENSE`：版本记录、贡献指南与 MIT 许可
- `README.md`：本说明与安装步骤

## 环境要求

- Linux / macOS / Termux
- Python **3.10+**（当前打包环境：Python 3.14.4）
- 支持 UTF-8 与真彩色（`COLORTERM=truecolor`）或 256 色的终端；支持 SGR 鼠标协议的终端可获得完整悬停选择框与拖拽交互

## 安装步骤

### 方式一：一键脚本安装（推荐）

解压后进入目录并运行：

```bash
tar -xf cedar-tui.tar
cd cedar-tui
./install.sh
```

脚本会把成品安装到 `~/.local/share/cedar/cedar.py` 并在 `~/.local/bin/cedar` 创建启动入口。如果 `~/.local/bin` 不在 `PATH` 中，把下面这行加进 `~/.bashrc` 或 `~/.zshrc` 后重开终端：

```bash
export PATH="$HOME/.local/bin:$PATH"
```

卸载：

```bash
./install.sh --uninstall
```

### 方式二：手动安装

```bash
mkdir -p ~/.local/bin
cp bin/cedar ~/.local/bin/cedar
chmod +x ~/.local/bin/cedar
```

或免安装直接运行：

```bash
./bin/cedar
```

## 启动参数

| 命令 | 说明 |
| --- | --- |
| `cedar` | 启动交互式游戏（先播放小雪狐跑入开场动画，按任意键可跳过） |
| `cedar -s` | 屏保模式（隐藏底栏、自动慢转、按任意键或点击退出） |
| `cedar -s --clock` | 屏保模式并在右上角显示极简时钟与日期 |
| `cedar --idle 60` | 闲置 60 秒自动进入屏保（传 `0` 关闭，默认 `60`） |
| `cedar --demo-fox` | 循环播放美化后的小雪狐跑入动画 |
| `cedar --paper` | 启动时使用暖纸白天主题 |
| `cedar --mode bayer` | 指定肌理模式（`pixel` / `bayer` / `wire`） |
| `cedar --no-intro` | 跳过开场动画 |
| `cedar --intro` | 屏保模式下也先播放开场动画 |
| `cedar --fps 24` | 设置目标帧率（默认 `24`） |
| `cedar --snapshot 2` | 模拟指定秒数后渲染一帧到 stdout 并退出（测试用） |
| `cedar --version` | 显示版本号 |
| `cedar --help` | 查看全部参数 |

## 交互说明

### 键盘操作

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
- `t` / `2`：墨 / 纸昼夜交替（日月落山升起 + Bayer 颗粒过场）
- `r` / `3`：开关自动慢转
- `o` / `5`：开关环绕题字（`SILENT NIGHT · NO.25 · 2027`）
- `p` / `6`：开关水平剖面扫描线
- `c`：开关右上角极简时钟
- `i`：重播小雪狐开场动画
- `s`：进入屏保模式
- `?`：开关按键帮助
- `q` / `Esc`：退出（自动恢复光标、原屏幕及鼠标状态）

### 鼠标操作

- 悬停在雪球、装饰物、雪人、支撑木棍、倾斜木板上会显示四角白色选择框
- 拖树身可旋转圣诞树；拂过树枝可扫落积雪并留下淡出拖尾
- 拖雪地揉雪球（守恒地面积雪，裸地只滚不长大）；贴地推着滚大，拎空甩出有抛物线
- 雪球拖到或从上方掉在另一个雪球上会自动合成雪人；砸树会按部位弹性抖动；砸雪狐会让它冒 X 眼抖雪；滚太大自动爆成雪雾
- 轻点雪人会挥手重放天空拼字；拖动雪人可移动或抛掷，高处摔落散架，两个雪人相撞会双双散架
- 拖 8 件装饰物（素球/棱晶/丝带 `ribbonL`/结扣/铃铛/雪徽/星芒/彩带 `ribbonR`）挂树或放回木架
- 点击或抽离右侧木棍可倾斜木架滑落装饰；点倾斜木板或地上木棍即可扶平复位
- 点击画架换肌理、发条钥匙开关自转、信箱立小旗开关题字、树顶星强制起风 15 秒、月亮/太阳切换昼夜、提灯开关光晕

## 开发与测试

只改 `src/cedar.py`，改完用 `make build` 同步 `bin/cedar`：

```bash
make build     # 同步 bin/cedar
make test      # 运行全部测试（仅标准库）
make check     # build + test
make snapshot  # 终端里渲染一帧快照
```

测试覆盖 CLI 参数、各主题 / 肌理快照帧、`NO_COLOR` 降级、非 TTY 回退、画布渲染、按键交互、雪球→雪人流程、闲置屏保与安装脚本，共 29 项。CI 在 Python 3.10 / 3.11 / 3.12 / 3.13 上运行同一套测试。

## 许可

[MIT](LICENSE)
