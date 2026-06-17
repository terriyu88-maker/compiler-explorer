define i32 @inst_combine(i32 %x) {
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
