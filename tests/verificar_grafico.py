"""Verificação GLUT real. Execute da raiz: python tests/verificar_grafico.py.

As bibliotecas padrão adicionais abaixo servem apenas aos testes e à gravação
PNG; não são importadas pelo jogo nem pelo cenário.
"""

from copy import deepcopy
from pathlib import Path
import struct
import sys
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from OpenGL import GL as gl
from OpenGL import GLUT as glut
from janela import criar_janela, ControleJanela
from jogo.main import Aplicacao as AplicacaoJogo
from cenario_3d.main import Aplicacao as Aplicacao3D
from jogo.logica import COLETA, ENTREGA, Jogo


def salvar_png(caminho):
    # Codificação PNG mínima, só para as capturas de teste, sem Pillow/Pygame.
    largura, altura = 960, 720
    pixels = bytes(gl.glReadPixels(0, 0, largura, altura, gl.GL_RGBA, gl.GL_UNSIGNED_BYTE))
    linhas = b"".join(b"\x00" + pixels[y * largura * 4:(y + 1) * largura * 4]
                      for y in range(altura - 1, -1, -1))

    def bloco(tipo, dados):
        return (struct.pack(">I", len(dados)) + tipo + dados
                + struct.pack(">I", zlib.crc32(tipo + dados) & 0xffffffff))

    cabecalho = struct.pack(">2I5B", largura, altura, 8, 6, 0, 0, 0)
    caminho.write_bytes(b"\x89PNG\r\n\x1a\n" + bloco(b"IHDR", cabecalho)
                        + bloco(b"IDAT", zlib.compress(linhas)) + bloco(b"IEND", b""))


def verificar():
    pasta = Path(__file__).resolve().parents[1] / "capturas"
    pasta.mkdir(exist_ok=True)
    janela = criar_janela("Verificacao GLUT")
    controle = None
    try:
        app = AplicacaoJogo()
        controle = ControleJanela(app, janela)
        assert glut.glutGetMenu() == app.menu
        assert glut.glutGet(glut.GLUT_MENU_NUM_ITEMS) == 3

        def quadro(nome):
            app.desenhar()
            gl.glFinish()
            assert gl.glGetError() == gl.GL_NO_ERROR
            salvar_png(pasta / (nome + ".png"))
            glut.glutSwapBuffers()

        def atualizar():
            app.atualizar(0.05, set())

        def entrar(area):
            app.jogo.jogador.x, app.jogo.jogador.y = area.x, area.y
            atualizar()

        quadro("home")
        controle.mouse(glut.GLUT_LEFT_BUTTON, glut.GLUT_DOWN, 480, 544)
        assert app.tela == "jogo"
        atualizar()
        antes_x = app.jogo.jogador.x
        controle.pressionar_especial(glut.GLUT_KEY_RIGHT, 0, 0)
        app.atualizar(0.05, controle.teclas)
        controle.soltar_especial(glut.GLUT_KEY_RIGHT, 0, 0)
        assert app.jogo.jogador.x > antes_x and not controle.teclas
        quadro("jogo_2d")
        entrar(COLETA)
        assert app.jogo.carregando
        quadro("transporte")
        antes = deepcopy(vars(app.jogo))
        app.estado_menu(glut.GLUT_MENU_IN_USE, 940, 700)
        for _ in range(10):
            app.atualizar(1, {"left"})
        assert vars(app.jogo) == antes
        app.estado_menu(glut.GLUT_MENU_NOT_IN_USE, 940, 700)
        atualizar()
        atualizar()
        assert app.jogo.caixas != antes["caixas"]
        controle.pressionar(b'p', 0, 0)
        controle.soltar(b'p', 0, 0)
        assert app.jogo.estado == "pausado"
        antes = deepcopy(vars(app.jogo))
        app.estado_menu(glut.GLUT_MENU_IN_USE, 0, 0)
        app.estado_menu(glut.GLUT_MENU_NOT_IN_USE, 0, 0)
        atualizar()
        atualizar()
        assert vars(app.jogo) == antes
        quadro("pausa")
        app.tecla('p')
        atualizar()
        entrar(ENTREGA)
        assert app.jogo.entregas == 1 and app.jogo.nivel == 2
        quadro("entrega")
        app.acao_menu(1)
        assert app.tela == "home"
        app.acao_menu(0)
        assert vars(app.jogo) == vars(Jogo())
        atualizar()
        for vida in (2, 1, 0):
            app.jogo.invulneravel = 0
            entrar(app.jogo.caixas[1].retangulo)
            assert app.jogo.vidas == vida
            if vida == 2:
                quadro("colisao")
        quadro("fim_de_jogo")
        assert app.jogo.estado == "fim"
        app.acao_menu(1)
        assert app.tela == "home"
        app.acao_menu(0)
        assert app.tela == "jogo" and app.jogo.estado == "jogando"
        atualizar()
        for numero in range(5):
            entrar(COLETA)
            entrar(ENTREGA)
            if numero == 3:
                assert app.jogo.nivel == 5 and len(app.jogo.caixas) == 7
                quadro("nivel_5")
        assert app.jogo.estado == "vitoria" and app.jogo.pontos == 500
        quadro("vitoria")
        app.acao_menu(2)
        assert not app.rodando

        app = Aplicacao3D()
        for nome in ("media", "forte", "fraca"):
            quadro("deposito_3d_" + nome)
            app.tecla('l')
        inicial = vars(app.ambiente).copy()
        app.mouse(glut.GLUT_LEFT_BUTTON, glut.GLUT_DOWN, 300, 300)
        app.movimento_mouse(520, 335)
        app.mouse(glut.GLUT_LEFT_BUTTON, glut.GLUT_UP, 520, 335)
        app.atualizar(0.05, {"="})
        assert vars(app.ambiente) != inicial
        quadro("deposito_3d_mouse")
        app.tecla('r')
        assert vars(app.ambiente) == inicial
        app.ambiente.girar(150, 0)
        quadro("deposito_3d_paredes")
        app.tecla('\x1b')
        assert not app.rodando
        print("OK: janela e fontes GLUT, menu de três opções, controles, física e cenário 3D.")
    finally:
        if controle is not None:
            controle.encerrar()
        elif glut.glutGetWindow() == janela:
            glut.glutDestroyWindow(janela)


if __name__ == "__main__":
    verificar()
