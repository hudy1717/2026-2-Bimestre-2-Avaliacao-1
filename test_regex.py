import unittest

from main import compilar_padrao, extrair_chamados


class ExtracaoTest(unittest.TestCase):
    def test_casos_oficiais(self):
        casos = [
            ("Chamado CH-2048 aberto", ["CH-2048"]),
            ("(CH-0007)", ["CH-0007"]),
            ("XCH-2048", []),
            ("CH-20480", []),
            ("CH-20A8", []),
            ("", []),
        ]
        for texto, esperado in casos:
            with self.subTest(texto=texto):
                self.assertEqual(extrair_chamados(texto), esperado)

    def test_inicio_e_fim(self):
        self.assertEqual(extrair_chamados("CH-0000 e CH-9999"), ["CH-0000", "CH-9999"])
        self.assertEqual(extrair_chamados("CH-2048"), ["CH-2048"])

    def test_pontuacao_e_separadores(self):
        texto = "(CH-0007),\tCH-9999;\n_CH-2048_ / CH-1000—CH-2000"
        self.assertEqual(
            extrair_chamados(texto),
            ["CH-0007", "CH-9999", "CH-2048", "CH-1000", "CH-2000"],
        )

    def test_ordem_e_repeticoes(self):
        self.assertEqual(
            extrair_chamados("CH-2048 CH-0007 CH-2048"),
            ["CH-2048", "CH-0007", "CH-2048"],
        )

    def test_adjacencia_alfanumerica_ascii(self):
        for texto in ("1CH-2048", "XCH-2048", "CH-20480", "CH-2048A", "CH-0007CH-9999"):
            with self.subTest(texto=texto):
                self.assertEqual(extrair_chamados(texto), [])

    def test_adjacencia_alfanumerica_unicode(self):
        for texto in ("éCH-2048", "CH-2048ç", "CH-2048١", "９CH-2048", "CH-2048²"):
            with self.subTest(texto=texto):
                self.assertEqual(extrair_chamados(texto), [])

    def test_algarismos_do_codigo_sao_ascii(self):
        for texto in ("CH-٢٠٤٨", "CH-２０４８", "CH-204８"):
            with self.subTest(texto=texto):
                self.assertEqual(extrair_chamados(texto), [])

    def test_formatos_incompletos_ou_incorretos(self):
        self.assertEqual(extrair_chamados("CH- CH-2 CH-204 CH-20A8 ch-2048 CH–2048"), [])

    def test_prefixos_configuraveis(self):
        self.assertEqual(
            extrair_chamados("INC-0007 CH-2048 REQ-0030 INC-0007", ("CH-", "INC-")),
            ["INC-0007", "CH-2048", "INC-0007"],
        )
        self.assertEqual(extrair_chamados("INC-0007 CH-2048"), ["CH-2048"])

    def test_prefixos_literais_com_metacaracteres(self):
        padrao = compilar_padrao(["A.+ #", "A.+ #"])
        self.assertEqual(padrao.findall("A.+ #0042 | Ax #0042 | xA.+ #0042"), ["A.+ #0042"])

    def test_prefixos_sobrepostos(self):
        self.assertEqual(
            extrair_chamados("CH-0000-0007", ("CH-", "CH-0000-")),
            ["CH-0000-0007"],
        )

    def test_configuracao_invalida(self):
        for prefixos in ([], [""], [13]):
            with self.subTest(prefixos=prefixos):
                with self.assertRaises(ValueError):
                    compilar_padrao(prefixos)
        with self.assertRaises(TypeError):
            compilar_padrao("CH-")
