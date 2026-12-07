# Diagnostico-rede-termux

Ferramentas em Python e Bash no Termux para monitorar a LAN, consolidar relatorios e registrar historico de rede.

## Arquivos principais

* diagnostico_lan.py: verifica gateway, hosts ativos, latencia, perda de pacotes e alertas de novos hosts.
* relatorio_consolidado.py: gera JSON e CSV consolidados e anexa registros em historico_rede.csv.
* rodar_ciclo.sh: executa o ciclo em loop com termux-wake-lock, rotacao de log e resumo de alertas.
* lab_utils.py: funcoes auxiliares de data/hora e utilitarios do laboratorio.

## Como rodar

Execucao unica:
bash rodar_ciclo.sh 0

Em loop a cada 10 segundos:
nohup bash rodar_ciclo.sh 10 >/dev/null 2>&1 &
