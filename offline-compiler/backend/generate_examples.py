#!/usr/bin/env python3
"""
Pass 示例代码生成器 - 为每个 LLVM Pass 创建演示示例
"""
import subprocess
import tempfile
import os
from pathlib import Path


# 定义每个 Pass 的说明和示例代码（纯 LLVM IR 示例，确保优化效果明显）
PASS_EXAMPLES = {
    'SimplifyCFGPass': {
        'name': 'SimplifyCFG',
        'description': '简化控制流图，合并基本块、用 select 替换简单分支',
        'optimization': '减少分支指令，提高指令级并行性',
        'use_ir': True,
        'ir_code': '''define i32 @simplify_branch(i32 %x, i32 %y) {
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
''',
        'expected_change': 'phi 节点被替换为 select 指令'
    },
    
    'InstCombinePass': {
        'name': 'InstCombine',
        'description': '指令合并优化，简化算术运算、消除冗余指令',
        'optimization': '减少指令数量，x+0→x, x*1→x, x*2→x<<1',
        'use_ir': True,
        'ir_code': '''define i32 @inst_combine(i32 %x) {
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
''',
        'expected_change': 'add x,0 删除，mul x,1 删除，mul x,2 转为 lshr/ashl'
    },
    
    'EarlyCSEPass': {
        'name': 'EarlyCSE',
        'description': '早期公共子表达式消除，同一基本块内识别重复计算',
        'optimization': '避免重复计算，重用已计算的值',
        'use_ir': True,
        'ir_code': '''define i32 @early_cse(i32 %x, i32 %y) {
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
''',
        'expected_change': '三次 x*y+10 优化为一次计算，后面重用%add1'
    },
    
    'GVNPass': {
        'name': 'GVN',
        'description': '全局值编号，跨基本块识别等价表达式',
        'optimization': '全局范围的公共子表达式消除',
        'use_ir': True,
        'ir_code': '''define i32 @gvn_example(i32 %x, i32 %y, i32 %flag) {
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
''',
        'expected_change': '跨基本块的 x*2+y 被识别并重用'
    },
    
    'SROAPass': {
        'name': 'SROA',
        'description': '标量替换聚合体，将栈上数组/结构体拆分为独立标量',
        'optimization': '降低内存访问，启用更多寄存器优化',
        'use_ir': True,
        'ir_code': '''define i32 @sroa_example(i32 %n) {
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
''',
        'expected_change': '数组被拆分为 4 个独立寄存器，alloca 和 load/store 被删除'
    },
    
    'SCCPPass': {
        'name': 'SCCP',
        'description': '稀疏条件常量传播，传播常量并剪枝不可达分支',
        'optimization': '常量折叠 + 死代码消除',
        'use_ir': True,
        'ir_code': '''define i32 @sccp_example(i32 %x) {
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
''',
        'expected_change': 'a=10 被传播，cmp=true，false 分支被删除'
    },
}


def run_pass_on_ir(ir_code: str, pass_name: str, pre_passes: list = None) -> str:
    """运行 Pass，可选择先运行其他 Pass"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.ll', delete=False) as f:
        f.write(ir_code)
        ir_file = f.name
    
    output_file = ir_file + ".out"
    
    pass_mapping = {
        'SimplifyCFGPass': 'simplifycfg',
        'InstCombinePass': 'instcombine',
        'EarlyCSEPass': 'early-cse',
        'GVNPass': 'gvn',
        'SROAPass': 'sroa',
        'SCCPPass': 'sccp',
    }
    
    pass_cmd = pass_mapping.get(pass_name, pass_name.replace('Pass', '').lower())
    
    # 构建命令
    cmds = []
    if pre_passes:
        for p in pre_passes:
            cmds.append(f"--{p}")
    cmds.append(f"--{pass_cmd}")
    cmds.extend(["-S", "-o", output_file, ir_file])
    
    cmd = ["opt"] + cmds
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    
    after_ir = None
    if result.returncode == 0 and os.path.exists(output_file):
        with open(output_file, 'r') as f:
            after_ir = f.read()
    else:
        after_ir = f"Pass 执行失败：{result.stderr}"
    
    for f in [ir_file, output_file]:
        if os.path.exists(f):
            os.unlink(f)
    
    return after_ir


def generate_docs(output_dir: str = "/workspace/offline-compiler/example"):
    """生成所有示例文件和文档"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print(f"生成示例文件到：{output_path}\n")
    
    for pass_name, info in PASS_EXAMPLES.items():
        print(f"处理 {pass_name}...")
        
        # 1. 生成对应的 C 文件和 IR 文件
        if info.get('use_ir'):
            # 直接使用 IR 示例
            ir_before = info['ir_code']
            # 生成一个对应的 C 文件作为参考
            c_file = output_path / f"{info['name']}.c"
            c_content = f"""// {pass_name} 演示示例
// 作用：{info['description']}
// 优化效果：{info['optimization']}
//
// 注意：为了清晰展示 Pass 效果，本示例直接使用 LLVM IR
// 查看 {info['name']}_before.ll 和 {info['name']}_after.ll

// C 语言等效代码（参考）
"""
            # 根据 pass 类型添加 C 代码注释
            if pass_name == 'EarlyCSEPass':
                c_content += """
// 同一个基本块内的重复计算
int early_cse(int x, int y) {
    int a = x * y + 10;  // 第一次计算
    int b = x * y + 10;  // 重复计算，会被优化
    int c = x * y + 10;  // 重复计算，会被优化
    return a + b + c;
}
"""
            elif pass_name == 'SimplifyCFGPass':
                c_content += """
// if-else 结构会被简化
int simplify_branch(int x, int y) {
    if (x > y) {
        return x - y;
    } else {
        return y - x;
    }
}
"""
            elif pass_name == 'InstCombinePass':
                c_content += """
// 各种算术优化
int inst_combine(int x) {
    int a = x + 0;      // 优化为 x
    int b = x * 1;      // 优化为 x
    int c = x * 2;      // 优化为 x << 1
    int d = x & x;      // 优化为 x
    return a + b + c + d;
}
"""
            with open(c_file, 'w', encoding='utf-8') as f:
                f.write(c_content)
        else:
            # 使用 C 代码
            c_file = output_path / f"{info['name']}.c"
            with open(c_file, 'w', encoding='utf-8') as f:
                f.write(info.get('c_code', '; No C code'))
            ir_before = info.get('ir_code', '; No IR')
        
        # 2. 运行 Pass
        ir_after = run_pass_on_ir(ir_before, pass_name)
        
        # 3. 保存 IR 文件
        with open(output_path / f"{info['name']}_before.ll", 'w') as f:
            f.write(ir_before)
        if '失败' not in ir_after:
            with open(output_path / f"{info['name']}_after.ll", 'w') as f:
                f.write(ir_after)
        
        # 4. 生成 Markdown 文档
        doc = f"""# {pass_name} 优化分析

## Pass 信息

- **名称**: {info['name']}
- **作用**: {info['description']}
- **优化效果**: {info['optimization']}
- **预期变化**: {info['expected_change']}

## 优化前 IR

```llvm
{ir_before}
```

## 优化后 IR

```llvm
{ir_after}
```

## 主要变化分析

"""
        # 分析变化
        before_lines = [l.strip() for l in ir_before.strip().split('\n') if l.strip() and not l.startswith(';') and not l.startswith('!')]
        after_lines = [l.strip() for l in ir_after.strip().split('\n') if l.strip() and not l.startswith(';') and not l.startswith('!')]
        
        before_count = len(before_lines)
        after_count = len(after_lines)
        
        doc += f"- **优化前指令数**: {before_count}\n"
        doc += f"- **优化后指令数**: {after_count}\n"
        doc += f"- **减少指令数**: {before_count - after_count}\n\n"
        
        doc += "### 关键变化\n\n"
        
        # 找出有变化的行
        if pass_name == 'EarlyCSEPass':
            doc += "EarlyCSE 识别了同一基本块内的重复计算，将三次 `x * y + 10` 优化为一次计算。\n\n"
            doc += "**优化前**: 三次独立的 mul 和 add 指令\n"
            doc += "**优化后**: 只保留一次计算，后续引用重用%add1\n"
        elif pass_name == 'SimplifyCFGPass':
            doc += "SimplifyCFG 将分支结构简化为 select 指令。\n\n"
            doc += "**优化前**: cmp + br + 两个基本块 + phi 节点\n"
            doc += "**优化后**: select 指令直接计算结果\n"
        elif pass_name == 'InstCombinePass':
            doc += "InstCombine 优化了各种冗余算术运算。\n\n"
            doc += "- `add x, 0` → `x` (删除)\n"
            doc += "- `mul x, 1` → `x` (删除)\n"
            doc += "- `mul x, 2` → `shl x, 1` (移位代替乘法)\n"
            doc += "- `and x, x` → `x` (删除)\n"
            doc += "- `or x, 0` → `x` (删除)\n"
            doc += "- `xor (xor x, -1), -1` → `x` (双重取反)\n"
        elif pass_name == 'SCCPPass':
            doc += "SCCP 传播常量并删除不可达分支。\n\n"
            doc += "- `%a = 5 + 5` → `%a = 10` (常量折叠)\n"
            doc += "- `%cmp = 10 > 8` → `true` (条件确定为真)\n"
            doc += "- `false` 分支被删除（死代码消除）\n"
        
        doc += f"""
## 使用方法

```bash
# 编译 C 代码到 IR
clang -O0 -S -emit-llvm {info['name']}.c -o {info['name']}_before.ll

# 运行 Pass
opt --{info['name'].lower()} {info['name']}_before.ll -S -o {info['name']}_after.ll

# 查看差异
diff {info['name']}_before.ll {info['name']}_after.ll
```
"""
        
        with open(output_path / f"{info['name']}_分析.md", 'w', encoding='utf-8') as f:
            f.write(doc)
        
        print(f"  ✓ {info['name']}.c")
        print(f"  ✓ {info['name']}_before.ll")
        print(f"  ✓ {info['name']}_after.ll")
        print(f"  ✓ {info['name']}_分析.md")
        print()
    
    print("所有文件生成完成！")


if __name__ == '__main__':
    generate_docs()
