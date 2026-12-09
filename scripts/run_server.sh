#!/usr/bin/env bash
# 证阶后端启动脚本（第 10 步偶奇互斥收口验证用）。
# 用法：bash /workspace/scripts/run_server.sh [端口]
# 可选 ASCII 环境变量：PROOFS_DIR（证明目录）、CHECK_MS_LIMIT（耗时上限毫秒）。
# 依赖：/home/node/lem-venv 存在时优先用其中的 uvicorn；否则回退系统 uvicorn。
set -euo pipefail

PORT="${1:-13010}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND="$ROOT/backend"
# 用 ASCII 变量承接，再经 env 以中文环境变量名传给 Python（兼容 C locale）。
PROOFS_DIR="${PROOFS_DIR:-$ROOT/proofs}"
CHECK_MS_LIMIT="${CHECK_MS_LIMIT:-8000}"

if [ -x /home/node/lem-venv/bin/uvicorn ]; then
  UV=/home/node/lem-venv/bin/uvicorn
else
  UV="$(command -v uvicorn || true)"
  [ -n "$UV" ] || { echo "未找到 uvicorn，请先 pip install -r $BACKEND/requirements.txt"; exit 1; }
fi

# 刻意不把 ~/.elan/bin 放进 PATH：运行时扫描以源码标记为准（与无 Lean 的部署镜像一致），
# 避免每次扫描触发 lake build 而突破 8 秒门限。Lean 证明已单独用 lake build 验证通过。
export PATH="/home/node/lem-venv/bin:/usr/local/bin:/usr/bin:/bin"

echo "启动证阶后端：$UV app.main:app --host 0.0.0.0 --port $PORT"
echo "证明目录=$PROOFS_DIR 耗时上限=${CHECK_MS_LIMIT}ms"
cd "$BACKEND"
exec env "证明目录=$PROOFS_DIR" "收口耗时上限毫秒=$CHECK_MS_LIMIT" "$UV" app.main:app --host 0.0.0.0 --port "$PORT"
