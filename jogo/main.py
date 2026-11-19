"""Home, controles e menu GLUT do jogo. Execute: python -m jogo."""

from OpenGL import GL as gl
from OpenGL import GLUT as glut
from desenho import Textos
from janela import executar
from jogo.logica import Jogo
from jogo import interface
from jogo.menu import criar_menu


class Aplicacao:
    def __init__(self):
        self.tela = "home"
        self.rodando = True
        self.jogo = Jogo()
        self.textos = Textos()
        self.menu_aberto = False
        self.posicao_mouse = (0, 0)
        self.ignorar_dt = False
        self.limpar_teclas = False

    def criar_menu(self):
        self.menu = criar_menu(self.acao_menu, self.estado_menu)

    def estado_menu(self, estado, x, y):
        self.menu_aberto = estado == glut.GLUT_MENU_IN_USE
        # Descartamos tanto teclas antigas quanto o intervalo gasto no menu.
        self.limpar_teclas = True
        self.ignorar_dt = True

    def iniciar(self):
        self.jogo.reiniciar()
        self.tela = "jogo"
        self.ignorar_dt = True
        self.limpar_teclas = True

    def acao_menu(self, indice):
        if indice == 0:
            self.iniciar()
        elif indice == 1:
            self.tela = "home"
        elif indice == 2:
            self.rodando = False
        self.ignorar_dt = True
        # O callback de menu do PyOpenGL espera um retorno inteiro nesta versão.
        return 0

    def tecla(self, tecla):
        if self.menu_aberto:
            return
        if self.tela == "home" and tecla == "\r":
            self.iniciar()
        elif self.tela == "jogo" and tecla == "p":
            self.jogo.alternar_pausa()
            self.ignorar_dt = True
        # Esc cancela o menu aberto pela própria GLUT. Fora dele, não muda a tela.

    def mouse(self, botao, estado, x, y):
        self.posicao_mouse = (x, y)
        if botao == glut.GLUT_LEFT_BUTTON and estado == glut.GLUT_DOWN and self.tela == "home":
            if interface.contem(interface.BOTAO_INICIAR, (x, y)):
                self.iniciar()

    def movimento_mouse(self, x, y):
        self.posicao_mouse = (x, y)

    def ocultar(self):
        if self.tela == "jogo" and self.jogo.estado == "jogando":
            self.jogo.alternar_pausa()
            self.ignorar_dt = True

    def atualizar(self, dt, teclas):
        if self.ignorar_dt:
            self.ignorar_dt = False
            return
        if self.tela != "jogo" or self.menu_aberto:
            return
        horizontal = int(bool({"right", "d"} & teclas)) - int(bool({"left", "a"} & teclas))
        vertical = int(bool({"down", "s"} & teclas)) - int(bool({"up", "w"} & teclas))
        self.jogo.atualizar(dt, horizontal, vertical)

    def desenhar(self):
        gl.glClear(gl.GL_COLOR_BUFFER_BIT | gl.GL_DEPTH_BUFFER_BIT)
        if self.tela == "home":
            interface.home(self.textos, self.posicao_mouse)
        else:
            interface.desenhar(self.jogo, self.textos)
            interface.situacao(self.jogo, self.textos)


def main():
    return executar(Aplicacao, "Desafio das Caixas")
