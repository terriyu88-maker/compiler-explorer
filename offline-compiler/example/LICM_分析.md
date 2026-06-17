# LICM Pass 分析

## Pass 信息

- **全称**: Loop Invariant Code Motion
- **LLVM 命令**: `-licm`
- **作用**: 将循环中不变的计算移到循环外，减少重复计算

## 优化原理

### 什么是循环不变代码

循环不变代码是指在**循环的每次迭代中计算结果都相同**的表达式。

```c
int scale = multiplier * 100;  // 定义在循环外

for (int i = 0; i < n; i++) {
    int scaled = scale * 2;    // 循环不变！每次结果相同
    sum += arr[i] * scaled;
}
```

### 优化前（重复计算）

```llvm
for.body:
  ; 每次迭代都重新计算
  %3 = load i32, ptr %scale
  %mul2 = mul i32 %3, 2        ; ← 重复 n 次！
  store i32 %mul2, ptr %scaled
  
  ; 使用结果
  %6 = load i32, ptr %scaled
  %mul3 = mul i32 %5, %6
  
  %inc = add i32 %8, 1
  br label %for.cond
```

**浪费**:
- `n` 次迭代 × 1 次乘法 = **n 次多余计算**
- 如果 n=100，多执行 99 次无用的 `scale * 2`

### 优化后（提升一次）

```llvm
entry:
  ; 【提升】只计算一次！
  %scaled = mul i32 %mul, 2
  
for.body:
  ; 直接使用提升后的结果
  %5 = load i32, ptr %scaled
  %mul3 = mul i32 %4, %5
  ; mul2 计算消失了！
  
  %inc = add i32 %7, 1
  br label %for.cond
```

**节省**:
- 只计算 1 次 `scale * 2`
- 节省 n-1 次乘法

## 优化效果对比

### 计算次数对比 (假设 n=100)

| 计算 | 优化前 | 优化后 | 节省 |
|------|--------|--------|------|
| `scale * 2` | 100 次 | 1 次 | 99 次 |
| 循环内指令 | ~15 条 | ~12 条 | 20% |
| 总执行指令 | 1500 条 | 1212 条 | 19.2% |

### 性能提升估算

```
原始：100 次迭代 × 15 条指令 = 1500 条
优化：1 次预计算 + 100 次 × 12 条 = 1201 条

加速比：1500 / 1201 ≈ 1.25x (25% 提升)
```

## LICM 的判定条件

不是所有循环外提升都是安全的。LICM 需要满足：

### 1. 支配条件

不变指令必须**支配**所有循环出口：

```llvm
; 正确：entry 支配所有出口
entry:
  %x = add %a, %b    ; 支配 for.cond 和 for.end
  br label %for.cond

; 错误：如果从不执行，不能提升
br i1 %cond, label %loop, label %exit
loop:
  %x = add %a, %b    ; 如果 cond=false，不执行！
```

### 2. 不变条件

所有操作数必须是循环不变的：

```llvm
; 不变：所有操作数都在循环外定义
%x = load i32, ptr %scale   ; %scale 在循环外
%y = mul i32 %x, 2          ; 可提升

; 可变：依赖循环变量
%z = load i32, ptr %arr[i]  ; %i 是循环变量！不可提升
```

### 3. 不改变语义

提升后不能改变程序行为：

```llvm
; 不能提升：可能有副作用
%val = call i32 @side_effect()  ; 有副作用！

; 不能提升：可能异常
%val = load i32, ptr %maybe_null  ; 可能 crash
```

## 实际应用场景

### 1. 数学计算

```c
double compute(double* arr, int n, double scale) {
    double result = 0;
    double factor = scale * scale * 2;  // 提升！
    
    for (int i = 0; i < n; i++) {
        result += arr[i] * factor;
    }
    return result;
}
```

### 2. 数组索引

```c
void process(int* matrix, int row, int cols) {
    int row_offset = row * cols;  // 提升！
    
    for (int c = 0; c < cols; c++) {
        matrix[row_offset + c] *= 2;
    }
}
```

### 3. 条件判断

```c
int sum_positive(int* arr, int n) {
    int sum = 0;
    int threshold = get_threshold();  // 提升！
    
    for (int i = 0; i < n; i++) {
        if (arr[i] > threshold) {  // 条件值不变
            sum += arr[i];
        }
    }
    return sum;
}
```

## 与其他 Pass 的配合

```
典型优化顺序:

1. mem2reg      → 转换 alloca 为 SSA
2. simplifycfg   → 简化 CFG
3. licm          → 提升循环不变代码
4. loop-unroll   → 展开循环（利用已提升的代码）
5. instcombine   → 合并简化指令
```

## 注意事项

1. **安全性优先**: LICM 保守处理，不确定就不提升
2. **与 GVN 配合**: GVN 先识别等价表达式，LICM 再提升
3. **循环嵌套**: 从内层循环向外层依次处理
4. **内存别名**: 有别名可能时不提升 store 操作
