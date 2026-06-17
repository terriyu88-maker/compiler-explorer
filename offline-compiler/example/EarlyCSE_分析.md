# EarlyCSEPass 优化分析

## Pass 信息

- **名称**: EarlyCSE
- **作用**: 早期公共子表达式消除，同一基本块内识别重复计算
- **优化效果**: 避免重复计算，重用已计算的值
- **预期变化**: 三次 x*y+10 优化为一次计算，后面重用%add1

## 优化前 IR

```llvm
define i32 @early_cse(i32 %x, i32 %y) {
entry:
  %mul1 = mul nsw i32 %x, %y
  %add1 = add nsw i32 %mul1, 10
  %mul2 = mul nsw i32 %x, %y
  %add2 = add nsw i32 %mul2, 10
  %mul3 = mul nsw i32 %x, %y
  %add3 = add nsw i32 %mul3, 10
  %result = add nsw i32 %add1, %add2
  %final = add nsw i32 %result, %add3
  ret i32 %final
}

```

## 优化后 IR

```llvm
; ModuleID = '/tmp/tmpyy_64set.ll'
source_filename = "/tmp/tmpyy_64set.ll"

define i32 @early_cse(i32 %x, i32 %y) {
entry:
  %mul1 = mul nsw i32 %x, %y
  %add1 = add nsw i32 %mul1, 10
  %result = add nsw i32 %add1, %add1
  %final = add nsw i32 %result, %add1
  ret i32 %final
}

```

## 主要变化分析

- **优化前指令数**: 12
- **优化后指令数**: 9
- **减少指令数**: 3

### 关键变化

EarlyCSE 识别了同一基本块内的重复计算，将三次 `x * y + 10` 优化为一次计算。

**优化前**: 三次独立的 mul 和 add 指令
**优化后**: 只保留一次计算，后续引用重用%add1

## 使用方法

```bash
# 编译 C 代码到 IR
clang -O0 -S -emit-llvm EarlyCSE.c -o EarlyCSE_before.ll

# 运行 Pass
opt --earlycse EarlyCSE_before.ll -S -o EarlyCSE_after.ll

# 查看差异
diff EarlyCSE_before.ll EarlyCSE_after.ll
```
