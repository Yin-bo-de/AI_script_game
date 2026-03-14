#!/bin/bash

# 定义端口号
PORT=8000

echo "查找占用端口 $PORT 的进程..."

# 使用 lsof 命令查找占用指定端口的进程，并提取 PID
PID=$(lsof -t -i:$PORT)

if [ -z "$PID" ]; then
    echo "没有找到占用端口 $PORT 的进程"
    exit 0
fi

echo "找到占用端口 $PORT 的进程，PID: $PID"

# 终止进程
echo "正在终止进程 $PID..."
kill $PID

# 检查进程是否成功终止
sleep 1
CHECK_PID=$(lsof -t -i:$PORT)

if [ -z "$CHECK_PID" ]; then
    echo "进程 $PID 已成功终止"
else
    echo "进程 $PID 终止失败，尝试强制终止..."
    kill -9 $PID
    sleep 1
    CHECK_PID=$(lsof -t -i:$PORT)
    if [ -z "$CHECK_PID" ]; then
        echo "进程 $PID 已强制终止"
    else
        echo "无法终止进程 $PID"
        exit 1
    fi
fi
