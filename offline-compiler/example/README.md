# LLVM Pass 示例集合

本目录包含了各个 LLVM Pass 的演示示例，用于展示每个优化 Pass 的具体作用。

## 目录结构

```
example/
├── README.md                      # 本文件
├── {PassName}.c                   # C 语言示例源代码（参考）
├── {PassName}_before.ll           # 优化前的 IR
├── {PassName}_after.ll            # 优化后的 IR
└── {PassName}_分析.md             # 详细分析文档
```

## 包含的 Pass

| Pass | 文件名 | 作用 | 优化效果 |
|------|--------|------|----------|
| SimplifyCFG | simplifycfg_before.ll | 简化控制流图 | 5 个基本块→1 个，删除不可达块 |
| InstCombine | InstCombine.c | 指令合并 | x+0→x, x*2→x<<1 |
| EarlyCSE | EarlyCSE.c | 公共子表达式消除 | 重复计算→重用 |
| GVN | GVN.c | 全局值编号 | 跨基本块 CSE |
| SROA | SROA.c | 标量替换聚合体 | 数组→寄存器 |
| SCCP | SCCP.c | 稀疏条件常量传播 | 常量折叠 + 死代码消除 |
| Mem2Reg | Mem2Reg.c | 内存转寄存器 | alloca/load/store→SSA |
| LoopUnroll | LoopUnroll.c | 循环展开 | 消除循环控制开销 |
| LICM | LICM.c | 循环不变代码移动 | 重复计算→1 次 |
| DeadArgElim | DeadArgElim.c | 死参数消除 | 删除未用参数 |
| CorrelatedValuePropagation | CorrelatedValuePropagation.c | 相关值传播 | 消除冗余条件 |

> **注意**：SimplifyCFG Pass 推荐使用 `simplifycfg_before.ll` 纯 IR 示例，因为 clang -O0 生成的 C 代码 IR 包含大量 alloca/branch 指令，优化效果不明显。

## 快速开始

### 1. SimplifyCFG Pass（特别推荐）

**⚠️ 重要**：clang -O0 从 C 代码生成的 IR 中，SimplifyCFG 优化效果不明显，因为：
- 每个基本块都有独立的 `alloca`/`store`/`branch` 指令
- 即使两个分支返回相同值，clang 也会生成独立的 store 操作
- SimplifyCFG 无法合并有副作用的基本块

**推荐方式**：使用纯 IR 示例 `simplifycfg_before.ll`

```bash
# 查看纯 IR 示例（包含不可达基本块）
cat simplifycfg_before.ll

# 在网页上使用：
# 1. 复制 simplifycfg_before.ll 的全部内容
# 2. 粘贴到网页编辑器
# 3. 选择 SimplifyCFGPass
# 4. 点击"对比 Pass 效果"
# 5. 看到：5 个基本块 → 1 个基本块
```

### 2. 新增 Pass 示例

#### Mem2Reg（基础优化）

```bash
# 内存到寄存器转换（推荐第一个运行）
opt -mem2reg Mem2Reg_before.ll -S -o Mem2Reg_after.ll
```

**效果**: 消除所有 `alloca`/`load`/`store`，转换为 SSA 形式

#### LoopUnroll（循环展开）

```bash
# 展开小循环
opt -loop-unroll LoopUnroll_before.ll -S -o LoopUnroll_after.ll
```

**效果**: 4 次迭代 → 4 条直接指令，消除循环控制

#### LICM（循环不变代码移动）

```bash
# 将重复计算移到循环外
opt -licm LICM_before.ll -S -o LICM_after.ll
```

**效果**: `n` 次计算 → 1 次计算

#### DeadArgElim（死参数消除）

```bash
# 删除未使用参数
opt -deadargelim DeadArgElim_before.ll -S -o DeadArgElim_after.ll
```

**效果**: 函数签名精简，调用开销降低

#### CorrelatedValuePropagation（相关值传播）

```bash
# 基于条件传播已知值
opt -correlated-propagation CorrelatedValuePropagation_before.ll -S -o output.ll
```

**效果**: 消除冗余比较和死代码

### 3. 查看某个 Pass 的分析

```bash
cat EarlyCSE_分析.md
cat Mem2Reg_分析.md
cat LoopUnroll_分析.md
```

### 4. 手动编译和运行

```bash
# 编译 C 代码到 IR
clang -O0 -S -emit-llvm EarlyCSE.c -o EarlyCSE_before.ll

# 运行 EarlyCSE Pass
opt --early-cse EarlyCSE_before.ll -S -o EarlyCSE_after.ll

# 对比差异
diff EarlyCSE_before.ll EarlyCSE_after.ll
```

### 5. 使用 Web 界面

1. 打开 https://3000-b07670e16eb7b3b0.monkeycode-ai.online
2. 切换到"Pass 对比"标签页
3. **对于 SimplifyCFG**：复制 `simplifycfg_before.ll` 内容到左侧编辑器
4. **对于其他 Pass**：点击"示例代码"标签页，加载对应示例
5. 选择 Pass 名称
6. 点击"对比 Pass 效果"

## 各 Pass 详细说明

### SimplifyCFGPass

**作用**: 简化控制流图（Control Flow Graph）

**优化示例**:
- 删除不可达基本块（没有前驱的块）
- 合并连续的基本块（只有无条件跳转的块）
- 用 select 指令替换简单 if-else 结构
- 消除空基本块

**效果**:
```llvm
; 优化前（5 个基本块，包含不可达块）
entry:
  br i1 %cmp, label %then, label %else
then:  br label %exit
else:  br label %exit
exit:  %result = phi i32 [ 1, %then ], [ 2, %else ]
unreachable:  ; 不可达！
  ret i32 999

; 优化后（1 个基本块）
entry:
  %cmp = icmp eq i32 %x, 0
  %. = select i1 %cmp, i32 1, i32 2
  ret i32 %.
```

### InstCombinePass

**作用**: 指令合并优化

**优化示例**:
- `add x, 0` → `x` (删除)
- `mul x, 1` → `x` (删除)
- `mul x, 2` → `shl x, 1` (移位)
- `div x, 2` → `ashr x, 1` (算术右移)
- `and x, x` → `x` (删除)
- `or x, 0` → `x` (删除)
- `xor (xor x, -1), -1` → `x` (双重取反)

### EarlyCSEPass

**作用**: 早期公共子表达式消除

**优化示例**:
```llvm
; 优化前 (三次重复计算)
%mul1 = mul %x, %y
%add1 = add %mul1, 10
%mul2 = mul %x, %y    ; ← 重复
%add2 = add %mul2, 10 ; ← 重复
%mul3 = mul %x, %y    ; ← 重复
%add3 = add %mul3, 10 ; ← 重复

; 优化后 (只计算一次)
%mul1 = mul %x, %y
%add1 = add %mul1, 10
; 后续直接使用%add1
```

### GVNPass

**作用**: 全局值编号

**优化示例**:
- 跨基本块识别等价表达式
- 全局范围的 CSE

### SROAPass

**作用**: 标量替换聚合体

**优化示例**:
```llvm
; 优化前 (数组访问)
%arr = alloca [4 x i32]
store i32 %n, ptr %arr[0]
store i32 %n, ptr %arr[1]
...
%a = load ptr %arr[0]

; 优化后 (独立标量)
%a = alloca i32
%b = alloca i32
store i32 %n, ptr %a
store i32 %n, ptr %b
...
```

### SCCPPass

**作用**: 稀疏条件常量传播

**优化示例**:
```llvm
; 优化前
%a = add 5, 5           ; %a = 10
%cmp = icmp sgt %a, 8   ; true
br i1 %cmp, label %T, %F

T: ... ; 保留
F: ... ; 死代码删除
```

### Mem2RegPass

**作用**: 内存到寄存器转换

**优化示例**:
```llvm
; 优化前
%a = alloca i32
store i32 %x, ptr %a
%0 = load i32, ptr %a

; 优化后
%a = %x  ; SSA 形式
```

### LoopUnrollPass

**作用**: 循环展开

**优化示例**:
```c
// 优化前
for (int i = 0; i < 4; i++) {
    sum += arr[i];
}

// 优化后（完全展开）
sum += arr[0];
sum += arr[1];
sum += arr[2];
sum += arr[3];
```

### LICMPass

**作用**: 循环不变代码移动

**优化示例**:
```c
// 优化前
for (int i = 0; i < n; i++) {
    int scale = factor * 2;  // 每次都计算
    sum += arr[i] * scale;
}

// 优化后
int scale = factor * 2;  // 移到循环外
for (int i = 0; i < n; i++) {
    sum += arr[i] * scale;
}
```

### DeadArgElimPass

**作用**: 死参数消除

**优化示例**:
```llvm
; 优化前
define void @foo(i32 %unused) {
  ret void
}

; 优化后
define void @foo() {
  ret void
}
```

### CorrelatedValuePropagationPass

**作用**: 相关值传播

**优化示例**:
```llvm
; 优化前
br i1 %cmp, label %true, label %false
true:
  %cmp2 = icmp eq %x, 5   ; 冗余！已知为 true
  br i1 %cmp2, ...

; 优化后
br i1 %cmp, label %true, label %false
true:
  ; 直接跳转，比较已移除
  br label %ret
```

## 典型优化顺序

推荐的 LLVM 优化 Pass 顺序：

```
1. mem2reg           → 转换 alloca 为 SSA
2. simplifycfg       → 简化控制流图
3. early-cse         → 基本块内 CSE
4. gvn               → 全局值编号
5. licm              → 循环不变代码移动
6. loop-unroll       → 循环展开
7. instcombine       → 指令合并
8. deadargelim       → 死参数消除
9. dce               → 死代码消除
```

## 注意事项

1. **使用 -O0 编译**: 确保看到未优化的原始 IR
2. **直接 IR 示例**: 为清晰展示效果，部分示例直接使用 LLVM IR
3. **Pass 顺序重要**: 通常需要 mem2reg → 其他优化 Pass
4. **基本块内优化**: EarlyCSE 只在同一基本块内有效
5. **循环优化依赖**: LICM/LoopUnroll 需要先有规范的循环结构

## 更多信息

- [LLVM Pass 文档](https://llvm.org/docs/Passes.html)
- [LLVM 语言参考](https://llvm.org/docs/LangRef.html)
- [LLVM 优化指南](https://llvm.org/docs/CodeGenerator.html)
