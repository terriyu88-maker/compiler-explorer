# LoopUnroll Pass 分析

## Pass 信息

- **全称**: Loop Unroll
- **LLVM 命令**: `-loop-unroll`
- **作用**: 展开循环体，减少分支开销，增加指令级并行机会

## 优化原理

### 优化前（循环结构）

```llvm
br label %for.cond

for.cond:
  %i = phi i32 [ 0, %entry ], [ %inc, %for.body ]
  %cmp = icmp slt i32 %i, 4
  br i1 %cmp, label %for.body, label %for.end

for.body:
  ; 循环体
  %inc = add i32 %i, 1
  br label %for.cond

for.end:
  ; 循环结束
```

**问题**:
- 每次迭代都需要条件判断 (`icmp`)
- 每次迭代都需要分支 (`br`)
- 每次迭代都需要计数器更新 (`inc`)
- CPU 分支预测可能失败

### 优化后（展开结构）

```llvm
; 直接展开 4 次迭代
%0 = ...  ; 迭代 1
%1 = ...  ; 迭代 2
%2 = ...  ; 迭代 3
%3 = ...  ; 迭代 4
%result = add ...
ret i32 %result
```

**优势**:
- 消除循环控制指令
- 消除所有分支
- 指令级并行度更高
- CPU 流水线更高效

## 优化效果对比

### 指令数量对比

| 指标 | 优化前 | 优化后 | 减少 |
|------|--------|--------|------|
| `icmp` | 4 | 0 | -4 |
| `br` | 8 | 0 | -8 |
| `phi` | 2 | 0 | -2 |
| 循环控制开销 | 10+ | 0 | 100% |

### 基本块数量

```
优化前：4 个基本块（entry, for.cond, for.body, for.end）
优化后：1 个基本块（entry）
减少：75%
```

## 循环展开的两种模式

### 1. 完全展开 (Full Unroll)

适用于**小固定次数**循环：

```c
for (int i = 0; i < 4; i++) {
    sum += arr[i];
}
```

展开为：
```c
sum += arr[0];
sum += arr[1];
sum += arr[2];
sum += arr[3];
```

### 2. 部分展开 (Partial Unroll)

适用于**较大次数**循环：

```c
// 展开因子 = 4
for (int i = 0; i < n; i += 4) {
    sum += arr[i];
    sum += arr[i+1];
    sum += arr[i+2];
    sum += arr[i+3];
}
```

**优势**:
- 减少 75% 的分支
- 代码大小增长 4 倍（而非 n 倍）

## 展开的优缺点

### 优点 ✅

1. **减少分支开销**: 消除循环条件判断
2. **增加 ILP**: 更多独立指令可并行执行
3. **更好的调度**: 指令调度器有更多自由度
4. **减少寄存器压力**: 不需要维护循环计数器

### 缺点 ❌

1. **代码膨胀**: 展开越多，代码越大
2. **缓存影响**: 可能增加指令缓存压力
3. **编译时间**: 更大的 IR 需要更长编译时间
4. **不适合大循环**: 次数太多时不宜完全展开

## 实际应用场景

### 1. 小数组处理

```c
int sum4(int a, int b, int c, int d) {
    int arr[4] = {a, b, c, d};
    int sum = 0;
    for (int i = 0; i < 4; i++)  // 展开！
        sum += arr[i];
    return sum;
}
```

### 2. 矩阵运算

```c
// 4x4 矩阵乘法
for (int i = 0; i < 4; i++) {      // 展开外层
    for (int j = 0; j < 4; j++) {  // 展开内层
        C[i][j] = 0;
        for (int k = 0; k < 4; k++)
            C[i][j] += A[i][k] * B[k][j];
    }
}
```

### 3. SIMD 优化准备

```c
// 展开后可更好地向量化
for (int i = 0; i < 8; i += 4) {
    // 每次处理 4 个元素，适合 SIMD
    out[i]   = in[i]   * scale;
    out[i+1] = in[i+1] * scale;
    out[i+2] = in[i+2] * scale;
    out[i+3] = in[i+3] * scale;
}
```

## 优化级别

| -O 级别 | 循环展开策略 |
|---------|-------------|
| -O0 | 不展开 |
| -O1 | 小循环完全展开 |
| -O2 | 部分展开 + 启发式 |
| -O3 | 激进展开 |
