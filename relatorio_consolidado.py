import argparse, csv, json, os
from lab_utils import agora_iso

def ler_json(p):
    if not os.path.exists(p): return None
    try:
        with open(p, "r", encoding="utf-8") as f: return json.load(f)
    except Exception: return None

def escrever_csv(caminho, cabecalho, linha, anexar=False):
    existe = os.path.exists(caminho) and os.path.getsize(caminho) > 0
    modo = "a" if anexar else "w"
    with open(caminho, modo, newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        if not anexar or not existe:
            wr.writerow(cabecalho)
        wr.writerow(linha)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wifi", default="relatorio_wifi.json")
    ap.add_argument("--lan", default="relatorio_lan.json")
    ap.add_argument("--saida-json", default="relatorio_consolidado.json")
    ap.add_argument("--saida-csv", default="relatorio_consolidado.csv")
    ap.add_argument("--historico-csv", default="historico_rede.csv")
    args = ap.parse_args()
    w, l = ler_json(args.wifi), ler_json(args.lan)
    alertas = []
    for blk in (w, l):
        if isinstance(blk, dict): alertas.extend(blk.get("comparacao", {}).get("alertas", []))
    ld, wd = (l or {}).get("dados", {}), (w or {}).get("dados", {})
    cons = {"gerado_em": agora_iso(), "resumo": {"wifi_disponivel": w is not None, "lan_disponivel": l is not None, "latencia_media_ms": ld.get("latencia_media_ms"), "perda_pct_media": ld.get("perda_pct_media"), "total_alertas": len(alertas), "alertas": alertas}, "wifi": w, "lan": l}
    with open(args.saida_json, "w", encoding="utf-8") as f: json.dump(cons, f, indent=2, ensure_ascii=False)
    cab = ["gerado_em", "gateway", "qtd_hosts_lan", "latencia_media_ms", "perda_pct_media", "total_redes_wifi", "total_alertas", "alertas"]
    row = [cons["gerado_em"], ld.get("gateway", ""), len(ld.get("hosts_ativos", [])), ld.get("latencia_media_ms", ""), ld.get("perda_pct_media", ""), wd.get("total_redes", 0), len(alertas), " | ".join(alertas)]
    escrever_csv(args.saida_csv, cab, row, anexar=False)
    escrever_csv(args.historico_csv, cab, row, anexar=True)
    print(f"[OK] Consolidado gerado alertas={len(alertas)}")

if __name__ == "__main__": main()
