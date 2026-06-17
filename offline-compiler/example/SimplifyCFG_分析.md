# SimplifyCFGPass 优化分析

## Pass 信息

- **名称**: SimplifyCFG
- **作用**: 简化控制流图，合并基本块、用 select 替换简单分支
- **优化效果**: 减少分支指令，提高指令级并行性
- **预期变化**: phi 节点被替换为 select 指令

## 优化前 IR

```llvm
define i32 @simplify_branch(i32 %x, i32 %y) {
entry:
  %cmp = icmp sgt i32 %x, %y
  br i1 %cmp, label %if, label %else

if:
  %sub1 = sub nsw i32 %x, %y
  br label %exit

else:
  %sub2 = sub nsw i32 %y, %x
  br label %exit

exit:
  %result = phi i32 [ %sub1, %if ], [ %sub2, %else ]
  ret i32 %result
}

```

## 优化后 IR

```llvm
; ModuleID = '/tmp/tmp1u9h1s3z.ll'
source_filename = "/tmp/tmp1u9h1s3z.ll"

define i32 @simplify_branch(i32 %x, i32 %y) {
entry:
  %cmp = icmp sgt i32 %x, %y
  %sub1 = sub nsw i32 %x, %y
  %sub2 = sub nsw i32 %y, %x
  %result = select i1 %cmp, i32 %sub1, i32 %sub2
  ret i32 %result
}

```

## 主要变化分析

- **优化前指令数**: 14
- **优化后指令数**: 9
- **减少指令数**: 5

### 关键变化

SimplifyCFG 将分支结构简化为 select 指令。

**优化前**: cmp + br + 两个基本块 + phi 节点
**优化后**: select 指令直接计算结果

## 使用方法

```bash
# 编译 C 代码到 IR
clang -O0 -S -emit-llvm SimplifyCFG.c -o SimplifyCFG_before.ll

# 运行 Pass
opt --simplifycfg SimplifyCFG_before.ll -S -o SimplifyCFG_after.ll

# 查看差异
diff SimplifyCFG_before.ll SimplifyCFG_after.ll
```
