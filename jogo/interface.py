"""Telas do jogo e menu de contexto; nenhuma regra de movimento fica aqui."""

from configuracao import LARGURA, ALTURA
from jogo.logica import ESQUERDA, TOPO, DIREITA, BASE, COLETA, ENTREGA, META_ENTREGAS


def desenhar(jogo, textos):
    # Importação local mantém as regras testáveis só com a biblioteca padrão.
    from desenho import configurar_2d, retangulo, linha, AMARELO, BRANCO, SUAVE

    # Desenhar apenas consulta o estado: não move objetos nem altera as regras.
    # Primeiro vêm o fundo e o cabeçalho, que ocupa uma faixa fora do tabuleiro.
    configurar_2d()
    retangulo(0, 0, LARGURA, ALTURA, (0.045, 0.065, 0.10))
    textos.escrever("DESAFIO DAS CAIXAS", 40, 26, 30, BRANCO)
    textos.escrever(f"Pontos: {jogo.pontos:05d}   |   Vidas: {jogo.vidas}", 555, 28, 28, AMARELO)
    textos.escrever("Setas / WASD: mover    P: pausar    Botao direito: menu", 40, 77, 23, SUAVE)
    textos.escrever(f"Entregas: {jogo.entregas}/{META_ENTREGAS}", 40, 113, 24, AMARELO)
    objetivo = "Leve a entrega" if jogo.carregando else "Busque uma encomenda"
    textos.escrever(objetivo, 270, 113, 24, BRANCO)
    textos.escrever(f"Nivel {jogo.nivel} | Caixas: {len(jogo.caixas)}", 700, 113, 24, AMARELO)

    # Um retângulo maior sob o piso cria a borda; linhas espaçadas formam a grade.
    retangulo(ESQUERDA - 3, TOPO - 3, DIREITA - ESQUERDA + 6, BASE - TOPO + 6, SUAVE)
    retangulo(ESQUERDA, TOPO, DIREITA - ESQUERDA, BASE - TOPO, (0.12, 0.16, 0.20))
    for x in range(ESQUERDA + 40, DIREITA, 40):
        linha(x, TOPO, x, BASE, (0.16, 0.20, 0.24))
    for y in range(TOPO + 40, BASE, 40):
        linha(ESQUERDA, y, DIREITA, y, (0.16, 0.20, 0.24))

    # Áreas coloridas são desenhadas antes dos objetos, para ficarem sob o jogador.
    for area, nome, cor in ((COLETA, "COLETA", (0.25, 0.78, 0.43)),
                            (ENTREGA, "ENTREGA", AMARELO)):
        retangulo(area.x, area.y, area.largura, area.altura, cor)
        retangulo(area.x + 3, area.y + 3, area.largura - 6, area.altura - 6,
                  tuple(c * 0.25 for c in cor))
        textos.escrever(nome, area.x + 12, area.y + 12, 24, cor)

    # A faixa clara lembra uma fita de embalagem; as letras distinguem as caixas.
    for indice, obstaculo in enumerate(jogo.caixas):
        nome = chr(ord("A") + indice)
        caixa = obstaculo.retangulo
        cor = (0.88, 0.22, 0.20) if nome == "A" else (0.60, 0.36, 0.18)
        retangulo(caixa.x, caixa.y, caixa.largura, caixa.altura, cor)
        retangulo(caixa.x + caixa.largura / 2 - 5, caixa.y, 10, caixa.altura, (0.88, 0.66, 0.39))
        textos.escrever(nome, caixa.x + 9, caixa.y + 8, 22, BRANCO)
    # Azul-claro indica proteção temporária sem esconder o jogador da tela.
    jogador = jogo.jogador
    cor = (0.25, 0.62, 1.0) if jogo.invulneravel <= 0 else (0.65, 0.90, 1.0)
    retangulo(jogador.x, jogador.y, jogador.largura, jogador.altura, cor)
    retangulo(jogador.x + 10, jogador.y + 10, 16, 16, (0.10, 0.28, 0.52))

    # Um único booleano define onde está a encomenda: na coleta ou com o jogador.
    x, y = (jogador.x + 9, jogador.y + 9) if jogo.carregando else (COLETA.x + 53, COLETA.y + 53)
    retangulo(x, y, 18, 18, (0.96, 0.84, 0.63))
    retangulo(x + 7, y, 4, 18, (0.58, 0.35, 0.16))


# O desenho e o teste de clique usam os mesmos retângulos: não há áreas invisíveis.
BOTAO_INICIAR = (330, 510, 300, 68)


def contem(area, ponto):
    x, y, largura, altura = area
    return x <= ponto[0] < x + largura and y <= ponto[1] < y + altura


def home(textos, mouse):
    from desenho import configurar_2d, retangulo, SUAVE, AMARELO
    configurar_2d()
    retangulo(0, 0, LARGURA, ALTURA, (0.045, 0.065, 0.10))
    textos.escrever("DESAFIO DAS CAIXAS", 100, 105, 54)
    textos.escrever("Cinco entregas. Um deposito cada vez mais agitado.", 103, 172, 27, SUAVE)
    textos.escrever("COMO JOGAR", 103, 247, 24, AMARELO)
    regras = (
        "Mova-se com as setas ou WASD; P pausa e retoma.",
        "Busque a encomenda na area verde e leve ate a area amarela.",
        "Cada entrega vale 100 pontos. Complete cinco para vencer.",
        "Voce tem tres vidas. Evite as caixas e suas novas direcoes!",
        "A cada entrega: mais caixas, mais velocidade e trajetorias sorteadas.",
    )
    for i, regra in enumerate(regras):
        textos.escrever(regra, 103, 291 + i * 34, 24, SUAVE)
    verde = (0.30, 0.95, 0.51)
    fundo = (0.10, 0.28, 0.19) if contem(BOTAO_INICIAR, mouse) else (0.07, 0.19, 0.14)
    retangulo(*BOTAO_INICIAR, verde)
    x, y, largura, altura = BOTAO_INICIAR
    retangulo(x + 2, y + 2, largura - 4, altura - 4, fundo)
    textos.escrever("Iniciar", 432, 529, 36, verde)
    textos.escrever("Botao direito: abrir menu  -  Clique fora: fechar", 255, 625, 23, SUAVE)


def situacao(jogo, textos):
    from desenho import retangulo, AMARELO
    if jogo.estado == "jogando":
        return
    mensagens = {"pausado": "Pausado - P para retomar",
                "fim": "Fim de jogo", "vitoria": "Vitoria! Cinco entregas concluidas"}
    retangulo(170, 300, 620, 108, (0.035, 0.05, 0.08, 0.95))
    textos.escrever(mensagens[jogo.estado], 200, 320, 32, AMARELO)
    textos.escrever("Botao direito: reiniciar, voltar a home ou sair", 200, 366, 25)
