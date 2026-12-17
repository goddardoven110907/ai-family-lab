#!/usr/bin/env bash
set -u
# usage: run_window.sh LABEL EPS TARGET_WHEN CUTOFF_MIN REPORT_NAME LOG_NAME
LABEL="$1"; EPS="$2"; TARGET_WHEN="$3"; CUTOFF="$4"; REPORT_NAME="$5"; LOG_NAME="$6"
MVP='C:/Users/黎昊/.pi/telegram/workspace/ai-family-lab/mvp'
ANIM="$MVP/v06/anim"
LOG="$ANIM/logs/$LOG_NAME"
REPORT="$ANIM/logs/$REPORT_NAME"
mkdir -p "$ANIM/logs"
say(){ echo "[$(date '+%F %T')] $*" | tee -a "$LOG"; }
say "$LABEL script ready; waiting for $TARGET_WHEN"
TARGET=$(date -d "$TARGET_WHEN" +%s)
NOW=$(date +%s)
if [ "$TARGET" -gt "$NOW" ]; then sleep $((TARGET - NOW)); fi
PAUSE_AT=$(date '+%F %T')
say "PAUSE_8081_AT=$PAUSE_AT"
printf '%s render window started %s
' "$LABEL" "$PAUSE_AT" > 'D:/Hermes/logs/service_watchdog.pause'
wsl -d Ubuntu -- bash -lc "pkill -9 -f '[s]erve.server' || true; pkill -9 -f '[s]trata' || true" 2>&1 | tee -a "$LOG"
sleep 4
HTTP=$(curl --noproxy '*' -s -m 2 -o /dev/null -w '%{http_code}' http://127.0.0.1:8081/health || true)
GPU=$(wsl -d Ubuntu -- nvidia-smi --query-gpu=memory.used --format=csv,noheader 2>/dev/null | tr -d '\r' || true)
say "8081_http_after_stop=$HTTP GPU=$GPU"

cd "$MVP" || exit 1
D:/Python311/python.exe v06/anim/render_batch.py --eps "$EPS" --cutoff-min "$CUTOFF" --out-dir D:/AI/tela/out --log-dir "$ANIM/logs" --report "$ANIM/logs/$REPORT_NAME.render.json" 2>&1 | tee -a "$LOG"
RRC=${PIPESTATUS[0]}
END_AT=$(date '+%F %T')
say "RENDER_DONE rc=$RRC at $END_AT; restoring 8081 now"
rm -f 'D:/Hermes/logs/service_watchdog.pause'
wsl -d Ubuntu -- bash /mnt/d/MyModels/.dsh/tmp/start_qwen4.sh 2>&1 | tee -a "$LOG"
VERIFIED=0
for i in $(seq 1 48); do
  H=$(curl --noproxy '*' -s -m 2 -o /dev/null -w '%{http_code}' http://127.0.0.1:8081/health || true)
  M=$(curl --noproxy '*' -s -m 3 http://127.0.0.1:8081/v1/models 2>/dev/null | grep -o 'qwen4-35b-a3b-ud-iq4_xs' | head -1 || true)
  if [ "$H" = "200" ] && [ -n "$M" ]; then VERIFIED=1; break; fi
  sleep 2
done
RESTORED_AT=$(date '+%F %T')
GPU2=$(wsl -d Ubuntu -- nvidia-smi --query-gpu=memory.used --format=csv,noheader 2>/dev/null | tr -d '\r' || true)
{
  echo "$LABEL RESULT eps=$EPS start_stop=$PAUSE_AT render_end=$END_AT render_rc=$RRC restored_at=$RESTORED_AT verified=$VERIFIED http=$H model=$M gpu=$GPU2"
  echo "render report: $ANIM/logs/$REPORT_NAME.render.json"
} | tee -a "$LOG" | tee "$REPORT"
exit 0
