"""Triagem offline de eventos sintéticos de um único dia."""
import csv
from collections import defaultdict, deque
from datetime import datetime, timedelta
from pathlib import Path

JANELA = timedelta(seconds=60)


def analisar(eventos):
    historico = defaultdict(deque)
    alertas = []
    for evento in sorted(eventos, key=lambda e: e["hora"]):
        hora, servico, origem, conta, resultado = (
            evento[k] for k in ("hora", "servico", "origem", "conta", "resultado")
        )
        instante = datetime.strptime(hora, "%H:%M:%S")
        fila = historico[servico, origem]
        while fila and instante - fila[0][0] > JANELA:
            fila.popleft()
        anteriores = sum(usuario == conta for _, usuario in fila)
        distintas = {usuario for _, usuario in fila}
        if resultado == "falha":
            fila.append((instante, conta))
            if anteriores == 2:
                alertas.append((hora, servico, origem, conta, "3 falhas na conta"))
            if len(distintas) == 3 and conta not in distintas:
                alertas.append((hora, servico, origem, "grupo", "4 contas com falha"))
        elif resultado == "sucesso":
            if anteriores >= 3:
                alertas.append((hora, servico, origem, conta, "sucesso após falhas"))
        else:
            raise ValueError(f"Resultado desconhecido: {resultado}")
    return alertas


if __name__ == "__main__":
    with Path(__file__).with_name("eventos.csv").open(encoding="utf-8") as arquivo:
        dados = list(csv.DictReader(arquivo))
    saida = analisar(dados)
    print(f"{len(dados)} eventos sintéticos | {len(saida)} alertas | janela de 60 s")
    for linha in saida:
        print(" | ".join(linha))
