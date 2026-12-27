PYTHON ?= python3

.PHONY: help build test check snapshot install uninstall clean

help:
	@echo "make build     从 src/cedar.py 同步 bin/cedar 成品"
	@echo "make test      运行全部单元测试（标准库 unittest）"
	@echo "make check     build + 校验产物同步 + 跑测试"
	@echo "make snapshot  渲染一帧快照到终端（不进入交互）"
	@echo "make install   安装到 ~/.local（等价于 ./install.sh）"
	@echo "make uninstall 卸载 ~/.local 下的 cedar"
	@echo "make clean     清理测试缓存"

build:
	cp src/cedar.py bin/cedar
	chmod +x bin/cedar src/cedar.py

test:
	$(PYTHON) -m unittest discover -s tests -v

check: build test

snapshot:
	$(PYTHON) src/cedar.py --snapshot 2 --no-intro

install:
	./install.sh

uninstall:
	./install.sh --uninstall

clean:
	rm -rf __pycache__ tests/__pycache__ src/__pycache__ .pytest_cache
