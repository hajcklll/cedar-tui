# 贡献指南

感谢愿意一起把小雪狐的冬夜打磨得更好。

## 开发环境

- Python 3.10+，仅使用标准库，不需要虚拟环境和 pip 依赖
- 支持 ANSI 的终端；开发时可用快照模式快速验证渲染

## 常用命令

```bash
make build     # 从 src/cedar.py 同步 bin/cedar
make test      # 运行全部测试
make check     # build + test
make snapshot  # 在终端渲染一帧快照
```

## 提交前检查

1. 修改源码只改 `src/cedar.py`，然后运行 `make build` 同步 `bin/cedar`（测试会校验两者一致）。
2. 运行 `make check`，确保全部测试通过。
3. 终端交互相关改动请手动跑一遍 `./bin/cedar`，确认退出后光标、屏幕和鼠标状态恢复正常。
4. 新功能或行为变更请同步更新 `README.md` 与 `CHANGELOG.md`，并补充对应测试。

## 提交信息

推荐使用 Conventional Commits 前缀：`feat:`、`fix:`、`docs:`、`test:`、`chore:`、`refactor:`。
