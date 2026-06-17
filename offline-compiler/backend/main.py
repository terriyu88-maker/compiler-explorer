"""
FastAPI 主应用 - 提供 REST API 和静态文件
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List
import os
from compiler import compiler

app = FastAPI(
    title="离线编译器 API",
    description="C/C++ 代码编译到 LLVM IR/机器码，支持 Pass 管理和编译过程可视化",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 先定义 API 路由
class CompileToIRRequest(BaseModel):
    source_code: str
    optimize: bool = False


class CompileResponse(BaseModel):
    success: bool
    output: Optional[str] = None
    error: Optional[str] = None


class PassListRequest(BaseModel):
    optimize_level: str = "O2"


class PassListResponse(BaseModel):
    passes: List[str]
    total: int
    phases: List[str]
    optimize_level: str


class RunPassRequest(BaseModel):
    ir_code: str
    pass_name: str


class RunPassResponse(BaseModel):
    success: bool
    before: Optional[str] = None
    after: Optional[str] = None
    pass_name: str
    error: Optional[str] = None


@app.post("/api/compile/ir", response_model=CompileResponse)
async def compile_to_ir(request: CompileToIRRequest):
    """编译 C/C++ 代码到 LLVM IR"""
    result = compiler.compile_c_to_ir(request.source_code, request.optimize)
    return CompileResponse(**result)


@app.post("/api/compile/binary", response_model=CompileResponse)
async def compile_to_binary(request: CompileToIRRequest):
    """编译 C/C++ 代码到机器码"""
    result = compiler.compile_to_machine_code(request.source_code, request.optimize)
    return CompileResponse(**result)


@app.post("/api/compilation/passes", response_model=PassListResponse)
async def list_compilation_passes(request: PassListRequest):
    """获取编译过程中执行的所有 Pass"""
    result = compiler.list_compilation_passes(request.optimize_level)
    return PassListResponse(**result)


@app.post("/api/pass/run", response_model=RunPassResponse)
async def run_pass(request: RunPassRequest):
    """在 LLVM IR 上运行指定的 Pass"""
    result = compiler.run_pass_on_ir(
        ir_code=request.ir_code,
        pass_name=request.pass_name
    )
    return RunPassResponse(**result)


# 挂载静态文件目录（在 API 路由之后）
static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend', 'dist')
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")


@app.on_event("shutdown")
async def shutdown_event():
    compiler.cleanup()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
