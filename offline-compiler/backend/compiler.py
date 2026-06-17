"""
编译核心模块 - C/C++ 代码编译到 LLVM IR/机器码，Pass 管理
"""
import subprocess
import tempfile
import os
from typing import Optional


class CompilerService:
    """编译器服务"""
    
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp(prefix="compiler_")
        
    def compile_c_to_ir(self, source_code: str, optimize: bool = False) -> dict:
        """编译 C/C++ 代码到 LLVM IR"""
        try:
            source_file = tempfile.NamedTemporaryFile(
                mode='w', suffix='.c', delete=False, dir=self.temp_dir
            )
            source_file.write(source_code)
            source_file.close()
            
            # 关键：使用 -O0 生成未优化 IR，但要通过其他方式避免 optnone 属性
            # 使用 -Xclang -disable-O0-optnone 来阻止添加 "optnone" 属性
            # 这样 mem2reg 和其他 Pass 才能正常工作
            if optimize:
                cmd = ["clang", "-O2", "-S", "-emit-llvm", "-fno-omit-frame-pointer", "-o", "-", source_file.name]
            else:
                cmd = [
                    "clang",
                    "-O0",
                    "-Xclang", "-disable-O0-optnone",  # 阻止 optnone 属性
                    "-S", "-emit-llvm",
                    "-fno-omit-frame-pointer",
                    "-o", "-", source_file.name
                ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            os.unlink(source_file.name)
            
            if result.returncode == 0:
                return {"success": True, "output": result.stdout, "error": result.stderr}
            else:
                return {"success": False, "output": None, "error": result.stderr or result.stdout}
                
        except Exception as e:
            return {"success": False, "output": None, "error": str(e)}
    
    def compile_to_machine_code(self, source_code: str, optimize: bool = False) -> dict:
        """编译代码到机器码"""
        try:
            source_file = tempfile.NamedTemporaryFile(
                mode='w', suffix='.c', delete=False, dir=self.temp_dir
            )
            source_file.write(source_code)
            source_file.close()
            
            output_file = source_file.name + ".out"
            opt_flag = "-O2" if optimize else "-O0"
            
            cmd = ["clang", opt_flag, "-o", output_file, source_file.name]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            machine_code = None
            if result.returncode == 0 and os.path.exists(output_file):
                dump_result = subprocess.run(
                    ["objdump", "-d", output_file],
                    capture_output=True, text=True, timeout=30
                )
                machine_code = dump_result.stdout if dump_result.returncode == 0 else "二进制文件已生成"
                os.unlink(output_file)
            
            os.unlink(source_file.name)
            
            if result.returncode == 0:
                return {"success": True, "output": machine_code, "error": result.stderr}
            else:
                return {"success": False, "output": None, "error": result.stderr or result.stdout}
                
        except Exception as e:
            return {"success": False, "output": None, "error": str(e)}
    
    def list_compilation_passes(self, optimize_level: str) -> dict:
        """获取编译过程中实际执行的 LLVM Pass（保持顺序）"""
        try:
            test_ir = "define i32 @test(i32 %a, i32 %b) { %c = add i32 %a, %b ret i32 %c }"
            
            test_file = tempfile.NamedTemporaryFile(
                mode='w', suffix='.ll', delete=False, dir=self.temp_dir
            )
            test_file.write(test_ir)
            test_file.close()
            
            opt_map = {'O0': '-O0', 'O1': '-O1', 'O2': '-O2', 'O3': '-O3'}
            opt_flag = opt_map.get(optimize_level, '-O2')
            
            passes_result = subprocess.run(
                ["opt", opt_flag, "-debug-pass-manager", "-S", "-o", "/dev/null", test_file.name],
                capture_output=True, text=True, timeout=30
            )
            
            os.unlink(test_file.name)
            
            # 解析 Pass 列表，保持原有顺序
            passes = []
            seen = set()
            for line in passes_result.stderr.split('\n'):
                line = line.strip()
                if line.startswith('Running pass:') and ' on ' in line:
                    pass_part = line[len('Running pass:'):].strip()
                    pass_name = pass_part.split(' on ')[0].strip()
                    # 只保留 Function Pass，排除 Module/CGSCC 级别的 Pass
                    if pass_name and 'Pass' in pass_name and not pass_name.startswith('['):
                        # 去重但保持顺序
                        if pass_name not in seen:
                            passes.append(pass_name)
                            seen.add(pass_name)
            
            # 获取编译阶段
            c_test = "int test(int a, int b) { return a + b; }"
            c_file = tempfile.NamedTemporaryFile(
                mode='w', suffix='.c', delete=False, dir=self.temp_dir
            )
            c_file.write(c_test)
            c_file.close()
            
            phases_result = subprocess.run(
                ["clang", optimize_level, "-ccc-print-phases", c_file.name],
                capture_output=True, text=True, timeout=30
            )
            os.unlink(c_file.name)
            
            phases = []
            if phases_result.returncode == 0:
                for line in phases_result.stderr.strip().split('\n'):
                    if line.strip():
                        phases.append(line.strip())
            
            return {
                "passes": passes,
                "total": len(passes),
                "phases": phases,
                "optimize_level": optimize_level
            }
            
        except Exception as e:
            return {"passes": [], "total": 0, "phases": [], "error": str(e)}
    
    def run_pass_on_ir(self, ir_code: str, pass_name: str) -> dict:
        """在 LLVM IR 上运行指定的 Pass，返回执行前后的 IR"""
        
        try:
            ir_file = tempfile.NamedTemporaryFile(
                mode='w', suffix='.ll', delete=False, dir=self.temp_dir
            )
            ir_file.write(ir_code)
            ir_file.close()
            
            output_file = ir_file.name + ".out"
            after_ir = None
            error_msg = None
            
            # Pass 名称转换映射表
            pass_mapping = {
                'SimplifyCFGPass': 'simplifycfg',
                'InstCombinePass': 'instcombine',
                'EarlyCSEPass': 'early-cse',
                'GVNPass': 'gvn',
                'SROAPass': 'sroa',
                'SCCPPass': 'sccp',
            }
            
            pass_cmd = pass_mapping.get(pass_name, pass_name.replace('Pass', '').lower())
            
            # 重要：先用 opt 解析 IR，得到规范化的 before（去除元数据差异，统一格式）
            # 这样对比差异更清晰
            normalized_file = ir_file.name + ".normalized.ll"
            cmd_normalize = ["opt", "-S", "-o", normalized_file, ir_file.name]
            result_normalize = subprocess.run(cmd_normalize, capture_output=True, text=True, timeout=30)
            
            if result_normalize.returncode == 0 and os.path.exists(normalized_file):
                with open(normalized_file, 'r') as f:
                    before_ir = f.read()
            else:
                # 规范化失败，使用原始 IR
                before_ir = ir_code
                normalized_file = ir_file.name
            
            # 对于需要 mem2reg 的 Pass，在规范化基础上再运行 mem2reg
            need_mem2reg = pass_cmd in ['early-cse', 'gvn', 'sccp']
            
            if need_mem2reg:
                # 先运行 mem2reg，得到 SSA 形式的 IR 作为 before
                mem2reg_file = normalized_file + ".mem2reg.ll"
                cmd_mem2reg = ["opt", "-mem2reg", "-S", "-o", mem2reg_file, normalized_file]
                result_mem2reg = subprocess.run(cmd_mem2reg, capture_output=True, text=True, timeout=30)
                
                if result_mem2reg.returncode == 0 and os.path.exists(mem2reg_file):
                    with open(mem2reg_file, 'r') as f:
                        before_ir = f.read()
                    # 然后用 mem2reg 后的 IR 运行目标 Pass
                    pipe_cmd = f"cat {mem2reg_file} | opt --{pass_cmd} -S -o {output_file}"
                    result = subprocess.run(pipe_cmd, shell=True, capture_output=True, text=True, timeout=30)
                    os.unlink(mem2reg_file)
                else:
                    # mem2reg 失败，直接运行目标 Pass
                    cmd = ["opt", f"--{pass_cmd}", "-S", "-o", output_file, normalized_file]
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                os.unlink(normalized_file)
            else:
                # 直接运行 Pass
                cmd = ["opt", f"--{pass_cmd}", "-S", "-o", output_file, normalized_file]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                os.unlink(normalized_file)
            
            success = result.returncode == 0
            
            # 如果 New PM 格式失败，尝试 Legacy PM 格式
            if not success and 'Unknown command' in result.stderr:
                cmd = ["opt", f"-{pass_cmd}", "-S", "-o", output_file, ir_file.name]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                success = result.returncode == 0
            
            # 读取结果
            if success and os.path.exists(output_file):
                with open(output_file, 'r') as f:
                    after_ir = f.read()
                error_msg = None
            else:
                error_msg = result.stderr or result.stdout or '未知错误'
                after_ir = f"Pass 执行失败：{error_msg}"
            
            # 清理 IR：去除元数据行，让 Diff 聚焦于实际代码变化
            def clean_ir(ir_text: str) -> str:
                lines = ir_text.split('\n')
                cleaned = []
                for line in lines:
                    stripped = line.strip()
                    if stripped.startswith('; ModuleID'):
                        continue
                    if stripped.startswith('source_filename'):
                        continue
                    cleaned.append(line)
                return '\n'.join(cleaned)
            
            before_ir = clean_ir(before_ir)
            after_ir = clean_ir(after_ir)
            
            # 清理临时文件
            for f in [ir_file.name, output_file]:
                if os.path.exists(f):
                    os.unlink(f)
            
            # 返回 before_ir（可能已经过 mem2reg 转换）和 after_ir
            return {
                "success": success,
                "before": before_ir,
                "after": after_ir,
                "pass_name": pass_name,
                "error": error_msg
            }
            
        except Exception as e:
            return {
                "success": False, "before": None, "after": None,
                "pass_name": pass_name, "error": str(e)
            }
            
            # 先查表，没有则按规则转换
            if pass_name in pass_mapping:
                pass_cmd = pass_mapping[pass_name]
            else:
                # 移除 Pass 后缀，驼峰转小写
                pass_cmd = pass_name.replace('Pass', '').lower()
            
            # 重要：不使用 -O2，只运行选中的单个 Pass
            # 尝试 New PM 格式 (--passname)
            cmd = [
                "opt",
                f"--{pass_cmd}",
                "-S", "-o", output_file,
                ir_file.name
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            # 如果 New PM 失败，尝试 Legacy PM 格式 (-passname)
            if result.returncode != 0:
                cmd = [
                    "opt",
                    f"-{pass_cmd}",
                    "-S", "-o", output_file,
                    ir_file.name
                ]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            # 读取结果
            if result.returncode == 0 and os.path.exists(output_file):
                with open(output_file, 'r') as f:
                    after_ir = f.read()
            else:
                # 如果单个 Pass 失败，尝试 O2 优化作为备选
                cmd_fallback = ["opt", "-O2", "-S", "-o", output_file, ir_file.name]
                result_fallback = subprocess.run(cmd_fallback, capture_output=True, text=True, timeout=30)
                
                if result_fallback.returncode == 0 and os.path.exists(output_file):
                    with open(output_file, 'r') as f:
                        after_ir = f.read()
                else:
                    after_ir = f"Pass 执行失败：{result.stderr or result.stdout or '未知错误'}\n\n命令：{' '.join(cmd)}"
            
            # 清理
            for f in [ir_file.name, output_file]:
                if os.path.exists(f):
                    os.unlink(f)
            
            # 清理 IR：去除元数据行
            def clean_ir(ir_text: str) -> str:
                lines = ir_text.split('\n')
                cleaned = []
                for line in lines:
                    stripped = line.strip()
                    if stripped.startswith('; ModuleID'):
                        continue
                    if stripped.startswith('source_filename'):
                        continue
                    cleaned.append(line)
                return '\n'.join(cleaned)
            
            return {
                "success": success,
                "before": clean_ir(ir_code),
                "after": clean_ir(after_ir),
                "pass_name": pass_name,
                "error": error_msg
            }
            
        except Exception as e:
            return {
                "success": False, "before": None, "after": None,
                "pass_name": pass_name, "error": str(e)
            }
    
    def cleanup(self):
        """清理临时文件"""
        import shutil
        try:
            shutil.rmtree(self.temp_dir, ignore_errors=True)
        except Exception as e:
            print(f"Cleanup error: {e}")


compiler = CompilerService()


# DEBUG: Test mem2reg directly
def debug_mem2reg(ir_code):
    import tempfile, subprocess, os
    ir_file = tempfile.NamedTemporaryFile(mode='w', suffix='.ll', delete=False)
    ir_file.write(ir_code)
    ir_file.close()
    
    output_file = ir_file.name + ".out"
    pipe_cmd = f"cat {ir_file.name} | opt -mem2reg -S | opt --early-cse -S -o {output_file}"
    print(f"DEBUG pipe_cmd: {pipe_cmd}")
    result = subprocess.run(pipe_cmd, shell=True, capture_output=True, text=True, timeout=30)
    print(f"DEBUG returncode: {result.returncode}")
    print(f"DEBUG stderr: {result.stderr}")
    
    if os.path.exists(output_file):
        with open(output_file, 'r') as f:
            debug_output = f.read()
        print(f"DEBUG alloca count: {debug_output.count('alloca')}")
        os.unlink(output_file)
    
    os.unlink(ir_file.name)
    return result.returncode == 0
