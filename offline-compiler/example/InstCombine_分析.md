# InstCombinePass 优化分析

## Pass 信息

- **名称**: InstCombine
- **作用**: 指令合并优化，简化算术运算、消除冗余指令
- **优化效果**: 减少指令数量，x+0→x, x*1→x, x*2→x<<1
- **预期变化**: add x,0 删除，mul x,1 删除，mul x,2 转为 lshr/ashl

## 优化前 IR

```llvm
define i32 @inst_combine(i32 %x) {
entry:
  %a = add i32 %x, 0
  %b = mul i32 %x, 1
  %c = mul i32 %x, 2
  %d = sdiv i32 %x, 2
  %e = and i32 %x, %x
  %f = or i32 %x, 0
  %notx = xor i32 %x, -1
  %g = xor i32 %notx, -1
  %result = add i32 %a, %b
  %result2 = add i32 %result, %c
  ret i32 %result2
}

```

## 优化后 IR

```llvm
; ModuleID = '/tmp/tmp3ttc8vw_.ll'
source_filename = "/tmp/tmp3ttc8vw_.ll"

define i32 @inst_combine(i32 %x) {
entry:
  %result2 = shl i32 %x, 2
  ret i32 %result2
}

```

## 主要变化分析

- **优化前指令数**: 14
- **优化后指令数**: 6
- **减少指令数**: 8

### 关键变化

InstCombine 优化了各种冗余算术运算。

- `add x, 0` → `x` (删除)
- `mul x, 1` → `x` (删除)
- `mul x, 2` → `shl x, 1` (移位代替乘法)
- `and x, x` → `x` (删除)
- `or x, 0` → `x` (删除)
- `xor (xor x, -1), -1` → `x` (双重取反)

## 使用方法

```bash
# 编译 C 代码到 IR
clang -O0 -S -emit-llvm InstCombine.c -o InstCombine_before.ll

# 运行 Pass
opt --instcombine InstCombine_before.ll -S -o InstCombine_after.ll

# 查看差异
diff InstCombine_before.ll InstCombine_after.ll
```
