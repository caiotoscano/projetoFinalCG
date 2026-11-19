# Depósito: Desafio das Caixas

Projeto de Computação Gráfica em Python, OpenGL, GLU e GLUT, separado em duas aplicações:

- **`jogo/`**: jogo 2D com home, botão verde **Iniciar**, regras e menu de contexto aberto pelo botão direito do mouse.
- **`cenario_3d/`**: depósito 3D independente, com o ambiente, a câmera e a iluminação preservados.

A seleção inicial entre 2D e 3D foi removida. `main.py` abre diretamente a home do jogo. O cenário é aberto por outro comando.

![Home do jogo](capturas/home.png)

## Executar

Na pasta raiz `ProjetoFinal`, usando o ambiente virtual já instalado:

```bash
# Jogo: abre a home com regras e Iniciar
.venv/bin/python main.py

# Cenário 3D: abre diretamente o depósito
.venv/bin/python -m cenario_3d
```

Também é possível iniciar o jogo com `.venv/bin/python -m jogo`. Os comandos com `-m` são executados na raiz do projeto, não dentro das subpastas.

Para uma instalação nova no macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
# Para abrir o cenário, execute: python -m cenario_3d
```

A única dependência Python da aplicação é **PyOpenGL 3.1.10**, que fornece `OpenGL.GL`, `OpenGL.GLU` e `OpenGL.GLUT`. Os únicos módulos da biblioteca padrão importados pela aplicação são `sys` e `random`, presentes nos exemplos. Os demais imports apontam para arquivos deste projeto.

A janela, o teclado, o mouse, os textos e o menu usam GLUT. Pygame e AppKit/PyObjC foram retirados do código e de `requirements.txt`; a ponte PyObjC adicionada anteriormente foi desinstalada do ambiente virtual.

Assim como os arquivos-base, é necessário ter OpenGL/GLU e a biblioteca nativa GLUT disponíveis. No macOS desta máquina, usamos a GLUT do sistema. Em Windows/Linux, use FreeGLUT compatível com seu Python e driver. A aplicação não adiciona outra biblioteca gráfica, integração com APIs do sistema, fontes externas ou modelos.

## Como jogar

Clique em **Iniciar**, escrito em verde na home. Mova o quadrado azul com as setas ou WASD, entre na coleta verde e leve a encomenda à entrega amarela. As interações são automáticas. Cada entrega vale 100 pontos; cinco entregas vencem a partida.

Você começa com três vidas. Uma colisão remove uma vida, devolve a encomenda à coleta e reposiciona o jogador em um ponto livre, protegido por um segundo. Pontuação, entregas e nível são preservados. Não há pontos por tempo ou por permanecer na entrega sem encomenda.

A física do jogador continua igual: 260 pixels por segundo, diagonal normalizada, limites da área e colisões AABB. As caixas mantêm o movimento por tempo e a reflexão nas bordas; nas novas fases essa mesma conta passa a atuar em dois eixos.

### Home e menu do botão direito

O botão direito abre o **menu da própria GLUT**, criado da mesma forma que `criaMenu()` em `monta_casa/casa.cpp`:

```python
menu = glutCreateMenu(acao_menu)
glutAddMenuEntry(b"Iniciar / Reiniciar", 0)
glutAddMenuEntry(b"Voltar para a home", 1)
glutAddMenuEntry(b"Sair", 2)
glutAttachMenu(GLUT_RIGHT_BUTTON)
```

A biblioteca cuida da aparência e da seleção. Não há uma caixa de opções desenhada à mão nem uma integração adicional para construir o menu. Clique na opção desejada; clique fora ou use Esc para cancelar conforme a implementação GLUT.

| Opção | Resultado |
| --- | --- |
| Iniciar / Reiniciar | Começa uma partida nova no nível 1, com três vidas e zero pontos |
| Voltar para a home | Retorna à tela com regras e o botão Iniciar |
| Sair | Encerra a aplicação |

A GLUT posiciona e apresenta o menu. Enquanto está aberto, toda a simulação fica congelada. Clique fora dele ou pressione Esc para fechar. Uma pausa manual permanece ativa após fechar o menu.

| Controle do jogo | Ação |
| --- | --- |
| Setas / WASD | Mover, inclusive na diagonal |
| P | Pausar ou retomar |
| Botão direito | Abrir a caixa de menu |
| Esc, com o menu aberto | Cancelar o menu |
| Enter na home | Atalho para Iniciar |
| Fechar a janela | Sair |

Ao ocultar/minimizar a janela, a partida pausa; retome com P. Vitória e derrota congelam o jogo e mostram uma mensagem. Use o mesmo menu de contexto para reiniciar, voltar à home ou sair. Os antigos menus por teclas 1/2 e os painéis com listas de atalhos foram removidos.

O menu está em `jogo/menu.py`. `glutMenuStatusFunc` informa quando ele abre e fecha; durante esse intervalo a simulação fica congelada.

## Progressão e direções aleatórias

A cada uma das quatro primeiras entregas, uma nova caixa entra, a velocidade aumenta e **cada caixa sorteia uma nova direção**, sem mudar de posição instantaneamente.

| Nível | Entregas concluídas | Caixas | Velocidade relativa à inicial | Direções disponíveis no sorteio |
| --- | --- | --- | --- | --- |
| 1 | 0 | 3 | 1,00 | Trajetórias originais horizontais/vertical |
| 2 | 1 | 4 | 1,15 | 4 diagonais |
| 3 | 2 | 5 | 1,30 | 8 direções, intervalos de 45° |
| 4 | 3 | 6 | 1,45 | 16 direções, intervalos de 22,5° |
| 5 | 4 | 7 | 1,60 | 24 direções, intervalos de 15° |

O sorteio descarta a direção atual e, quando uma caixa está encostada numa borda, descarta sentidos que apontam para fora. Por isso uma caixa pode ter menos opções naquele instante. O sorteio acontece na troca de fase; durante a fase, o movimento é contínuo e as bordas refletem a trajetória. Não há mudanças aleatórias a cada quadro.

`direcoes_do_nivel` monta vetores a partir de pares de componentes e os gira entre os quatro quadrantes. A normalização usa Pitágoras, `(x*x + y*y) ** 0.5`, sem importar `math`. A rapidez total é o comprimento do vetor: a diagonal não ganha velocidade extra. `mover_caixa` aplica `refletir` em cada eixo e devolve a distância que ultrapassou a borda, mantendo a física original.

As caixas percorrem regiões delimitadas que deixam coleta, entrega e pontos de reaparecimento livres. As novas caixas surgem fora da entrega, onde o jogador está ao mudar de fase. O limite de `dt` continua em 0,05 segundo. O nível 5 limita a velocidade a 160% da inicial; a quinta entrega encerra a partida. Reiniciar remove caixas extras e restaura as três trajetórias iniciais.

Os sorteios normais variam entre partidas. Os testes substituem apenas a escolha aleatória por geradores com sementes conhecidas para comparar movimentos a diferentes taxas de quadros.

![Nível 5](capturas/nivel_5.png)

## Cenário 3D

O cenário mantém as cinco caixas principais sobre pallets, fitas, etiquetas, estante com embalagens, piso em lajes, faixas de segurança, porta de carga e luminárias decorativas. A geometria não foi alterada nesta reorganização.

| Controle do cenário | Ação |
| --- | --- |
| Arrastar com botão esquerdo / setas | Girar a câmera |
| + ou = / - | Aproximar e afastar; rodinha também disponível com FreeGLUT |
| L | Alternar luz média, forte e fraca |
| R | Restaurar a câmera, mantendo a luz escolhida |
| Esc / fechar a janela | Encerrar o cenário |

O cenário abre diretamente, sem menu de seleção. Não participa da partida 2D.

![Depósito 3D](capturas/deposito_3d_media.png)

## Organização do código

```text
ProjetoFinal/
├── main.py                 # Atalho para a home do jogo
├── jogo/
│   ├── __main__.py          # Entrada: python -m jogo
│   ├── main.py              # Eventos, cliques e estado da interface
│   ├── logica.py            # Física, colisões, entregas e sorteio de direções
│   ├── interface.py         # Tabuleiro e home em OpenGL
│   └── menu.py               # CreateMenu / AddMenuEntry / AttachMenu da GLUT
├── cenario_3d/
│   ├── __main__.py          # Entrada: python -m cenario_3d
│   ├── main.py              # Controles e execução do cenário
│   └── ambiente.py          # Geometria, câmera e iluminação preservadas
├── configuracao.py          # Dimensões da janela
├── janela.py                # Criação do contexto e loop compartilhados
├── desenho.py               # Primitivas OpenGL e fontes da GLUT
├── tests/                   # Lógica, áreas clicáveis e integração gráfica
└── capturas/                # Imagens da verificação gráfica
```

As duas aplicações compartilham apenas os utilitários da raiz. O cenário não importa regras do jogo, e o jogo não importa o cenário. Nenhum módulo de aplicação abre uma janela ao ser importado.

`janela.py` registra callbacks GLUT para desenho, teclado, mouse e redimensionamento. `glutIdleFunc` atualiza a simulação em intervalos de aproximadamente 16 ms; `glutGet(GLUT_ELAPSED_TIME)` fornece o tempo real entre atualizações. O callback ocioso é removido antes de destruir a janela, evitando que um temporizador pendente tente acessar o contexto OpenGL após Sair. O movimento continua em unidades por segundo, com o mesmo limite de `dt`. No macOS, `glutCheckLoop` permite encerrar o loop após Sair; em FreeGLUT, usamos `glutMainLoop` e `glutLeaveMainLoop`.

`jogo/interface.py` usa o mesmo retângulo para desenhar e detectar cliques no botão Iniciar. A tela não altera regras nem posições. `jogo/menu.py` cria as três opções pela GLUT. `glutMenuStatusFunc` congela a partida e descarta o intervalo do menu ao retomar.

`desenho.py` usa `glRasterPos2f` e `glutBitmapCharacter` com a familia `GLUT_BITMAP_TIMES_ROMAN`, como `monta_casa/casa.cpp`. A GLUT oferece os tamanhos 10 e 24 pixels dessa fonte; a interface usa 24 pixels para manter as instrucoes legiveis. Os textos exibidos no jogo e no cenario 3D usam apenas caracteres ASCII. O desenho passa cada caractere diretamente a GLUT, sem substituir acentos ou outros sinais na string. A janela continua com o tabuleiro logico de 960 x 720.

### Base nos arquivos adicionados

Os materiais de referência foram preservados sem alterações:

- **`Ambiente3D.py`**: montagem de objetos e estantes com translação/escala, isolamento por `glPushMatrix`/`glPopMatrix`, perspectiva e luz ambiente, difusa e especular. Fundamenta as funções de construção do depósito em `cenario_3d/ambiente.py`.
- **`ex_3D2_colisao.py`**: deslocamento por temporizador e troca do sinal do passo nas bordas. O jogo mantém esse princípio em `refletir`, usando velocidade por segundo e `dt`; as diagonais combinam duas reflexões independentes.
- **`monta_casa/casa.cpp`**: apesar do nome, contém um jogo de nave e alvos, com pontuação, estados e menu aberto pelo botão direito. O menu de contexto segue essa interação, usando as mesmas funções `glutCreateMenu`, `glutAddMenuEntry` e `glutAttachMenu(GLUT_RIGHT_BUTTON)` no projeto atual.

### Conceitos do 3D

O cubo base possui seis faces com normais para fora. Translação e escala transformam esse cubo em embalagens, ripas e prateleiras. O parâmetro `base` posiciona objetos sobre outros; salvar/restaurar a matriz impede que a transformação de um objeto afete o seguinte.

`gluPerspective` produz a perspectiva. A câmera orbital conserva o enquadramento anterior usando `glTranslatef` e `glRotatef`, como os exemplos, sem precisar importar funções trigonométricas. A elevação varia de 12° a 75° e a distância de 10 a 27 unidades.

A iluminação usa normais, luz ambiente de 0,20, uma fonte pontual com intensidade difusa de 0,22/0,55/0,95 e brilho especular discreto. `GL_NORMALIZE` corrige as normais após escalas não uniformes. As luminárias são decorativas; a fonte real continua sendo `GL_LIGHT0`.

O teste de profundidade resolve o que está à frente. As paredes são planos orientados para dentro; vistas por trás, suas faces são descartadas para mostrar o interior. A interface usa projeção ortográfica e desativa luz/profundidade antes de desenhar textos.

## Verificação

Testes sem janela, usando somente a biblioteca padrão:

```bash
python -m unittest discover -s tests -v
```

Integração com contexto OpenGL real, eventos de mouse/teclado simulados e capturas:

```bash
python tests/verificar_grafico.py
```

O teste gráfico abre uma janela temporária e atualiza as imagens em `capturas/`. Execute sem a opção `-O`, pois usa `assert`.

Validação desta revisão em 19/11/2026: 24 testes de lógica/interface/importações aprovados; integração com contexto GLUT/OpenGL real aprovada no macOS, Apple M4 e Python 3.9.6. As capturas da home, jogo e cenário foram conferidas visualmente. O menu foi aberto com clique real do botão direito e a opção Sair fechou o processo com código 0 e sem erro de contexto.

`tests/test_bibliotecas.py` impede imports fora da lista dos exemplos no código das aplicações. Os arquivos de teste usam módulos adicionais da biblioteca padrão apenas para executar verificações e salvar capturas PNG; eles não são importados ao jogar.

## Limites atuais

- Caixas não colidem entre si e podem cruzar suas trajetórias. Os sorteios acontecem por fase, sem perseguição ao jogador.
- Colisões são discretas por quadro. Velocidades e `dt` são limitados; aumentos muito grandes exigiriam rever essa detecção.
- O 3D continua estático, sem colisão de câmera ou sombras projetadas. R restaura o enquadramento inicial.
- A GLUT clássica do macOS não fornece o callback de rodinha; nessa implementação o zoom usa +/= e -.
- O tabuleiro lógico permanece em 960 × 720; o viewport mantém a proporção ao redimensionar. Windows/Linux e outros drivers não foram verificados nesta máquina. A aparência do menu depende da implementação GLUT.
- Sem interface gráfica compatível com OpenGL tradicional, a janela pode não abrir; os testes de lógica continuam disponíveis.
- Não há persistência de partida. Iniciar/reiniciar começa novamente no nível 1.
