// SimplifyCFGPass 演示示例 - C 语言参考
// 
// ⚠️ 重要提示：clang -O0 生成的 IR 中 SimplifyCFG 优化效果不明显！
//
// 原因：
// 1. clang -O0 为每个变量生成 alloca，每个分支独立 store
// 2. 即使两个分支做相同的事，也会生成独立的指令序列
// 3. SimplifyCFG 无法合并非语义等价的块
//
// ✅ 推荐：使用 simplifycfg_before.ll（纯 IR 示例）
//    该示例包含 unreachable 基本块，优化效果非常明显
//    基本块数量：5 → 1
//
// 本文件仅作为 C 语言语义参考

// 示例 1：if-else 对称结构
// 理想情况：简化为 select 指令
// 实际-O0：生成两个独立分支
int simplify_branch(int x, int y) {
    if (x > y) {
        return x - y;
    } else {
        return y - x;
    }
}

// 示例 2：多个分支返回相同值
// 理想情况：合并 case 0/1/2
// 实际-O0：每个 case 独立 store 和 branch
int simplify_switch(int x) {
    switch(x) {
        case 0: return 100;
        case 1: return 100;  // 与 case 0 相同
        case 2: return 100;  // 与 case 0 相同
        default: return 0;
    }
}

// 示例 3：空基本块
// 理想情况：删除空块
// 实际-O0：生成带 frame 的空块
int empty_block(int x) {
    if (x > 0) {
        // 空分支 - 什么都不做
    }
    return x + 1;
}

// 示例 4：不可达代码（最接近纯 IR 效果的 C 代码）
// 编译器可能检测到某些条件永远为假
int unreachable_code(int x) {
    if (x >= 0) {
        return 1;
    }
    // x < 0 的分支理论上不可达（如果调用者保证 x>=0）
    // 但 C 编译器通常不会删除
    return 2;
    
    // 下面的代码绝对不可达
    return 999;
}
