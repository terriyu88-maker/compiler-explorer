# 文本文件分割工具

一个简单实用的命令行工具，用于按行号范围提取文本文件内容。

## 功能特点

- ✅ 按行号范围提取文件内容
- ✅ 支持大文件（流式处理，低内存占用）
- ✅ 跨平台支持（Windows/Linux/Mac）
- ✅ 详细的执行信息和错误提示
- ✅ 静态编译，无需额外依赖

## 快速开始

### Windows 系统

#### 方法 1：使用编译脚本（推荐）

```cmd
# 双击运行
build.bat

# 或在命令行执行
.\build.bat
```

#### 方法 2：手动编译

```cmd
# 安装 MinGW 后执行
g++ -std=c++11 -O2 -static-libgcc -static-libstdc++ -o build\split_file.exe src\main.cpp
```

#### 方法 3：使用 Visual Studio

1. 打开 Visual Studio
2. 创建 → 项目 → 空白 C++ 项目
3. 将 `src/main.cpp` 内容粘贴到项目
4. 生成 → 生成解决方案

---

### Linux / Mac 系统

```bash
# 赋予执行权限
chmod +x build.sh

# 编译
./build.sh

# 或使用 cmake
mkdir build && cd build
cmake ..
make
```

---

## 使用方法

### 基本语法

```bash
split_file <输入文件> <起始行号> <结束行号> <输出文件>
```

### 参数说明

| 参数 | 说明 |
|------|------|
| 输入文件 | 要分割的源文件路径 |
| 起始行号 | 提取的起始行号（从 1 开始，包含该行） |
| 结束行号 | 提取的结束行号（从 1 开始，包含该行） |
| 输出文件 | 保存提取内容的文件路径 |

### 使用示例

```cmd
REM 提取第 10 行到第 20 行
split_file.exe input.txt 10 20 output.txt

REM 提取前 100 行
split_file.exe input.txt 1 100 first_100_lines.txt

REM 提取最后 50 行（需先知道总行数）
split_file.exe input.txt 951 1000 last_50_lines.txt
```

### 选项

```cmd
REM 显示帮助
split_file.exe -h
split_file.exe --help

REM 显示版本
split_file.exe -v
split_file.exe --version
```

---

## 输出示例

```
========================================
     文本文件分割工具
========================================

输入文件：input.txt (1.5 MB)
输出文件：output.txt
提取行号：10 - 20 (共 11 行)

正在处理...

========================================
     处理完成！
========================================

提取行数：11
跳过行数：9
文件总行数：100
输出文件：output.txt
```

---

## 项目结构

```
file-splitter/
├── src/
│   └── main.cpp          # 主程序源代码
├── build.bat             # Windows 编译脚本
├── build.sh              # Linux/Mac 编译脚本
├── CMakeLists.txt        # CMake 配置文件
├── README.md             # 项目说明文档
└── build/                # 编译输出目录
    └── split_file.exe    # Windows 可执行文件
```

---

## 技术说明

### 编译选项

| 选项 | 说明 |
|------|------|
| `-std=c++11` | 使用 C++11 标准 |
| `-O2` | 二级优化 |
| `-static-libgcc` | 静态链接 libgcc |
| `-static-libstdc++` | 静态链接 libstdc++ |

### 系统要求

- **编译器**: GCC 4.8+ / MSVC 2015+
- **CMake**: 3.10+ (可选)
- **操作系统**: Windows 7+ / Linux / macOS

---

## 常见问题

### Q: 编译时提示找不到 g++？

**A:** 需要安装 MinGW 或 MSYS2

Windows 用户：
1. 下载 MinGW: https://www.mingw-w64.org/
2. 或使用 MSYS2: https://www.msys2.org/
3. 将 `MinGW\bin` 添加到 PATH 环境变量

### Q: 如何处理超大文件（GB 级别）？

**A:** 本工具采用流式读取，理论上可以处理任意大小的文件。但建议：
- 确保磁盘空间充足
- 避免行号范围过大

### Q: 行号从 0 开始还是从 1 开始？

**A:** 行号从 **1** 开始计数，与常见文本编辑器一致。

---

## 许可证

MIT License

---

## 更新日志

### v1.0.0
- 初始版本发布
- 支持行号范围提取
- 支持 Windows/Linux/Mac 跨平台编译
- 添加静态编译选项，无需额外依赖
