"""Primitivas OpenGL e textos com as fontes da própria GLUT."""

from OpenGL import GL as gl
from OpenGL import GLUT as glut

from configuracao import LARGURA, ALTURA

# Cores RGB usam valores de 0 a 1. Quando houver um quarto valor, ele é o alfa
# (opacidade): 0 é transparente e 1 é opaco.
BRANCO = (0.94, 0.96, 1.0)
SUAVE = (0.66, 0.73, 0.81)
AMARELO = (1.0, 0.77, 0.30)


def configurar_2d():
    """Coordenadas em pixels, origem superior esquerda, sem luz/profundidade."""
    # OpenGL mantém seus estados entre chamadas. Desligamos os recursos do 3D
    # para que iluminação, faces descartadas ou profundidade não ocultem a interface.
    gl.glDisable(gl.GL_DEPTH_TEST)
    gl.glDisable(gl.GL_LIGHTING)
    gl.glDisable(gl.GL_LIGHT0)
    gl.glDisable(gl.GL_CULL_FACE)
    gl.glDisable(gl.GL_NORMALIZE)
    gl.glDisable(gl.GL_COLOR_MATERIAL)
    gl.glDisable(gl.GL_TEXTURE_2D)
    # Mistura a cor desenhada com a que já está no fundo usando o alfa.
    # É necessária para os painéis translúcidos da interface.
    gl.glEnable(gl.GL_BLEND)
    gl.glBlendFunc(gl.GL_SRC_ALPHA, gl.GL_ONE_MINUS_SRC_ALPHA)
    # PROJECTION define como coordenadas viram imagem. A ordem ALTURA, 0
    # faz y crescer para baixo, facilitando posicionar textos e retângulos.
    gl.glMatrixMode(gl.GL_PROJECTION)
    gl.glLoadIdentity()
    gl.glOrtho(0, LARGURA, ALTURA, 0, -1, 1)
    # MODELVIEW guarda câmera/transformações. A identidade evita herdar as do 3D.
    gl.glMatrixMode(gl.GL_MODELVIEW)
    gl.glLoadIdentity()


def retangulo(x, y, largura, altura, cor):
    # Uma face preenchida com quatro cantos; sem alfa informado, usamos opacidade 1.
    gl.glColor4f(*cor[:3], cor[3] if len(cor) == 4 else 1.0)
    gl.glBegin(gl.GL_QUADS)
    for px, py in ((x, y), (x + largura, y), (x + largura, y + altura), (x, y + altura)):
        gl.glVertex2f(px, py)
    gl.glEnd()


def linha(x1, y1, x2, y2, cor):
    # Dois vértices formam um segmento, usado para a grade do piso 2D.
    gl.glColor3f(*cor)
    gl.glBegin(gl.GL_LINES)
    gl.glVertex2f(x1, y1)
    gl.glVertex2f(x2, y2)
    gl.glEnd()


class Textos:
    def escrever(self, conteudo, x, y, tamanho=24, cor=BRANCO):
        # Como em monta_casa/casa.cpp: posiciona o texto e desenha um caractere
        # por vez com a fonte Times Roman da GLUT. Ela oferece 10 e 24 pixels.
        fonte = glut.GLUT_BITMAP_TIMES_ROMAN_10 if tamanho < 22 else glut.GLUT_BITMAP_TIMES_ROMAN_24
        altura = 10 if tamanho < 22 else 24
        gl.glColor3f(*cor)
        gl.glRasterPos2f(x, y + altura)
        for letra in conteudo:
            glut.glutBitmapCharacter(fonte, ord(letra))
