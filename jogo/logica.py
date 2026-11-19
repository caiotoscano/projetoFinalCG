"""Regras do Desafio das Caixas; importar este módulo não exige OpenGL."""

from random import choice
from configuracao import LARGURA, ALTURA

# Medidas em pixels. A área jogável começa abaixo do cabeçalho da interface.
# Velocidades são em pixels/segundo; os temporizadores usam segundos.
ESQUERDA, TOPO, DIREITA, BASE = 40, 155, 920, 675
TAMANHO_JOGADOR = 36
VELOCIDADE_JOGADOR = 260.0
VIDAS_INICIAIS = 3
PONTOS_POR_ENTREGA = 100
META_ENTREGAS = 5
TEMPO_INVULNERAVEL = 1.0
DT_MAXIMO = 0.05
# Cada entrega aumenta a velocidade em 15% da velocidade inicial, até +60%.
# O jogador continua com a mesma velocidade e a partida ainda tem cinco entregas.
AUMENTO_POR_NIVEL = 0.15
REAPARECIMENTOS = ((95, 580), (820, 580), (95, 400))

# Uma caixa extra por nível: (retângulo, eixo, velocidade inicial, limites).
# As trajetórias inteiras ficam fora da coleta, entrega e reaparecimentos.
# O eixo indica a trajetória original; as fases acrescentam movimento transversal.
CAIXAS_EXTRAS = (
    ((230, 335, 62, 54), "x", 125.0, 230, 735),
    ((640, 310, 58, 58), "y", 110.0, 310, 475),
    ((735, 465, 64, 54), "x", -130.0, 230, 735),
    ((300, 510, 54, 54), "y", -105.0, 300, 510),
)


class Retangulo:
    # (x, y) é o canto superior esquerdo. Guardamos apenas os quatro valores.
    def __init__(self, x, y, largura, altura):
        self.x, self.y = x, y
        self.largura, self.altura = largura, altura

    def __eq__(self, outro):
        return isinstance(outro, Retangulo) and vars(self) == vars(outro)


# Estas áreas fixas são usadas tanto na detecção de entrada quanto no desenho.
COLETA = Retangulo(60, 175, 125, 95)
ENTREGA = Retangulo(775, 555, 125, 100)


class Caixa:
    def __init__(self, retangulo, eixo, velocidade, minimo, maximo):
        self.retangulo = retangulo
        self.eixo = eixo
        self.velocidade = velocidade
        self.minimo, self.maximo = minimo, maximo
        # O segundo eixo entra após a primeira entrega.
        self.velocidade_transversal = 0.0
        self.limites_transversais = ()

    def __eq__(self, outra):
        return isinstance(outra, Caixa) and vars(self) == vars(outra)

    @property
    def rapidez(self):
        # Teorema de Pitágoras: comprimento do vetor de velocidade.
        return (self.velocidade ** 2 + self.velocidade_transversal ** 2) ** 0.5


def direcoes_do_nivel(nivel):
    # Pares (horizontal, vertical) descrevem as inclinações de um quadrante.
    # As raízes abaixo representam os ângulos de 15 e 22,5 graus exatamente,
    # sem importar outra biblioteca. Cada vetor é normalizado antes de usar.
    inclinacao_15 = 2 - 3 ** 0.5
    inclinacao_22 = 2 ** 0.5 - 1
    quadrante = {
        2: ((1, 1),),
        3: ((1, 0), (1, 1)),
        4: ((1, 0), (1, inclinacao_22), (1, 1), (inclinacao_22, 1)),
        5: ((1, 0), (1, inclinacao_15), (3 ** 0.5, 1),
            (1, 1), (1, 3 ** 0.5), (inclinacao_15, 1)),
    }[nivel]
    direcoes = []
    for x, y in quadrante:
        comprimento = (x * x + y * y) ** 0.5
        x, y = x / comprimento, y / comprimento
        for _ in range(4):
            direcoes.append((x, y))
            x, y = -y, x  # gira 90 graus para alcançar os outros quadrantes
    return direcoes


def refletir(posicao, velocidade, minimo, maximo, dt):
    """Avança e devolve o excesso ao bater na borda, sem perder distância."""
    posicao += velocidade * dt
    if posicao >= maximo:
        return 2 * maximo - posicao, -abs(velocidade)
    if posicao <= minimo:
        return 2 * minimo - posicao, abs(velocidade)
    return posicao, velocidade


def mover_caixa(caixa, dt):
    """A mesma física de reflexão é aplicada separadamente em cada eixo."""
    # getattr/setattr leem e escrevem o atributo indicado pelo nome 'x' ou 'y'.
    # Assim, a mesma conta funciona para os dois eixos.
    posicao, caixa.velocidade = refletir(
        getattr(caixa.retangulo, caixa.eixo), caixa.velocidade, caixa.minimo, caixa.maximo, dt)
    setattr(caixa.retangulo, caixa.eixo, posicao)
    if caixa.limites_transversais:
        outro_eixo = "y" if caixa.eixo == "x" else "x"
        posicao, caixa.velocidade_transversal = refletir(
            getattr(caixa.retangulo, outro_eixo), caixa.velocidade_transversal,
            *caixa.limites_transversais, dt)
        setattr(caixa.retangulo, outro_eixo, posicao)


def sortear_direcao(caixa, nivel, rapidez):
    """Mais ângulos por fase, sem aumentar a rapidez só por andar na diagonal."""
    direcoes = []
    outro_eixo = "y" if caixa.eixo == "x" else "x"
    for vx, vy in direcoes_do_nivel(nivel):
        # Se está exatamente numa borda, já escolhemos um sentido para dentro.
        # Assim o sorteio não é desfeito por uma reflexão no quadro seguinte.
        for eixo, componente, limites in ((caixa.eixo, vx, (caixa.minimo, caixa.maximo)),
                                          (outro_eixo, vy, caixa.limites_transversais)):
            posicao = getattr(caixa.retangulo, eixo)
            if (posicao <= limites[0] and componente < -1e-8) or (posicao >= limites[1] and componente > 1e-8):
                break
        else:
            # O else do for só roda se nenhuma borda rejeitou a direção.
            # Produto escalar perto de 1 significa a mesma direção anterior.
            alinhamento = (vx * caixa.velocidade + vy * caixa.velocidade_transversal) / caixa.rapidez
            if alinhamento < 0.999:
                direcoes.append((vx, vy))
    vx, vy = choice(direcoes)
    caixa.velocidade = vx * rapidez
    caixa.velocidade_transversal = vy * rapidez


def colidem(a, b):
    """AABB: há colisão quando os intervalos se sobrepõem nos DOIS eixos.

    Apenas encostar nas bordas não conta como sobreposição.
    """
    return (a.x < b.x + b.largura and a.x + a.largura > b.x
            and a.y < b.y + b.altura and a.y + a.altura > b.y)


class Jogo:
    # Guarda o estado de uma partida. As regras não dependem de janela ou OpenGL,
    # permitindo exercitar movimento, colisões e resultados nos testes de lógica.
    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        # Centralizar o estado inicial garante que iniciar e reiniciar façam
        # exatamente a mesma coisa, sem reaproveitar dados da partida anterior.
        self.jogador = Retangulo(*REAPARECIMENTOS[0], TAMANHO_JOGADOR, TAMANHO_JOGADOR)
        # A: superior; B: central; C: inferior, começando no sentido oposto a A.
        # Os limites incluem espaço para a caixa inteira, fora das áreas seguras.
        self.caixas = [
            Caixa(Retangulo(230, 230, 82, 62), "x", 155.0, 230, 735),
            Caixa(Retangulo(450, 335, 70, 70), "y", 115.0, 335, 465),
            Caixa(Retangulo(660, 565, 82, 62), "x", -145.0, 230, 660),
        ]
        self.vidas = VIDAS_INICIAIS
        self.entregas = 0
        self.nivel = 1
        self.carregando = False
        self.invulneravel = 0.0
        self.estado = "jogando"

    @property
    def pontos(self):
        # É um valor calculado, acessado como jogo.pontos. Não guardamos um segundo
        # contador que poderia ficar diferente do número de entregas realizadas.
        return self.entregas * PONTOS_POR_ENTREGA

    def alternar_pausa(self):
        # Vitória e derrota não voltam ao jogo por esta função: exigem reinício.
        if self.estado == "jogando":
            self.estado = "pausado"
        elif self.estado == "pausado":
            self.estado = "jogando"

    def aumentar_dificuldade(self):
        """Avança apenas após uma entrega, sem mudar posições ou física."""
        if self.nivel >= META_ENTREGAS:
            return
        anterior = 1 + AUMENTO_POR_NIVEL * (self.nivel - 1)
        novo = 1 + AUMENTO_POR_NIVEL * self.nivel
        dados, eixo, velocidade, minimo, maximo = CAIXAS_EXTRAS[self.nivel - 1]
        self.caixas.append(Caixa(Retangulo(*dados), eixo, velocidade * anterior, minimo, maximo))
        self.nivel += 1
        for indice, caixa in enumerate(self.caixas):
            # Faixas deixam coleta, entrega e reaparecimentos livres. Os limites
            # incluem as posições anteriores: mudar de fase nunca teleporta caixas.
            if caixa.eixo == "y":
                caixa.limites_transversais = (230, 750 - caixa.retangulo.largura)
            elif indice == 0:
                caixa.limites_transversais = (190, 315 - caixa.retangulo.altura)
            elif indice == 2:
                caixa.limites_transversais = (545, 655 - caixa.retangulo.altura)
            else:
                caixa.limites_transversais = (310, 535 - caixa.retangulo.altura)
            sortear_direcao(caixa, self.nivel, caixa.rapidez * novo / anterior)

    def reaparecer(self):
        # Testamos a área inteira do jogador contra a posição atual de cada caixa.
        # A primeira candidata livre é escolhida; não dependemos só da posição inicial.
        for x, y in REAPARECIMENTOS:
            candidato = Retangulo(x, y, TAMANHO_JOGADOR, TAMANHO_JOGADOR)
            if not any(colidem(candidato, caixa.retangulo) for caixa in self.caixas):
                self.jogador = candidato
                return
        # A faixa de baixo à esquerda fica fora de todas as trajetórias.
        raise RuntimeError("Nenhuma posição de reaparecimento livre no cenário.")

    def atualizar(self, dt, horizontal=0, vertical=0):
        # Este retorno congela TODA a simulação na pausa, vitória e derrota,
        # inclusive invulnerabilidade e interações nas áreas de coleta/entrega.
        if self.estado != "jogando":
            return
        # Protege contra intervalos enormes após uma interrupção e impede
        # que o contador de invulnerabilidade fique negativo.
        dt = max(0.0, min(dt, DT_MAXIMO))
        self.invulneravel = max(0.0, self.invulneravel - dt)

        # Normalização: a diagonal tem o mesmo módulo de velocidade dos eixos.
        modulo = (horizontal ** 2 + vertical ** 2) ** 0.5
        if modulo:
            self.jogador.x += horizontal / modulo * VELOCIDADE_JOGADOR * dt
            self.jogador.y += vertical / modulo * VELOCIDADE_JOGADOR * dt
        # Limitamos o canto superior esquerdo descontando o tamanho do jogador,
        # para que nem a borda direita nem a inferior ultrapassem o tabuleiro.
        self.jogador.x = max(ESQUERDA, min(self.jogador.x, DIREITA - self.jogador.largura))
        self.jogador.y = max(TOPO, min(self.jogador.y, BASE - self.jogador.altura))

        for caixa in self.caixas:
            mover_caixa(caixa, dt)

        # Usamos as posições já atualizadas. any reúne todas as caixas em uma
        # única decisão de dano: mesmo tocando duas, perde-se só uma vida no quadro.
        if self.invulneravel <= 0 and any(
                colidem(self.jogador, caixa.retangulo) for caixa in self.caixas):
            self.vidas -= 1
            self.carregando = False  # a encomenda volta à coleta; entregas permanecem
            self.reaparecer()
            self.invulneravel = TEMPO_INVULNERAVEL
            if self.vidas == 0:
                self.estado = "fim"
            return  # Não coletar nem entregar no quadro em que houve dano.

        # A coleta só ocorre com as mãos vazias. Após entregar, carregando vira
        # False: permanecer na entrega não pode gerar novos pontos sem outra coleta.
        if not self.carregando and colidem(self.jogador, COLETA):
            self.carregando = True
        elif self.carregando and colidem(self.jogador, ENTREGA):
            self.carregando = False
            self.entregas += 1
            if self.entregas == META_ENTREGAS:
                self.estado = "vitoria"
            else:
                # A entrega é uma área segura: a nova caixa nunca nasce sobre
                # o jogador. Dano e pausa não fazem a dificuldade avançar.
                self.aumentar_dificuldade()
