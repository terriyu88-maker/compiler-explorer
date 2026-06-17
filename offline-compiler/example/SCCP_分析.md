# SCCPPass 优化分析

## Pass 信息

- **名称**: SCCP
- **作用**: 稀疏条件常量传播，传播常量并剪枝不可达分支
- **优化效果**: 常量折叠 + 死代码消除
- **预期变化**: a=10 被传播，cmp=true，false 分支被删除

## 优化前 IR

```llvm
define i32 @sccp_example(i32 %x) {
entry:
  %a = add i32 5, 5
  %cmp = icmp sgt i32 %a, 8
  br i1 %cmp, label %true, label %false

true:
  %result1 = add i32 %x, %a
  ret i32 %result1

false:
  %result2 = sub i32 %x, %a
  ret i32 %result2
}

```

## 优化后 IR

```llvm
; ModuleID = '/tmp/tmpxzx0wa2k.ll'
source_filename = "/tmp/tmpxzx0wa2k.ll"

define i32 @sccp_example(i32 %x) {
entry:
  br i1 true, label %true, label %false

true:                                             ; preds = %entry
  %result1 = add i32 %x, 10
  ret i32 %result1

false:                                            ; preds = %entry
  ret i32 undef
}

```

## 主要变化分析

- **优化前指令数**: 12
- **优化后指令数**: 10
- **减少指令数**: 2

### 关键变化

SCCP 传播常量并删除不可达分支。

- `%a = 5 + 5` → `%a = 10` (常量折叠)
- `%cmp = 10 > 8` → `true` (条件确定为真)
- `false` 分支被删除（死代码消除）

## 使用方法

```bash
# 编译 C 代码到 IR
clang -O0 -S -emit-llvm SCCP.c -o SCCP_before.ll

# 运行 Pass
opt --sccp SCCP_before.ll -S -o SCCP_after.ll

# 查看差异
diff SCCP_before.ll SCCP_after.ll
```
