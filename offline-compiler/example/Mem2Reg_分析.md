# Mem2Reg Pass 分析

## Pass 信息

- **全称**: Memory to Register
- **LLVM 命令**: `-mem2reg`
- **作用**: 将内存分配指令（alloca）转换为 SSA（Static Single Assignment）形式的寄存器

## 优化原理

### 优化前（内存模式）

```llvm
entry:
  %a = alloca i32, align 4      ; 在栈上分配内存
  store i32 %x, ptr %a          ; 写入内存
  %0 = load i32, ptr %a         ; 从内存读取
  %add = add i32 %0, 1
  store i32 %add, ptr %a        ; 再次写入
  %1 = load i32, ptr %a         ; 再次读取
```

**问题**:
- 每次变量变更都需要 `store` 到内存
- 每次使用变量都需要 `load` 从内存读取
- 产生大量冗余的内存访问指令
- 阻碍后续优化 Pass（如 CSE、GVN）

### 优化后（SSA 模式）

```llvm
entry:
  %add = add i32 %x, 1          ; 直接计算，结果在寄存器
  ; 后续直接使用 %add
```

**优势**:
- 消除所有 `alloca`/`load`/`store`
- 使用 SSA 形式的虚拟寄存器
- 数据流更清晰，便于分析
- 为后续优化创造条件

## 优化效果对比

### 指令数量

| 指标 | 优化前 | 优化后 | 减少 |
|------|--------|--------|------|
| `alloca` | 4 | 0 | -4 (100%) |
| `load` | 6 | 0 | -6 (100%) |
| `store` | 4 | 0 | -4 (100%) |
| 总指令数 | 16 | 6 | -10 (62.5%) |

### 代码行数

```
优化前：16 行
优化后: 6 行
减少：62.5%
```

## 实际应用场景

### 1. C 语言中的局部变量

```c
int foo(int x) {
    int a = x + 1;  // alloca + store
    int b = a * 2;  // load + mul + store
    return b;       // load + ret
}
```

### 2. 条件分支中的 Phi 节点

```c
int bar(int x, int y) {
    int result;
    if (x > 0) {
        result = x + y;  // 分支 1
    } else {
        result = x - y;  // 分支 2
    }
    return result;
}
```

Mem2Reg 会自动插入 Phi 节点：
```llvm
entry:
  %cmp = icmp sgt i32 %x, 0
  br i1 %cmp, label %then, label %else

then:
  %add = add i32 %x, %y
  br label %merge

else:
  %sub = sub i32 %x, %y
  br label %merge

merge:
  %result = phi i32 [ %add, %then ], [ %sub, %else ]
  ret i32 %result
```

## 为什么需要 Mem2Reg

1. **Clang 默认生成alloca**: Clang 为每个局部变量生成栈内存 slot
2. **便于调试**: 栈变量更容易映射回 C 源码
3. **优化时机**: Mem2Reg 通常是第一个优化 Pass，为后续 Pass 创造条件

## 典型优化顺序

```
clang -O0 → alloca/load/store → mem2reg → SSA IR → 其他优化 Pass
```

```
1. mem2reg (必须第一个)
2. simplifycfg
3. early-cse
4. instcombine
5. ... 其他 Pass
```

## 注意事项

1. **必须首先运行**: Mem2Reg 通常是第一个优化 Pass
2. **只适用于标量**: 数组/结构体不会被转换
3. **Alloca 的限制**: 只有特定模式的 alloca 会被转换
   - 必须是标量类型
   - 不能有地址逃逸（如取地址返回）
   - 必须在函数入口分配
