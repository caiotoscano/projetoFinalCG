"""Janela e eventos GLUT, como nos arquivos de referência."""

import sys
from OpenGL import GL as gl
from OpenGL import GLUT as glut
from configuracao import LARGURA, ALTURA


INICIALIZADO = False


def criar_janela(titulo="Desafio das Caixas"):
    global INICIALIZADO
    if not INICIALIZADO:
        glut.glutInit(sys.argv)
        INICIALIZADO = True
    glut.glutInitDisplayMode(glut.GLUT_DOUBLE | glut.GLUT_RGB | glut.GLUT_DEPTH)
    glut.glutInitWindowSize(LARGURA, ALTURA)
    janela = glut.glutCreateWindow(titulo.encode("utf-8"))
    gl.glViewport(0, 0, LARGURA, ALTURA)
    gl.glClearColor(0.045, 0.065, 0.10, 1)
    return janela


class ControleJanela:
    """Converte callbacks GLUT em ações da aplicação, sem misturar as regras."""

    def __init__(self, app, janela):
        self.app, self.janela = app, janela
        self.teclas = set()
        self.ultimo_tempo = glut.glutGet(glut.GLUT_ELAPSED_TIME)
        self.tamanho = (LARGURA, ALTURA)
        self.viewport = (0, 0, LARGURA, ALTURA)
        glut.glutDisplayFunc(self.desenhar)
        glut.glutReshapeFunc(self.redimensionar)
        glut.glutKeyboardFunc(self.pressionar)
        glut.glutKeyboardUpFunc(self.soltar)
        glut.glutSpecialFunc(self.pressionar_especial)
        glut.glutSpecialUpFunc(self.soltar_especial)
        glut.glutMouseFunc(self.mouse)
        # A GLUT clássica do macOS não oferece esse callback; + e - fazem zoom.
        if sys.platform != "darwin":
            glut.glutMouseWheelFunc(self.rodinha)
        glut.glutMotionFunc(self.arrastar)
        glut.glutPassiveMotionFunc(self.mover_mouse)
        glut.glutVisibilityFunc(self.visibilidade)
        glut.glutEntryFunc(self.entrada)
        glut.glutIgnoreKeyRepeat(1)
        if bool(glut.glutWMCloseFunc):
            glut.glutWMCloseFunc(self.fechar)
        elif bool(glut.glutCloseFunc):
            glut.glutCloseFunc(self.fechar)
        # O menu pertence apenas ao jogo; o cenário não cria menu de seleção.
        if hasattr(app, "criar_menu"):
            app.criar_menu()
        # O callback ocioso não deixa um temporizador pendente após fechar a janela.
        glut.glutIdleFunc(self.atualizar)

    def desenhar(self):
        self.app.desenhar()
        glut.glutSwapBuffers()

    def redimensionar(self, largura, altura):
        self.tamanho = (max(1, largura), max(1, altura))
        escala = min(largura / LARGURA, altura / ALTURA)
        w, h = max(1, int(LARGURA * escala)), max(1, int(ALTURA * escala))
        self.viewport = ((largura - w) // 2, (altura - h) // 2, w, h)
        gl.glViewport(*self.viewport)

    def posicao_logica(self, x, y):
        # O tabuleiro continua em 960 x 720 mesmo se a janela mudar de tamanho.
        vx, vy, largura, altura = self.viewport
        topo = self.tamanho[1] - vy - altura
        return ((x - vx) * LARGURA / largura, (y - topo) * ALTURA / altura)

    def pressionar(self, tecla, x, y):
        nome = tecla.decode("latin-1").lower()
        if nome not in self.teclas:
            self.app.tecla(nome)
        self.teclas.add(nome)

    def soltar(self, tecla, x, y):
        self.teclas.discard(tecla.decode("latin-1").lower())

    def nome_especial(self, tecla):
        return {glut.GLUT_KEY_LEFT: "left", glut.GLUT_KEY_RIGHT: "right",
                glut.GLUT_KEY_UP: "up", glut.GLUT_KEY_DOWN: "down"}.get(tecla)

    def pressionar_especial(self, tecla, x, y):
        nome = self.nome_especial(tecla)
        if nome:
            self.teclas.add(nome)

    def soltar_especial(self, tecla, x, y):
        self.teclas.discard(self.nome_especial(tecla))

    def mouse(self, botao, estado, x, y):
        self.app.mouse(botao, estado, *self.posicao_logica(x, y))

    def arrastar(self, x, y):
        self.app.movimento_mouse(*self.posicao_logica(x, y))

    def rodinha(self, roda, direcao, x, y):
        if hasattr(self.app, "rodinha"):
            self.app.rodinha(direcao)

    def mover_mouse(self, x, y):
        self.app.movimento_mouse(*self.posicao_logica(x, y))

    def entrada(self, estado):
        if estado == glut.GLUT_LEFT:
            self.teclas.clear()  # não manter uma tecla presa ao sair da janela

    def visibilidade(self, estado):
        if estado != glut.GLUT_VISIBLE:
            self.teclas.clear()
            self.app.ocultar()

    def fechar(self):
        self.app.rodando = False

    def atualizar(self):
        if not self.app.rodando:
            if bool(glut.glutLeaveMainLoop):
                glut.glutLeaveMainLoop()
            return
        agora = glut.glutGet(glut.GLUT_ELAPSED_TIME)
        if agora - self.ultimo_tempo < 16:
            return  # limita a atualização a cerca de 60 quadros por segundo
        dt = (agora - self.ultimo_tempo) / 1000.0
        self.ultimo_tempo = agora
        if self.app.limpar_teclas:
            self.teclas.clear()
            self.app.limpar_teclas = False
        self.app.atualizar(dt, self.teclas)
        glut.glutSetWindow(self.janela)
        glut.glutPostRedisplay()
        if not self.app.rodando and bool(glut.glutLeaveMainLoop):
            glut.glutLeaveMainLoop()

    def encerrar(self):
        """Remove callbacks e menu enquanto o contexto OpenGL ainda existe."""
        if glut.glutGetWindow() != self.janela:
            return
        glut.glutIdleFunc(None)
        if hasattr(self.app, "menu"):
            glut.glutDetachMenu(glut.GLUT_RIGHT_BUTTON)
            glut.glutDestroyMenu(self.app.menu)
        glut.glutDestroyWindow(self.janela)


def executar(classe_aplicacao, titulo):
    janela = criar_janela(titulo)
    app = classe_aplicacao()
    controle = ControleJanela(app, janela)
    # GLUT no macOS oferece uma iteração do loop por chamada. Isso permite
    # encerrar pelo menu sem recorrer a APIs do sistema operacional.
    if sys.platform == "darwin":
        while app.rodando:
            glut.glutCheckLoop()
    else:
        # FreeGLUT retorna após glutLeaveMainLoop, chamado pela atualização.
        glut.glutMainLoop()
    controle.encerrar()
    return 0
