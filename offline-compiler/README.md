# 离线编译器

一个可视化的 C/C++ 编译工具，支持编译到 LLVM IR 和机器码，以及完整的编译 Pass 可视化和对比。

## 🌐 在线预览

**https://8000-b07670e16eb7b3b0.monkeycode-ai.online**

可以直接访问在线版本，无需本地部署！

## 功能特性

- **C/C++ 编译**: 编译 C/C++ 代码到 LLVM IR
- **机器码生成**: 编译 C/C++ 代码到 x86-64 机器码 (带反汇编)
- **优化级别**: 支持 O0, O1, O2, O3 不同优化级别
- **Pass 管理**: 查看编译过程中执行的所有 LLVM Pass
- **IR 对比**: 可视化查看每个 Pass 执行前后的 IR 变化
- **编译阶段**: 展示从源码到可执行文件的完整编译阶段

## 技术栈

- **后端**: Python + FastAPI
- **前端**: React + TypeScript + Vite + Monaco Editor
- **编译器**: Clang/LLVM 14 + binutils (objdump)

## 系统要求

- Python 3.8+
- Node.js 16+
- Clang/LLVM 10+
- binutils (用于反汇编)

## 快速开始

### 1. 启动后端

```bash
cd backend
pip install -r requirements.txt
python3 main.py
```

后端服务将在 http://localhost:8000 启动

### 2. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端服务将在 http://localhost:3000 启动

### 3. 访问应用

打开浏览器访问 http://localhost:3000

**💡 在线版本**：访问 https://3000-b07670e16eb7b3b0.monkeycode-ai.online 直接使用，无需部署！

## 💡 使用技巧

### Pass 对比最佳实践

**推荐：使用纯 IR 示例**

clang -O0 生成的 IR 包含大量 `alloca`/`store`/`branch` 指令，某些 Pass 效果不明显：

- ✅ **SimplifyCFG**：使用预设的纯 IR 示例（包含不可达块），可看到 5 个基本块 → 1 个块
- ⚠️ **C 代码示例**：由于每个分支独立的 store 操作，SimplifyCFG 无法合并非等价块

**操作方式**：
1. 在线访问或本地启动后，切换到"Pass 对比"标签页
2. 在"或加载 IR 示例"下拉框选择预设示例
3. 系统自动选择对应的 Pass 并显示优化效果

### 各 Pass 示例

| Pass | 优化效果 | 推荐示例类型 |
|------|----------|-------------|
| SimplifyCFG | 删除不可达块、合并连续块 | 纯 IR（5 块→1 块） |
| EarlyCSE | 消除重复计算 | 纯 IR（2 次 mul→1 次） |
| InstCombine | 指令简化优化 | 纯 IR（x+0→x） |
| GVN | 全局值编号 | C 代码或 IR |
| SROA | 标量替换聚合体 | C 代码（数组→寄存器） |
| SCCP | 常量传播+死代码消除 | C 代码或 IR |

## 目录结构

```
offline-compiler/
├── backend/
│   ├── main.py              # FastAPI 入口
│   ├── compiler.py          # 编译核心逻辑
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx          # 主应用组件
│   │   ├── main.tsx         # 入口文件
│   │   └── App.css          # 样式
│   ├── index.html
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

## API 接口

### POST /api/compile/ir

编译 C/C++ 代码到 LLVM IR

```json
{
  "source_code": "int add(int a, int b) { return a + b; }",
  "optimize": false
}
```

### POST /api/compile/binary

编译 C/C++ 代码到机器码

```json
{
  "source_code": "int add(int a, int b) { return a + b; }",
  "optimize": true
}
```

### POST /api/compilation/passes

获取编译过程中执行的所有 Pass

```json
{
  "optimize_level": "O2"
}
```

### POST /api/pass/run

在 LLVM IR 上运行指定的 Pass

```json
{
  "ir_code": "...",
  "pass_name": "instcombine"
}
```

## 使用示例

### 编译 C 代码到 LLVM IR

1. 在"源代码编辑"标签页输入 C/C++ 代码
2. 选择是否启用优化
3. 点击"编译到 LLVM IR"按钮
4. 切换到"LLVM IR"标签页查看生成的 IR 代码

### 查看编译 Pass

1. 选择优化级别 (O0/O1/O2/O3)
2. 切换到"编译 Pass"标签页
3. 查看编译阶段和 LLVM Pass 列表

### Pass 对比

1. 编译代码生成 IR
2. 切换到"Pass 对比"标签页
3. 选择一个 Pass (如 instcombine, mem2reg)
4. 点击"运行 Pass"
5. 在 Diff 视图中查看 Pass 执行前后的变化

## License

MIT
