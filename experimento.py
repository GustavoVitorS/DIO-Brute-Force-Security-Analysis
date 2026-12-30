"""Compara dois horários do evento de u06 sem alterar o CSV."""
import csv
from pathlib import Path
from analisar import analisar


def mostrar(titulo, eventos):
    alertas = analisar(eventos)
    print(f"{titulo} | {len(eventos)} eventos | {len(alertas)} alertas")
    for alerta in alertas:
        print(" | ".join(alerta))


if __name__ == "__main__":
    with Path(__file__).with_name("eventos.csv").open(encoding="utf-8") as arquivo:
        eventos = list(csv.DictReader(arquivo))
    alvo = [e for e in eventos if e["servico"] == "SMB" and e["conta"] == "u06"]
    if len(alvo) != 1 or alvo[0]["hora"] != "09:04:36":
        raise ValueError("Use o arquivo eventos.csv original para esta comparação.")
    mostrar("Original (u06 às 09:04:36)", eventos)
    alvo[0]["hora"] = "09:05:01"
    print()
    mostrar("Experimental (u06 às 09:05:01)", eventos)
