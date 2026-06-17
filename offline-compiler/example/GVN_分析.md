# GVNPass 优化分析

## Pass 信息

- **名称**: GVN
- **作用**: 全局值编号，跨基本块识别等价表达式
- **优化效果**: 全局范围的公共子表达式消除
- **预期变化**: 跨基本块的 x*2+y 被识别并重用

## 优化前 IR

```llvm
define i32 @gvn_example(i32 %x, i32 %y, i32 %flag) {
entry:
  %cmp = icmp sgt i32 %flag, 0
  br i1 %cmp, label %if, label %else

if:
  %mul1 = mul nsw i32 %x, 2
  %add1 = add nsw i32 %mul1, %y
  br label %merge

else:
  %mul2 = mul nsw i32 %x, 2
  %add2 = add nsw i32 %mul2, %y
  br label %merge

merge:
  %result = phi i32 [ %add1, %if ], [ %add2, %else ]
  %mul3 = mul nsw i32 %x, 2
  %add3 = add nsw i32 %mul3, %y
  %final = add nsw i32 %result, %add3
  ret i32 %final
}

```

## 优化后 IR

```llvm
; ModuleID = '/tmp/tmpyt_6xw0t.ll'
source_filename = "/tmp/tmpyt_6xw0t.ll"

define i32 @gvn_example(i32 %x, i32 %y, i32 %flag) {
entry:
  %cmp = icmp sgt i32 %flag, 0
  br i1 %cmp, label %if, label %else

if:                                               ; preds = %entry
  %mul1 = mul nsw i32 %x, 2
  %add1 = add nsw i32 %mul1, %y
  br label %merge

else:                                             ; preds = %entry
  %mul2 = mul nsw i32 %x, 2
  %add2 = add nsw i32 %mul2, %y
  br label %merge

merge:                                            ; preds = %else, %if
  %add3.pre-phi = phi i32 [ %add2, %else ], [ %add1, %if ]
  %mul3.pre-phi = phi i32 [ %mul2, %else ], [ %mul1, %if ]
  %result = phi i32 [ %add1, %if ], [ %add2, %else ]
  %final = add nsw i32 %result, %add3.pre-phi
  ret i32 %final
}

```

## 主要变化分析

- **优化前指令数**: 19
- **优化后指令数**: 20
- **减少指令数**: -1

### 关键变化


## 使用方法

```bash
# 编译 C 代码到 IR
clang -O0 -S -emit-llvm GVN.c -o GVN_before.ll

# 运行 Pass
opt --gvn GVN_before.ll -S -o GVN_after.ll

# 查看差异
diff GVN_before.ll GVN_after.ll
```
