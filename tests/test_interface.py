"""Áreas clicáveis testadas sem janela, Pygame ou OpenGL."""

import unittest
from jogo.interface import BOTAO_INICIAR, contem


class TesteInterface(unittest.TestCase):
    def test_botao_home_usa_somente_a_area_visivel(self):
        x, y, largura, altura = BOTAO_INICIAR
        self.assertTrue(contem(BOTAO_INICIAR, (x + largura / 2, y + altura / 2)))
        self.assertFalse(contem(BOTAO_INICIAR, (x - 1, y)))
        self.assertFalse(contem(BOTAO_INICIAR, (x, y + altura)))


if __name__ == "__main__":
    unittest.main()
