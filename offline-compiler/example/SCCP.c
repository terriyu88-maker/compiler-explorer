// SCCPPass 演示示例
// 作用：稀疏条件常量传播，传播常量并剪枝不可达分支
// 优化效果：常量折叠 + 死代码消除
//
// 注意：为了清晰展示 Pass 效果，本示例直接使用 LLVM IR
// 查看 SCCP_before.ll 和 SCCP_after.ll

// C 语言等效代码（参考）
