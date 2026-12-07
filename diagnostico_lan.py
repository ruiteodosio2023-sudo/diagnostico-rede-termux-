import argparse, json, os, re
from lab_utils import agora_iso, rodar_cmd, salvar_registro

ESTADO_FILE = "estado_lan.json"

def obter_gateway():
    rc, out, _ = rodar_cmd(["ip", "route"], timeout=10)
    if rc == 0 and out:
        m = re.search(r"default via (\d+\.\d+\.\d+\.\d+)", out)
        if m: return m.group(1)
    return None

def testar_ping(alvo, count=2, timeout=2):
    rc, out, err = rodar_cmd(["ping", "-c", str(count), "-W", str(timeout), alvo], timeout=count*timeout+5)
    lat = perda = None
    if out:
        ml = re.search(r"(\d+)% packet loss", out)
        if ml: perda = int(ml.group(1))
        mr = re.search(r"=\s*[\d.]+/([\d.]+)/", out)
        if mr: lat = float(mr.group(1))
    return {"alvo": alvo, "alcancavel": rc==0, "perda_pct": perda, "latencia_media_ms": lat, "erro": err if rc!=0 else None}

def listar_vizinhos_arp():
    hosts = []
    for cmd in (["ip", "neigh"], ["arp", "-a"]):
        rc, out, _ = rodar_cmd(cmd, timeout=10)
        if rc == 0 and out:
            for ip in re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", out):
                if ip not in hosts and not ip.endswith((".0", ".255")): hosts.append(ip)
            break
    return hosts

def detectar_mudancas(gw_atual, hosts_atuais):
    alertas = []
    if not os.path.exists(ESTADO_FILE):
        with open(ESTADO_FILE, "w", encoding="utf-8") as f:
            json.dump({"gateway": gw_atual, "hosts_conhecidos": hosts_atuais}, f, indent=2)
        return alertas
    try:
        with open(ESTADO_FILE, "r", encoding="utf-8") as f: ant = json.load(f)
    except Exception: ant = {}
    gw_ant = ant.get("gateway")
    conhecidos = set(ant.get("hosts_conhecidos", []))
    if gw_atual and gw_ant and gw_atual != gw_ant:
        alertas.append(f"Gateway alterado: {gw_ant} -> {gw_atual}")
    novos = [h for h in hosts_atuais if h not in conhecidos]
    if novos:
        alertas.append(f"Novos hosts na LAN: {', '.join(novos)}")
    todos = sorted(conhecidos | set(hosts_atuais))
    with open(ESTADO_FILE, "w", encoding="utf-8") as f:
        json.dump({"gateway": gw_atual or gw_ant, "hosts_conhecidos": todos}, f, indent=2)
    return alertas

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alvo-externo", default="1.1.1.1")
    ap.add_argument("--pings", type=int, default=2)
    ap.add_argument("--latencia-limite", type=float, default=150.0)
    ap.add_argument("--saida", default="relatorio_lan.json")
    args = ap.parse_args()
    gw = obter_gateway()
    hosts = listar_vizinhos_arp()
    pings = ([testar_ping(gw, args.pings)] if gw else []) + [testar_ping(args.alvo_externo, args.pings)]
    lats = [p["latencia_media_ms"] for p in pings if isinstance(p.get("latencia_media_ms"), (int, float))]
    perdas = [p["perda_pct"] for p in pings if isinstance(p.get("perda_pct"), (int, float))]
    lat_med = round(sum(lats)/len(lats), 2) if lats else None
    perda_med = round(sum(perdas)/len(perdas), 1) if perdas else None
    dados = {"gateway": gw, "hosts_ativos": hosts, "latencia_media_ms": lat_med, "perda_pct_media": perda_med, "testes_ping": pings}
    reg = salvar_registro("lan", dados)
    alertas = list(reg["comparacao"].get("alertas", [])) + detectar_mudancas(gw, hosts)
    if lat_med is not None and lat_med > args.latencia_limite: alertas.append(f"Latencia media alta: {lat_med} ms")
    if perda_med is not None and perda_med > 0: alertas.append(f"Perda de pacotes: {perda_med}%")
    comp = dict(reg["comparacao"]); comp["alertas"] = alertas
    with open(args.saida, "w", encoding="utf-8") as f:
        json.dump({"gerado_em": agora_iso(), "dados": dados, "comparacao": comp}, f, indent=2, ensure_ascii=False)
    print(f"[OK] LAN gw={gw} hosts={len(hosts)} lat={lat_med}ms perda={perda_med}% alertas={len(alertas)}")

if __name__ == "__main__": main()
