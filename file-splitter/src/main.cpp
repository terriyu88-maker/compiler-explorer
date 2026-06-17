/**
 * 文本文件分割工具
 * File Splitter Tool
 * 
 * 功能：根据行号范围提取文本文件内容
 * 编译：Windows + MinGW / MSVC
 */

#include <iostream>
#include <fstream>
#include <string>
#include <cstdlib>
#include <cstring>

#ifdef _WIN32
    #include <io.h>
    #include <windows.h>
#else
    #include <unistd.h>
#endif

using namespace std;

// 版本信息
const string VERSION = "1.0.0";

/**
 * 打印使用说明
 */
void printUsage(const char* programName) {
    cout << "========================================" << endl;
    cout << "     文本文件分割工具 v" << VERSION << endl;
    cout << "========================================" << endl;
    cout << endl;
    cout << "用法：" << programName << " <输入文件> <起始行号> <结束行号> <输出文件>" << endl;
    cout << endl;
    cout << "参数说明:" << endl;
    cout << "  输入文件    - 要分割的源文件路径" << endl;
    cout << "  起始行号    - 提取的起始行号（从 1 开始，包含该行）" << endl;
    cout << "  结束行号    - 提取的结束行号（从 1 开始，包含该行）" << endl;
    cout << "  输出文件    - 保存提取内容的文件路径" << endl;
    cout << endl;
    cout << "示例:" << endl;
    cout << "  " << programName << " input.txt 10 20 output.txt" << endl;
    cout << "  提取 input.txt 的第 10 行到第 20 行，保存到 output.txt" << endl;
    cout << endl;
    cout << "选项:" << endl;
    cout << "  -h, --help    显示帮助信息" << endl;
    cout << "  -v, --version 显示版本信息" << endl;
    cout << "========================================" << endl;
}

/**
 * 打印版本信息
 */
void printVersion() {
    cout << "文本文件分割工具 v" << VERSION << endl;
    cout << "编译时间：" << __DATE__ << " " << __TIME__ << endl;
#ifdef _WIN32
    cout << "平台：Windows" << endl;
#else
    cout << "平台：Linux/Mac" << endl;
#endif
}

/**
 * 检查文件是否存在
 */
bool fileExists(const string& filename) {
    ifstream f(filename.c_str());
    return f.good();
}

/**
 * 获取文件大小（字节数）
 */
long getFileSize(const string& filename) {
    ifstream f(filename.c_str(), ios::binary | ios::ate);
    if (!f.is_open()) return 0;
    return f.tellg();
}

/**
 * 主函数
 */
int main(int argc, char* argv[]) {
    // 检查特殊参数
    if (argc == 2) {
        string arg = argv[1];
        if (arg == "-h" || arg == "--help") {
            printUsage(argv[0]);
            return 0;
        }
        if (arg == "-v" || arg == "--version") {
            printVersion();
            return 0;
        }
    }

    // 检查参数数量
    if (argc != 5) {
        printUsage(argv[0]);
        return 1;
    }

    // 解析参数
    string inputFile = argv[1];
    int startLine = atoi(argv[2]);
    int endLine = atoi(argv[3]);
    string outputFile = argv[4];

    // 参数验证
    if (startLine < 1 || endLine < 1) {
        cerr << "错误：行号必须 >= 1" << endl;
        return 1;
    }

    if (startLine > endLine) {
        cerr << "错误：起始行号不能大于结束行号" << endl;
        return 1;
    }

    // 检查输入文件
    if (!fileExists(inputFile)) {
        cerr << "错误：输入文件不存在 \"" << inputFile << "\"" << endl;
        return 1;
    }

    // 获取文件大小
    long fileSize = getFileSize(inputFile);
    const char* units[] = {"B", "KB", "MB", "GB"};
    int unitIndex = 0;
    double size = fileSize;
    while (size >= 1024 && unitIndex < 3) {
        size /= 1024;
        unitIndex++;
    }

    cout << "========================================" << endl;
    cout << "     文本文件分割工具" << endl;
    cout << "========================================" << endl;
    cout << endl;
    cout << "输入文件：" << inputFile;
    if (fileSize > 0) {
        cout << " (" << size << " " << units[unitIndex] << ")";
    }
    cout << endl;
    cout << "输出文件：" << outputFile << endl;
    cout << "提取行号：" << startLine << " - " << endLine;
    cout << " (共 " << (endLine - startLine + 1) << " 行)" << endl;
    cout << endl;
    cout << "正在处理..." << endl;

    // 打开输入文件
    ifstream inFile(inputFile.c_str(), ios::in);
    if (!inFile.is_open()) {
        cerr << "错误：无法打开输入文件 \"" << inputFile << "\"" << endl;
        return 1;
    }

    // 打开输出文件
    ofstream outFile(outputFile.c_str(), ios::out);
    if (!outFile.is_open()) {
        cerr << "错误：无法创建输出文件 \"" << outputFile << "\"" << endl;
        inFile.close();
        return 1;
    }

    string line;
    int currentLine = 0;
    int extractedCount = 0;
    int skippedCount = 0;

    // 逐行读取文件
    while (getline(inFile, line)) {
        currentLine++;

        // 如果超过结束行号，提前退出
        if (currentLine > endLine) {
            break;
        }

        // 在行号范围内，写入输出文件
        if (currentLine >= startLine) {
            outFile << line << endl;
            extractedCount++;
        } else {
            skippedCount++;
        }
    }

    // 关闭文件
    inFile.close();
    outFile.close();

    // 输出结果
    cout << endl;
    cout << "========================================" << endl;
    cout << "     处理完成！" << endl;
    cout << "========================================" << endl;
    cout << endl;

    if (extractedCount == 0) {
        cout << "警告：指定行号范围超出文件大小" << endl;
        cout << "文件总行数：" << currentLine << endl;
        cout << "请求行号：" << startLine << " - " << endLine << endl;
        return 1;
    }

    if (extractedCount < (endLine - startLine + 1)) {
        cout << "注意：文件行数不足，已提取到文件末尾" << endl;
    }

    cout << "提取行数：" << extractedCount << endl;
    cout << "跳过行数：" << skippedCount << endl;
    cout << "文件总行数：" << currentLine << endl;
    cout << "输出文件：" << outputFile << endl;
    cout << endl;

    return 0;
}
