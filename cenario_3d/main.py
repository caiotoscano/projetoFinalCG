from OpenGL import GL as gl
from OpenGL import GLUT as glut
from desenho import Textos
from janela import executar
from cenario_3d import ambiente


class Aplicacao:
    def __init__(self):
        self.rodando = True
        self.ambiente = ambiente.Ambiente()
        self.textos = Textos()
        self.arrastando = False
        self.ultimo_mouse = (0, 0)
        self.limpar_teclas = False

    def tecla(self, tecla):
        if tecla == "\x1b":
            self.rodando = False
        elif tecla == "r":
            self.ambiente.restaurar_camera()
        elif tecla == "l":
            self.ambiente.alternar_luz()

    def mouse(self, botao, estado, x, y):
        if botao == glut.GLUT_LEFT_BUTTON:
            self.arrastando = estado == glut.GLUT_DOWN
            self.ultimo_mouse = (x, y)
        elif estado == glut.GLUT_DOWN and botao in (3, 4):
            self.ambiente.aproximar(1 if botao == 3 else -1)

    def movimento_mouse(self, x, y):
        if self.arrastando:
            dx, dy = x - self.ultimo_mouse[0], y - self.ultimo_mouse[1]
            self.ambiente.girar(-dx * ambiente.SENSIBILIDADE_MOUSE, dy * ambiente.SENSIBILIDADE_MOUSE)
        self.ultimo_mouse = (x, y)

    def rodinha(self, direcao):
        self.ambiente.aproximar(direcao)

    def ocultar(self):
        self.arrastando = False

    def atualizar(self, dt, teclas):
        dt = max(0, min(dt, 0.05))
        self.ambiente.girar((int("right" in teclas) - int("left" in teclas))
                            * ambiente.VELOCIDADE_ROTACAO * dt,
                            (int("up" in teclas) - int("down" in teclas))
                            * ambiente.VELOCIDADE_ROTACAO * dt)
        aproximar = bool({"+", "="} & teclas)
        afastar = "-" in teclas
        self.ambiente.aproximar((int(aproximar) - int(afastar)) * ambiente.VELOCIDADE_ZOOM * dt)

    def desenhar(self):
        gl.glClear(gl.GL_COLOR_BUFFER_BIT | gl.GL_DEPTH_BUFFER_BIT)
        ambiente.desenhar(self.ambiente, self.textos)


def main():
    return executar(Aplicacao, "Deposito 3D")
