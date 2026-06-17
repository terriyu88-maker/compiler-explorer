# SROAPass 优化分析

## Pass 信息

- **名称**: SROA
- **作用**: 标量替换聚合体，将栈上数组/结构体拆分为独立标量
- **优化效果**: 降低内存访问，启用更多寄存器优化
- **预期变化**: 数组被拆分为 4 个独立寄存器，alloca 和 load/store 被删除

## 优化前 IR

```llvm
define i32 @sroa_example(i32 %n) {
entry:
  %arr = alloca [4 x i32], align 4
  %0 = getelementptr [4 x i32], [4 x i32]* %arr, i32 0, i32 0
  store i32 %n, i32* %0, align 4
  %1 = getelementptr [4 x i32], [4 x i32]* %arr, i32 0, i32 1
  store i32 %n, i32* %1, align 4
  %2 = getelementptr [4 x i32], [4 x i32]* %arr, i32 0, i32 2
  store i32 %n, i32* %2, align 4
  %3 = getelementptr [4 x i32], [4 x i32]* %arr, i32 0, i32 3
  store i32 %n, i32* %3, align 4
  %a = load i32, i32* %0, align 4
  %b = load i32, i32* %1, align 4
  %c = load i32, i32* %2, align 4
  %d = load i32, i32* %3, align 4
  %sum = add nsw i32 %a, %b
  %sum2 = add nsw i32 %sum, %c
  %sum3 = add nsw i32 %sum2, %d
  ret i32 %sum3
}

```

## 优化后 IR

```llvm
; ModuleID = '/tmp/tmpf2vkxd1j.ll'
source_filename = "/tmp/tmpf2vkxd1j.ll"

define i32 @sroa_example(i32 %n) {
entry:
  %sum = add nsw i32 %n, %n
  %sum2 = add nsw i32 %sum, %n
  %sum3 = add nsw i32 %sum2, %n
  ret i32 %sum3
}

```

## 主要变化分析

- **优化前指令数**: 20
- **优化后指令数**: 8
- **减少指令数**: 12

### 关键变化


## 使用方法

```bash
# 编译 C 代码到 IR
clang -O0 -S -emit-llvm SROA.c -o SROA_before.ll

# 运行 Pass
opt --sroa SROA_before.ll -S -o SROA_after.ll

# 查看差异
diff SROA_before.ll SROA_after.ll
```
