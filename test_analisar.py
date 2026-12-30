import csv
import unittest
from pathlib import Path
from analisar import analisar


def evento(segundo, conta="a", servico="WEB", origem="lab", resultado="falha"):
    return dict(hora=f"09:{segundo // 60:02}:{segundo % 60:02}", conta=conta,
                servico=servico, origem=origem, resultado=resultado)


class Testes(unittest.TestCase):
    def test_amostra(self):
        with Path(__file__).with_name("eventos.csv").open() as arquivo:
            alertas = analisar(csv.DictReader(arquivo))
        self.assertEqual([(a[1], a[3]) for a in alertas],
                         [("FTP", "u01"), ("WEB", "u02"), ("WEB", "u02"), ("SMB", "grupo")])

    def test_limite_inclusivo_e_ordem(self):
        self.assertEqual(len(analisar([evento(60), evento(0), evento(10)])), 1)

    def test_expiracao(self):
        self.assertFalse(analisar([evento(0), evento(20), evento(61)]))

    def test_origens_e_servicos_separados(self):
        self.assertFalse(analisar([evento(0), evento(1), evento(2, origem="outra"),
                                   evento(3, servico="SMB")]))

    def test_contas_distintas(self):
        self.assertEqual(analisar([evento(i, str(i)) for i in range(5)])[0][-1],
                         "4 contas com falha")

    def test_sucesso_isolado_apos_erro(self):
        self.assertFalse(analisar([evento(1), evento(2, resultado="sucesso")]))

    def test_resultado_invalido(self):
        with self.assertRaises(ValueError):
            analisar([evento(1, resultado="incerto")])
