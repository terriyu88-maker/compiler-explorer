# CorrelatedValuePropagation Pass 分析

## Pass 信息

- **全称**: Correlated Value Propagation
- **LLVM 命令**: `-correlated-propagation` 或 `-gvn` (包含此优化)
- **作用**: 基于控制流图的分支条件，传播已知值，消除冗余比较和死代码

## 优化原理

### 什么是"相关值传播"

**相关值传播** = 利用控制流中已建立的条件，推断后续代码中变量已知信息

```c
if (x == 5) {
    // 这里已知 x == 5
    if (x == 5) {  // ← 冗余比较！
        return x + y;
    }
}
```

### 优化前（冗余比较）

```llvm
entry:
  %cmp = icmp eq i32 %x, 5
  br i1 %cmp, label %true, label %false

true:
  ; 从 entry 分支过来，已知 %x == 5
  %cmp2 = icmp eq i32 %x, 5    ; ← 冗余！已知为 true
  br i1 %cmp2, label %ret, label %false
```

**问题**:
- 同一条件的重复比较
- 多余的分支指令
- 浪费 CPU 周期

### 优化后（消除冗余）

```llvm
entry:
  %cmp = icmp eq i32 %x, 5
  br i1 %cmp, label %true, label %false

true:
  ; 直接跳转，比较已移除
  br label %ret
```

**优势**:
- 减少指令执行
- 减少分支预测开销
- 简化 CFG

## 传播的类型

### 1. 相等值传播

```llvm
;if (%x == 5) {
br i1 %cmp, label %true, label %false

true:
  ; 已知：%x = 5
  %add = add i32 %x, 1    ; → 可常量折叠为 6
```

### 2. 范围传播

```llvm
;if (%x > 0) {
br i1 %cmp, label %true, label %false

true:
  ; 已知：%x > 0
  %cmp2 = icmp sgt i32 %x, -1  ; → 已知为 true
```

### 3. 不等关系传播

```llvm
;if (%a > %b) {
br i1 %cmp, label %true, label %false

true:
  ; 已知：%a > %b
  %cmp2 = icmp sle i32 %a, %b  ; → 已知为 false
```

### 4. 逻辑推导

```llvm
;if (%x > 10 && %x < 20) {
br i1 %cmp1, label %check2, label %end
check2:
  br i1 %cmp2, label %body, label %end

body:
  ; 已知：10 < %x < 20
  %cmp3 = icmp sgt i32 %x, 15  ; → 未知，需要比较
  %cmp4 = icmp sgt i32 %x, 5   ; → 已知为 true
```

## 优化效果对比

### propagate_values 函数

| 指标 | 优化前 | 优化后 | 减少 |
|------|--------|--------|------|
| `icmp` 指令 | 3 | 2 | -1 |
| `br` 指令 | 3 | 2 | -1 |
| 基本块 | 5 | 4 | -1 |

### compare_same_value 函数

| 指标 | 优化前 | 优化后 | 减少 |
|------|--------|--------|------|
| `icmp` 指令 | 2 | 1 | -1 |
| `br` 指令 | 2 | 1 | -1 |
| 基本块 | 5 | 4 | -1 |
| 死代码 | 1 块 | 0 | -100% |

## 实际应用场景

### 1. 状态机

```c
switch (state) {
    case STATE_INIT:
        if (state == STATE_INIT) {  // 冗余
            // ...
        }
        break;
    case STATE_RUNNING:
        // ...
        break;
}
```

### 2. 边界检查

```c
int get_element(int* arr, int index, int size) {
    if (index >= 0 && index < size) {
        // 已知：0 <= index < size
        if (index < 0) {     // 冗余，已知为 false
            return -1;
        }
        return arr[index];
    }
    return -1;
}
```

### 3. 类型标签检查

```c
if (obj->type == TYPE_A) {
    // 已知 obj->type == TYPE_A
    if (obj->type == TYPE_A) {  // 冗余
        process_a(obj);
    }
}
```

## 与 GVN 的配合

CorrelatedValuePropagation 通常作为 **GVN Pass** 的一部分执行：

```
-opt-gvn 包含:
  - 全局值编号
  - 相关值传播
  - 死代码消除
  - 条件常量传播
```

## 典型优化序列

```
1. simplifycfg              → 简化 CFG 结构
2. mem2reg                  → SSA 化
3. gvn (含 correlated-prop) → 传播条件 + 消除冗余
4. instcombine              → 合并简化指令
5. dce                      → 删除死代码
```

## 注意事项

1. **保守处理**: 只有 100% 确定的情况才消除
2. **路径敏感**: 考虑所有可能路径
3. **Phi 节点**: 需要正确处理 SSA 的 phi 节点
4. **副作用**: 不调用可能有副作用的指令进行推测

## 调试技巧

```bash
# 只运行 correlated propagation
opt -correlated-propagation input.ll -S -o output.ll

# 作为 GVN 的一部分
opt -gvn input.ll -S -o output.ll

# 查看统计信息
opt -stats -gvn input.ll 2>&1 | grep -i "correlated\|propagat"
```
