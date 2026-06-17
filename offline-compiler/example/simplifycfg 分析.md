# SimplifyCFG Pass 分析

## Pass 功能

**SimplifyCFG**（Simplify Control Flow Graph）Pass 用于简化函数的控制流图（CFG），主要优化包括：

1. **删除不可达基本块**：移除没有前驱的基本块
2. **合并连续基本块**：如果两个基本块之间只有无条件跳转，可以合并
3. **消除空基本块**：删除不包含任何指令的空块
4. **简化条件分支**：将简单的 if-then-else 结构转换为 select 指令
5. **调整 Switch 指令**：优化 switch-case 结构

## 示例代码

### 优化前 IR

```llvm
define i32 @simplify_cfg_example(i32 %x) {
entry:
  %cmp = icmp eq i32 %x, 0
  br i1 %cmp, label %then, label %else

then:
  br label %exit

else:
  br label %exit

exit:
  %result = phi i32 [ 1, %then ], [ 2, %else ]
  ret i32 %result

unreachable_block:
  ; 这个基本块没有任何前驱，是不可达的
  %dead = add i32 100, 200
  ret i32 %dead
}
```

**结构分析**：
- **5 个基本块**：entry, then, else, exit, unreachable_block
- **不可达块**：`unreachable_block` 没有任何前驱（predecessors）
- **可合并块**：`then`和`else`只是无条件跳转到`exit`
- **Phi 节点**：`exit`块的 phi 节点选择来自 then/else 的值

### 优化后 IR

```llvm
define i32 @simplify_cfg_example(i32 %x) {
entry:
  %cmp = icmp eq i32 %x, 0
  %. = select i1 %cmp, i32 1, i32 2
  ret i32 %.
}
```

**优化效果**：
- **基本块数量**：5 → 1（删除 4 个）
- **不可达块**：完全删除
- **分支指令**：全部消除
- **Phi 节点**：转换为 `select` 指令
- **指令总数**：大幅减少

## 优化原理

### 1. 删除不可达基本块

```llvm
; 优化前
unreachable_block:
  %dead = add i32 100, 200
  ret i32 %dead

; 优化后
; （完全删除）
```

SimplifyCFG 通过 CFG 遍历识别没有前驱的基本块，这些块永远不可能被执行，因此可以安全删除。

### 2. 基本块合并

```llvm
; 优化前
then:
  br label %exit

else:
  br label %exit

exit:
  %result = phi i32 [ 1, %then ], [ 2, %else ]

; 优化后
entry:
  %. = select i1 %cmp, i32 1, i32 2
```

由于 `then`和`else`块都只包含无条件跳转到`exit`，SimplifyCFG 将三个块合并为一个，并将 phi 节点转换为`select` 指令。

### 3. Phi 转 Select

```llvm
; 优化前（Phi 节点）
%result = phi i32 [ 1, %then ], [ 2, %else ]

; 优化后（Select 指令）
%. = select i1 %cmp, i32 1, i32 2
```

当 phi 节点的前驱块可以通过单一条件判断区分时，SimplifyCFG 会将 phi 节点转换为更简洁的`select` 指令。

## 实际应用场景

### 场景 1：死代码删除

```c
// 编译前的 C 代码
int func(int x) {
    if (x > 0) {
        return 1;
    }
    // 编译器可能生成不可达块
    return 2;
    // 某些优化后残留的死代码
}
```

### 场景 2：If-else 合并

```c
// 编译前的 C 代码  
int func(int x, int y) {
    int result;
    if (x > 0) {
        result = y + 1;  // then 块
    } else {
        result = y + 1;  // else 块 - 相同的操作
    }
    return result;
}
```

## 与其他 Pass 的配合

SimplifyCFG 通常作为基础优化 Pass，与其他 Pass 配合使用：

1. **在优化管道早期运行**：为后续 Pass 提供简化的 CFG
2. **与 InstCombine 配合**：SimplifyCFG 简化控制流，InstCombine 简化数据流
3. **多次运行**：其他 Pass 可能创建新的简化机会，SimplifyCFG 会再次清理

## 性能影响

- **代码大小**：通常减少（删除死代码和冗余分支）
- **执行效率**：减少分支预测失败，提高指令级并行
- **后续优化**：简化的 CFG 有利于其他 Pass 发现和消除更多冗余

## 总结

SimplifyCFG 是 LLVM 优化管道中的"清洁工"，负责：
- 删除不可达代码
- 合并冗余基本块
- 简化控制流结构
- 为后续优化创造机会

虽然单个 SimplifyCFG Pass 的性能提升可能不明显，但它是高质量代码生成的基础，为后续更深层次的优化铺平道路。
