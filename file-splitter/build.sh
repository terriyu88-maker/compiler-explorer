#!/bin/bash

echo "========================================"
echo "     文件分割工具 - 编译脚本"
echo "========================================"
echo

# 检查编译器
if ! command -v g++ &> /dev/null; then
    echo "[错误] 未找到 g++ 编译器"
    echo "请安装：sudo apt-get install g++ 或 xcode-select --install"
    exit 1
fi

echo "[信息] 检测到 g++ 编译器"
g++ --version | head -1
echo

# 创建构建目录
mkdir -p build

echo "[编译] 正在编译 split_file..."
echo

# 编译命令
g++ -std=c++11 -O2 -o build/split_file src/main.cpp

if [ $? -eq 0 ]; then
    echo
    echo "========================================"
    echo "     编译成功！"
    echo "========================================"
    echo
    echo "可执行文件：build/split_file"
    echo
    echo "使用方法:"
    echo "  ./build/split_file input.txt 10 20 output.txt"
    echo
    echo "测试运行:"
    ./build/split_file --version
    echo
else
    echo
    echo "========================================"
    echo "     编译失败！"
    echo "========================================"
    echo
    exit 1
fi
