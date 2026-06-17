cmake_minimum_required(VERSION 3.10)
project(FileSplitter VERSION 1.0.0 LANGUAGES CXX)

# C++ 标准
set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# 输出目录
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin)

# 主程序
add_executable(split_file src/main.cpp)

# Windows 特定设置
if(WIN32)
    # 使用静态链接，避免依赖 DLL
    set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} -static-libgcc -static-libstdc++")
    
    # 添加版本信息
    target_compile_definitions(split_file PRIVATE _CRT_SECURE_NO_WARNINGS)
endif()

# 安装规则
install(TARGETS split_file DESTINATION bin)
