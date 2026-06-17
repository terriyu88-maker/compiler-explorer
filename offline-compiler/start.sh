#!/bin/bash
# 启动脚本 - 自动恢复服务
BACKEND_DIR="/workspace/offline-compiler/backend"
PID_FILE="/tmp/offline-compiler.pid"
LOG_FILE="/tmp/offline-compiler.log"

start_server() {
    cd "$BACKEND_DIR"
    echo "Starting offline-compiler..." >> "$LOG_FILE"
    nohup python3 main.py >> "$LOG_FILE" 2>&1 &
    echo $! > "$PID_FILE"
    echo "Server started with PID $!"
}

check_server() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if kill -0 "$PID" 2>/dev/null; then
            return 0  # 运行中
        fi
    fi
    return 1  # 未运行
}

# 如果未运行则启动
if ! check_server; then
    start_server
    sleep 2
    if check_server; then
        echo "✅ Server is running"
    else
        echo "❌ Failed to start"
        exit 1
    fi
else
    echo "Server already running"
fi

# 监控循环 - 每 30 秒检查一次，如果崩溃则自动重启
while true; do
    if ! check_server; then
        echo "[$(date)] Server crashed, restarting..." >> "$LOG_FILE"
        start_server
    fi
    sleep 30
done
