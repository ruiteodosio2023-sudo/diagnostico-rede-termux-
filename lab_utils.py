import json
import os
import subprocess
from datetime import datetime, timezone

HIST_FILE = "historico_lab.jsonl"


def agora_iso():
    return datetime.now(timezone.utc).isoformat()


def rodar_cmd(cmd, timeout=15):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except FileNotFoundError:
        return 127, "", f"Comando não encontrado: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, "", f"Tempo esgotado ao executar: {' '.join(cmd)}"
    except Exception as e:
        return 1, "", str(e)


def carregar_ultimo_registro(tipo):
    if not os.path.exists(HIST_FILE):
        return None
    ultimo = None
    try:
        with open(HIST_FILE, "r", encoding="utf-8") as f:
            for linha in f:
                linha = linha.strip()
                if not linha:
                    continue
                item = json.loads(linha)
                if item.get("tipo") == tipo:
                    ultimo = item
    except Exception:
        return None
    return ultimo


def salvar_registro(tipo, dados):
    anterior = carregar_ultimo_registro(tipo)
    registro = {
        "timestamp": agora_iso(),
        "tipo": tipo,
        "dados": dados,
        "comparacao": comparar_execucoes(tipo, anterior["dados"] if anterior else None, dados),
    }
    with open(HIST_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    return registro


def comparar_execucoes(tipo, anterior, atual):
    if not anterior:
        return {"primeira_execucao": True, "alertas": []}
    alertas = []
    if tipo == "lan":
        gw_ant = anterior.get("gateway")
        gw_atu = atual.get("gateway")
        if gw_ant and gw_atu and gw_ant != gw_atu:
            alertas.append(f"Gateway mudou de {gw_ant} para {gw_atu}")
        hosts_ant = set(anterior.get("hosts_ativos", []))
        hosts_atu = set(atual.get("hosts_ativos", []))
        novos = sorted(hosts_atu - hosts_ant)
        sumiram = sorted(hosts_ant - hosts_atu)
        if novos:
            alertas.append(f"Novos hosts na LAN: {', '.join(novos)}")
        if sumiram:
            alertas.append(f"Hosts ausentes em relação à leitura anterior: {', '.join(sumiram)}")
    elif tipo == "wifi":
        sinal_ant = anterior.get("intensidade_sinal")
        sinal_atu = atual.get("intensidade_sinal")
        if sinal_ant is not None and sinal_atu is not None:
            diff = sinal_atu - sinal_ant
            if abs(diff) >= 10:
                alertas.append(f"Variação de sinal Wi-Fi: {sinal_ant} -> {sinal_atu} ({diff:+d})")
    return {"primeira_execucao": False, "alertas": alertas}
