#!/data/data/com.termux/files/usr/bin/bash
cd ~/lab-rede || exit 1
INTERVALO=${1:-0}
MAX_LOG_BYTES=524288
HAS_WL=false
command -v termux-wake-lock >/dev/null 2>&1 && termux-wake-lock >/dev/null 2>&1 && HAS_WL=true
cleanup() { [ "$HAS_WL" = true ] && termux-wake-unlock >/dev/null 2>&1 || true; }
trap cleanup EXIT INT TERM
rotacionar_log() {
  [ -f ciclo_rede.log ] || return 0
  sz=$(wc -c < ciclo_rede.log 2>/dev/null || echo 0)
  if [ "$sz" -ge "$MAX_LOG_BYTES" ]; then
    mv ciclo_rede.log ciclo_rede.log.1
    echo "[LOG] ciclo_rede.log rotacionado (${sz} bytes)" > ciclo_rede.log
  fi
}
run_step() { "$@"; rc=$?; echo "[STATUS] $1=$rc" >> ciclo_rede.log; return $rc; }
resumo_alertas() {
  python3 -c 'import json; d=json.load(open("relatorio_consolidado.json",encoding="utf-8")).get("resumo",{}); a=d.get("alertas",[]); print(f"[RESUMO] total_alertas={d.get(\"total_alertas\",0)} lat={d.get(\"latencia_media_ms\")}ms perda={d.get(\"perda_pct_media\")}% " + ("| " + " ; ".join(a) if a else ""))' 2>/dev/null || true
}
while true; do
  rotacionar_log
  echo "=== $(date -u +%Y-%m-%dT%H:%M:%SZ) ===" >> ciclo_rede.log
  run_step python3 scanner_wifi_lab.py >> ciclo_rede.log 2>&1 || true
  run_step python3 diagnostico_lan.py --pings 2 >> ciclo_rede.log 2>&1 || true
  run_step python3 relatorio_consolidado.py >> ciclo_rede.log 2>&1 || true
  resumo_alertas >> ciclo_rede.log 2>&1
  [ "$INTERVALO" -le 0 ] 2>/dev/null && break
  sleep "$INTERVALO"
done
