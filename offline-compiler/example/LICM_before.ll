; LICM Pass 优化前
; 纯 SSA 形式，适合循环不变代码移动
; 特点：循环内有不变计算 (%scale = mul 10, 2)

define i32 @licm_example(i32 %n) {
entry:
  br label %loop

loop:
  %i = phi i32 [ 0, %entry ], [ %i.next, %body ]
  %sum = phi i32 [ 0, %entry ], [ %add, %body ]
  %cond = icmp slt i32 %i, %n
  br i1 %cond, label %body, label %exit

body:
  %scale = mul i32 10, 2     ; 循环不变！可提升到循环外
  %add = add i32 %sum, %scale
  %i.next = add i32 %i, 1
  br label %loop

exit:
  ret i32 %sum
}
