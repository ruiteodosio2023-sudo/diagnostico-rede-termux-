# Diagnostico Defensivo de Rede Wi-Fi e LAN no Termux

Scripts em Python para diagnostico defensivo de Wi-Fi e LAN no Termux com historico em historico_lab.jsonl e alertas de mudanca.

## Parametros CLI
- scanner_wifi_lab.py [--saida relatorio_wifi.json]
- diagnostico_lan.py [--alvo-externo 1.1.1.1] [--pings 2] [--saida relatorio_lan.json]
- relatorio_consolidado.py [--wifi relatorio_wifi.json] [--lan relatorio_lan.json] [--saida-json relatorio_consolidado.json] [--saida-csv relatorio_consolidado.csv]

## Alertas
- LAN: mudanca de gateway, novos hosts ou hosts ausentes.
- Wi-Fi: variacao de sinal >= 10.
