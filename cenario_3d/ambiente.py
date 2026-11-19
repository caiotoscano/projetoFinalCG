# Ângulos em graus; distância em unidades do mundo 3D, não em pixels.
# Os limites mantêm a câmera acima do piso e evitam zoom exagerado.
ANGULO_INICIAL = 35.0
ELEVACAO_INICIAL = 32.0
DISTANCIA_INICIAL = 19.0
ELEVACAO_MINIMA, ELEVACAO_MAXIMA = 12.0, 75.0
DISTANCIA_MINIMA, DISTANCIA_MAXIMA = 10.0, 27.0
VELOCIDADE_ROTACAO = 65.0
VELOCIDADE_ZOOM = 8.0
SENSIBILIDADE_MOUSE = 0.35
# Cada opção associa o nome mostrado na interface à intensidade da luz difusa.
LUZES = (("Fraca", 0.22), ("Media", 0.55), ("Forte", 0.95))

# (x, z), (largura, altura, profundidade), cor. O piso é y = 0.
CAIXAS = (
    ((-3.5, -2.7), (1.7, 1.8, 1.7), (0.85, 0.48, 0.22)),
    ((0.0, -2.9), (1.6, 2.3, 1.6), (0.35, 0.65, 0.82)),
    ((3.4, -2.5), (1.8, 1.4, 1.7), (0.72, 0.36, 0.26)),
    ((-2.5, 1.4), (1.9, 1.3, 1.8), (0.55, 0.72, 0.40)),
    ((2.0, 1.6), (1.7, 1.7, 1.7), (0.87, 0.69, 0.30)),
)

# Cada face tem quatro vértices anti-horários vistos por fora e uma normal.
# A normal aponta perpendicularmente para fora da face e orienta a iluminação.
# Reutilizamos este cubo base para todas as caixas, alterando escala e posição.
FACES = (
    ((0, 0, 1), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))),
    ((0, 0, -1), ((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1))),
    ((1, 0, 0), ((1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1))),
    ((-1, 0, 0), ((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1))),
    ((0, 1, 0), ((-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1))),
    ((0, -1, 0), ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1))),
)


class Ambiente:
    # Guarda apenas câmera e luz. A geometria é fixa e independe da partida 2D.
    def __init__(self):
        self.luz = 1
        self.restaurar_camera()

    def restaurar_camera(self):
        # R restaura o enquadramento, mas preserva a intensidade de luz escolhida.
        self.angulo = ANGULO_INICIAL
        self.elevacao = ELEVACAO_INICIAL
        self.distancia = DISTANCIA_INICIAL

    def girar(self, horizontal, vertical):
        # O módulo permite dar voltas completas; a elevação fica limitada para
        # não atravessar o piso nem virar a câmera de cabeça para baixo.
        self.angulo = (self.angulo + horizontal) % 360
        self.elevacao = max(ELEVACAO_MINIMA, min(ELEVACAO_MAXIMA, self.elevacao + vertical))

    def aproximar(self, quantidade):
        # Quantidade positiva reduz a distância ao alvo; negativa afasta.
        self.distancia = max(DISTANCIA_MINIMA, min(DISTANCIA_MAXIMA, self.distancia - quantidade))

    def alternar_luz(self):
        # Ao passar da última opção, o resto da divisão retorna ao índice zero.
        self.luz = (self.luz + 1) % len(LUZES)


def face(normal, vertices):
    # Importação local permite testar a câmera e os dados geométricos sem OpenGL.
    from OpenGL import GL as gl
    gl.glBegin(gl.GL_QUADS)
    # A normal informada vale para os quatro vértices desta face plana.
    gl.glNormal3f(*normal)
    for vertice in vertices:
        gl.glVertex3f(*vertice)
    gl.glEnd()


def cubo(posicao, dimensoes, cor, base=0.0):
    from OpenGL import GL as gl
    # Salvamos a matriz da câmera para que a transformação desta caixa não
    # altere as seguintes. PopMatrix recupera essa matriz ao terminar.
    gl.glPushMatrix()
    # O cubo base vai de -1 a +1. Primeiro escala, depois translada no mundo.
    # A composição das matrizes aplica a escala antes da translação ao vértice,
    # embora Translate apareça primeiro. Centro em altura/2 apoia a base no piso.
    # base permite apoiar um objeto em outro (caixa sobre pallet, por exemplo).
    gl.glTranslatef(posicao[0], base + dimensoes[1] / 2, posicao[1])
    gl.glScalef(*(d / 2 for d in dimensoes))
    gl.glColor3f(*cor)
    for normal, vertices in FACES:
        face(normal, vertices)
    gl.glPopMatrix()


def piso_e_paredes():
    """Lajes, faixas de segurança e paredes abertas para visualizar o interior."""
    from OpenGL import GL as gl

    cubo((0, 0), (12.2, 0.22, 10.2), (0.17, 0.22, 0.27), base=-0.24)
    # Pequenos espaços entre as lajes desenham as juntas sem texturas externas.
    for x in range(-6, 6):
        for z in range(-5, 5):
            tom = 0.34 + 0.025 * ((x + z) % 2)
            gl.glColor3f(tom, tom + 0.035, tom + 0.06)
            face((0, 1, 0), ((x + 0.015, 0, z + 0.985), (x + 0.985, 0, z + 0.985),
                             (x + 0.985, 0, z + 0.015), (x + 0.015, 0, z + 0.015)))

    # Paredes de uma face: vistas de fora somem pelo descarte de faces,
    # conservando o comportamento original da câmera ao contornar o depósito.
    gl.glColor3f(0.53, 0.61, 0.68)
    face((0, 0, 1), ((-6, 0, -5), (6, 0, -5), (6, 3.6, -5), (-6, 3.6, -5)))
    gl.glColor3f(0.43, 0.52, 0.61)
    face((1, 0, 0), ((-6, 0, 5), (-6, 0, -5), (-6, 3.6, -5), (-6, 3.6, 5)))
    # A faixa inferior mais escura dá escala e unidade às duas paredes.
    gl.glColor3f(0.22, 0.31, 0.39)
    face((0, 0, 1), ((-6, 0, -4.99), (6, 0, -4.99), (6, 0.8, -4.99), (-6, 0.8, -4.99)))
    face((1, 0, 0), ((-5.99, 0, 5), (-5.99, 0, -5), (-5.99, 0.8, -5), (-5.99, 0.8, 5)))
    for x in (-5.9, -1.8, 1.8, 5.9):
        cubo((x, -4.94), (0.13, 3.6, 0.13), (0.25, 0.33, 0.40))
    cubo((0, -4.94), (12, 0.16, 0.15), (0.25, 0.33, 0.40), base=3.44)

    # Tinta ligeiramente acima do piso evita duas faces na mesma profundidade.
    for x in (-4.65, 4.85):
        cubo((x, 0.2), (0.07, 0.012, 8.2), (0.93, 0.66, 0.20))
    for x in range(-4, 5):
        cubo((x, 4.3), (0.55, 0.012, 0.18), (0.93, 0.66, 0.20))


def estante():
    """Quatro pés e três prateleiras, como a composição de Ambiente3D.py."""
    metal = (0.19, 0.29, 0.36)
    madeira = (0.57, 0.39, 0.23)
    for x in (-5.75, -4.95):
        for z in (-3.6, 2.6):
            cubo((x, z), (0.10, 3.1, 0.10), metal)
    for altura in (0.22, 1.35, 2.5):
        cubo((-5.35, -0.5), (0.9, 0.12, 6.3), madeira, base=altura)
        cubo((-4.88, -0.5), (0.05, 0.17, 6.3), metal, base=altura)
        for indice, z in enumerate((-2.8, -1.1, 0.6, 1.9)):
            cor = (0.63, 0.46, 0.28) if indice % 2 else (0.38, 0.53, 0.56)
            cubo((-5.35, z), (0.58, 0.55, 0.75), cor, base=altura + 0.12)
            cubo((-5.045, z), (0.018, 0.18, 0.28), (0.89, 0.85, 0.70), base=altura + 0.30)


def porta_e_luminarias():
    """Porta de carga com lâminas e luminárias decorativas feitas de cubos."""
    cubo((3.7, -4.88), (2.9, 2.95, 0.16), (0.15, 0.23, 0.29))
    for i in range(10):
        cubo((3.7, -4.77), (2.55, 0.235, 0.08), (0.41, 0.49, 0.54), base=0.12 + i * 0.26)
    cubo((3.7, -4.70), (0.65, 0.08, 0.08), (0.12, 0.17, 0.22), base=0.65)
    for x in (2.12, 5.28):
        cubo((x, -4.55), (0.18, 0.75, 0.18), (0.94, 0.66, 0.20))
        cubo((x, -4.55), (0.19, 0.16, 0.19), (0.15, 0.20, 0.24), base=0.4)
    for x in (-3.7, 0, 3.7):
        cubo((x, -4.7), (1.45, 0.16, 0.35), (0.17, 0.24, 0.30), base=3.15)
        cubo((x, -4.50), (1.20, 0.09, 0.05), (1.0, 0.91, 0.66), base=3.18)


def caixa_com_pallet(posicao, dimensoes, cor):
    """Um mesmo cubo forma a embalagem, a fita, a etiqueta e as ripas do pallet."""
    x, z = posicao
    largura, altura, profundidade = dimensoes
    madeira = (0.48, 0.32, 0.18)
    for deslocamento in (-largura * 0.35, largura * 0.35):
        cubo((x + deslocamento, z), (0.15, 0.10, profundidade + 0.2), madeira)
    for i in range(5):
        pz = z + (i - 2) * (profundidade + 0.12) / 5
        cubo((x, pz), (largura + 0.2, 0.08, profundidade / 6), madeira, base=0.10)
    cubo(posicao, dimensoes, cor, base=0.18)
    fita = (0.86, 0.75, 0.52)
    cubo(posicao, (0.20, altura + 0.012, profundidade + 0.015), fita, base=0.18)
    cubo((x + largura * 0.26, z + profundidade / 2 + 0.012),
         (largura * 0.24, 0.28, 0.018), (0.93, 0.90, 0.78), base=0.18 + altura * 0.55)


def configurar_3d(ambiente):
    from OpenGL import GL as gl
    from OpenGL.GLU import gluPerspective
    from configuracao import LARGURA, ALTURA

    # Reconfiguramos os estados a cada desenho, inclusive depois de exibir menus.
    # A cena usa superfícies opacas com cor sólida, sem texturas.
    gl.glDisable(gl.GL_BLEND)
    gl.glDisable(gl.GL_TEXTURE_2D)
    # O teste de profundidade mantém a superfície mais próxima em cada pixel,
    # independentemente da ordem em que as caixas são desenhadas.
    gl.glEnable(gl.GL_DEPTH_TEST)
    gl.glDepthFunc(gl.GL_LESS)
    # Descartamos o verso das faces. CCW identifica a frente pela ordem
    # anti-horária dos vértices; isso também permite enxergar por trás das paredes.
    gl.glEnable(gl.GL_CULL_FACE)
    gl.glCullFace(gl.GL_BACK)
    gl.glFrontFace(gl.GL_CCW)
    # LIGHTING ativa o cálculo de luz, e LIGHT0 habilita a fonte usada aqui.
    # COLOR_MATERIAL permite que glColor defina a cor ambiente/difusa dos objetos.
    gl.glEnable(gl.GL_LIGHTING)
    gl.glEnable(gl.GL_LIGHT0)
    gl.glEnable(gl.GL_COLOR_MATERIAL)
    gl.glColorMaterial(gl.GL_FRONT_AND_BACK, gl.GL_AMBIENT_AND_DIFFUSE)
    # Escalas não uniformes alteram o comprimento das normais: renormalizar.
    gl.glEnable(gl.GL_NORMALIZE)
    gl.glShadeModel(gl.GL_FLAT)
    # A perspectiva diminui objetos distantes: campo vertical de 48 graus,
    # proporção da janela e planos de corte próximo/distante em 0,1 e 80.
    gl.glMatrixMode(gl.GL_PROJECTION)
    gl.glLoadIdentity()
    gluPerspective(48, LARGURA / ALTURA, 0.1, 80.0)
    # A mesma órbita é composta por translação e rotações, como nos exemplos.
    gl.glMatrixMode(gl.GL_MODELVIEW)
    gl.glLoadIdentity()
    gl.glTranslatef(0, 0, -ambiente.distancia)
    gl.glRotatef(ambiente.elevacao, 1, 0, 0)
    gl.glRotatef(-ambiente.angulo, 0, 1, 0)
    gl.glTranslatef(0, -0.8, 0)  # centro observado, ligeiramente acima do piso
    # A luz ambiente evita faces totalmente pretas. A difusa varia com L e com
    # a orientação das faces. Um brilho discreto segue o exemplo Ambiente3D.py.
    intensidade = LUZES[ambiente.luz][1]
    gl.glLightModelfv(gl.GL_LIGHT_MODEL_AMBIENT, (0.20, 0.20, 0.20, 1))
    gl.glLightfv(gl.GL_LIGHT0, gl.GL_AMBIENT, (0, 0, 0, 1))
    gl.glLightfv(gl.GL_LIGHT0, gl.GL_DIFFUSE, (intensidade,) * 3 + (1,))
    gl.glLightfv(gl.GL_LIGHT0, gl.GL_SPECULAR, (intensidade * 0.3,) * 3 + (1,))
    gl.glMaterialfv(gl.GL_FRONT_AND_BACK, gl.GL_SPECULAR, (0.18, 0.18, 0.18, 1))
    gl.glMaterialf(gl.GL_FRONT_AND_BACK, gl.GL_SHININESS, 24)
    # Definida depois da câmera: a luz permanece fixa no mundo, não na tela.
    # O último valor 1 indica uma fonte pontual, posicionada em (2, 8, 5).
    gl.glLightfv(gl.GL_LIGHT0, gl.GL_POSITION, (2, 8, 5, 1))


def desenhar(ambiente, textos):
    from OpenGL import GL as gl
    from desenho import configurar_2d, retangulo, AMARELO, SUAVE

    configurar_3d(ambiente)
    piso_e_paredes()
    estante()
    porta_e_luminarias()
    for posicao, dimensoes, cor in CAIXAS:
        caixa_com_pallet(posicao, dimensoes, cor)

    # A interface usa coordenadas de tela e não recebe iluminação nem participa
    # do teste de profundidade, mantendo as instruções legíveis sobre a cena.
    configurar_2d()
    retangulo(0, 0, 960, 122, (0.035, 0.05, 0.08, 0.94))
    textos.escrever("DEPOSITO 3D", 30, 18, 32)
    textos.escrever(f"L - Luz: {LUZES[ambiente.luz][0]}", 660, 22, 26, AMARELO)
    textos.escrever("Arraste com o botao esquerdo / Setas: girar", 30, 61, 23, SUAVE)
    textos.escrever("+ (=) / -: aproximar e afastar", 30, 90, 23, SUAVE)
    textos.escrever("R - Restaurar camera", 660, 61, 23, SUAVE)
    textos.escrever("Esc - Sair do cenario", 660, 90, 23, SUAVE)
    # A interface usa projeção própria; restabelecemos explicitamente o 3D.
    configurar_3d(ambiente)
