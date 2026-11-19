"""Garante que as aplicações só importem as bibliotecas dos exemplos."""

import ast
from pathlib import Path
import unittest


class TesteBibliotecas(unittest.TestCase):
    def test_importacoes_da_aplicacao_seguem_os_arquivos_base(self):
        raiz = Path(__file__).resolve().parents[1]
        permitidos = {"OpenGL", "sys", "random", "configuracao", "desenho", "janela",
                      "jogo", "cenario_3d", "main"}
        arquivos = [raiz / nome for nome in ("main.py", "janela.py", "desenho.py", "configuracao.py")]
        for pasta in ("jogo", "cenario_3d"):
            arquivos.extend((raiz / pasta).glob("*.py"))
        for arquivo in arquivos:
            for no in ast.walk(ast.parse(arquivo.read_text())):
                if isinstance(no, ast.Import):
                    nomes = [alias.name for alias in no.names]
                elif isinstance(no, ast.ImportFrom):
                    nomes = [no.module or ""]
                else:
                    continue
                for nome in nomes:
                    self.assertIn(nome.split('.')[0], permitidos, str(arquivo))


if __name__ == "__main__":
    unittest.main()
