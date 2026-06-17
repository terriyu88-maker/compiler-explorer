# DeadArgElim Pass 分析

## Pass 信息

- **全称**: Dead Argument Elimination
- **LLVM 命令**: `-deadargelim`
- **作用**: 删除函数中未使用的参数，优化函数签名

## 优化原理

### 什么是"死参数"

**死参数** = 函数签名中声明但函数体从未使用的参数

```c
void foo(int a, int b, int c) {
    printf("Hello\n");
    // a, b, c 都没有使用
}
```

### 优化前（冗余参数）

```llvm
define void @unused_param(i32 %a, i32 %b, i32 %c) {
  ; 虽然接收 3 个参数，但完全不用
  call void @printf(...)
  ret void
}

; 调用处仍然传递 3 个参数
call void @unused_param(i32 1, i32 2, i32 3)
```

**问题**:
- 浪费寄存器/栈空间传递无用数据
- 增加调用开销（push 参数）
- 函数签名不清晰

### 优化后（精简参数）

```llvm
define void @unused_param() {
  ; 无参数，更简洁
  call void @printf(...)
  ret void
}

; 调用处不再传递参数
call void @unused_param()
```

**优势**:
- 减少调用开销
- 函数签名更清晰
- 减少寄存器压力

## 优化效果对比

### 字节码大小

| 函数 | 优化前 | 优化后 | 减少 |
|------|--------|--------|------|
| unused_param | 3 参数 | 0 参数 | -3 |
| partial_use | 3 参数 | 2 参数 | -1 |

### 调用开销

```
优化前（x86-64 System V ABI）:
  mov edi, 1        ; 参数 a
  mov esi, 2        ; 参数 b
  mov edx, 3        ; 参数 c
  call @unused_param
  ; 3 条 mov 指令

优化后:
  call @unused_param
  ; 0 条 mov 指令
```

## 哪些参数可以被删除

### ✅ 可以删除

1. **完全未使用的参数**
```llvm
define i32 @foo(i32 %unused) {
  ret i32 42  ; %unused 从未加载
}
```

2. **Internal 函数的未使用参数**
```llvm
define internal void @helper(i32 %used, i32 %unused) {
  ; %unused 未使用，函数只在模块内可见
  ; 可以安全删除
}
```

3. **所有调用点都一致的未使用参数**
```llvm
; 所有调用都不传递该参数的有效值
call void @bar(i32 undef)
call void @bar(i32 undef)
; 参数可以删除
```

### ❌ 不能删除

1. **外部可见函数的参数**
```llvm
define dso_local void @api(int a, int b) {
  ; b 未使用，但可能 ABI 要求保留
  use(a);
}
```

2. **虚函数覆盖的参数**
```cpp
class Base {
  virtual void foo(int x, int y);
};
class Derived : public Base {
  void foo(int x, int y) override {
    use(x);  // y 未使用但签名必须匹配
  }
};
```

3. **函数指针调用的参数**
```c
typedef void (*callback_t)(int a, int b);
void register_callback(callback_t cb);
// cb 的参数签名必须保持一致
```

## 实际应用场景

### 1. 回调函数占位符

```c
// 早期设计的回调
typedef void (*callback_t)(int result, void* user_data, int flags);

// 后来发现后两个参数不需要
void my_callback(int result, void* user_data, int flags) {
    printf("Result: %d\n", result);
    // user_data, flags 从未使用
}
```

DeadArgElim 可删除未使用参数。

### 2. 继承层次中的虚函数

```cpp
class Shape {
public:
    virtual void draw(int flags) { ... }
};

class Circle : public Shape {
public:
    void draw(int flags) override {
        // flags 未使用，但必须保留签名
        draw_circle();
    }
};
```

对于标记为 `internal` 的覆盖函数，可以删除死参数。

### 3. 代码演进遗留

```c
// 最初版本
void process(int* data, int size, int stride, int flags) {
    // 只用了前两个参数
    for (int i = 0; i < size; i++) ...
}

// 后来添加了 stride 和 flags，但一直没实现
```

## 与其他 Pass 的配合

```
优化流水线:

1. -mem2reg      → SSA 化
2. -deadargelim  → 删除死参数
3. -ipconstprop  → 跨过程常量传播（利用精简后的签名）
4. -inline       → 内联（更少的参数=更容易内联）
```

## 注意事项

1. **ABI 兼容性**: 外部可见函数的参数删除要谨慎
2. **间接调用**: 通过函数指针调用的函数不能随意改签名
3. **变长参数**: 带 `...` 的函数有特殊的参数删除规则
4. **调试信息**: 删除参数可能影响调试体验

## 手动触发

```bash
# 基本用法
opt -deadargelim input.ll -S -o output.ll

# 配合其他 Pass
opt -mem2reg -deadargelim -instcombine input.ll -S -o output.ll

# 查看统计信息
opt -stats -deadargelim input.ll -S -o /dev/null
```
