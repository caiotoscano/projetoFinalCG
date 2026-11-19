"""Menu GLUT, seguindo criaMenu() do exemplo monta_casa/casa.cpp."""

from OpenGL import GLUT as glut


def criar_menu(acao, estado):
    menu = glut.glutCreateMenu(acao)
    glut.glutAddMenuEntry(b"Iniciar / Reiniciar", 0)
    glut.glutAddMenuEntry(b"Voltar para a home", 1)
    glut.glutAddMenuEntry(b"Sair", 2)
    glut.glutAttachMenu(glut.GLUT_RIGHT_BUTTON)
    # GLUT avisa quando o menu abre/fecha. Isso congela o jogo durante a escolha.
    glut.glutMenuStatusFunc(estado)
    return menu
