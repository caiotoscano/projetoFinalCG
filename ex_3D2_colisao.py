from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import sys

global angle, fAspect, x1, xstep,y1,ystep
global windowWidth,windowHeight,rsize,posy,posz
x1=0.0
xstep=2.0
rsize=15.0
y1=0.0
ystep=4.0
posy=100;posz=200;posx=0
def Desenha():
    global x1
    glClear(GL_COLOR_BUFFER_BIT)
    glColor3f(0.0, 0.0, 1.0)
    # Desenha o teapot com a cor corrente (wire-frame)
    glPushMatrix()
    glTranslatef(x1,y1,0.0)
    glRotated(0.0, 0.0, 1.0, 0.0)
    glutWireTeapot(rsize)
    glPopMatrix()
    
    glPushMatrix()
    glColor3f(1.0, 0.0, 0.0)
    glRotated(x1, 0.0, 1.0, 0.0)
    glTranslatef(20.0,0.0,0.0)
    glutSolidTeapot(25.0)
    glPopMatrix()
##
##    glPushMatrix()
##    glColor3f(0.0, 1.0, 0.0)
##    glTranslatef(20.0,50.0,0.0)
##    glScaled(0.5, 0.5, 0.5);
##    glutWireTeapot(25.0)
##    glPopMatrix()
##
    glPushMatrix()
    glColor3f(1.0, 0.0, 0.0)
    glTranslatef(-60.0,50.0,0.0)
    glutSolidCube(25.0)
    glPopMatrix()
    glFlush()

def iluminacao():
    luzAmbiente = [0.2, 0.2, 0.2, 1]
    luzDifusa = [0.5,0.5,0.5, 1];# "cor"
    luzEspecular = [0.5, 0.5, 0.5, 1];# "brilho"
    posicaoLuz = [0,0,1,0];#{ 50.0, 100.0, 20.0, 1.0 }
    # Capacidade de brilho do material
    especularidade = [0.4, 0.4, 0.4, 0.4];
    especMaterial = 50;
    glClearColor(0.0, 0.0, 0.0, 1.0);
    # Habilita o modelo de colorização de Gouraud
    glShadeModel(GL_SMOOTH);
    # Define a refletância do material
    glMaterialfv(GL_FRONT, GL_SPECULAR, especularidade);
    #// Define a concentração do brilho
    glMateriali(GL_FRONT, GL_SHININESS, especMaterial);
    # Ativa o uso da luz ambiente
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, luzAmbiente);
    # Define os parâmetros da luz de número 0
    glLightfv(GL_LIGHT0, GL_AMBIENT, luzAmbiente);
    glLightfv(GL_LIGHT0, GL_DIFFUSE, luzDifusa);
    glLightfv(GL_LIGHT0, GL_SPECULAR, luzEspecular);
    glLightfv(GL_LIGHT0, GL_POSITION, posicaoLuz);
    # Habilita a definição da cor do material a partir da cor corrente
    glEnable(GL_COLOR_MATERIAL);
    glEnable(GL_LIGHTING);#Habilita o uso de iluminação
    glEnable(GL_LIGHT0); # Habilita a luz de número 0
    glEnable(GL_DEPTH_TEST); # Habilita o depth-buffering
    glEnable(GL_NORMALIZE);
    
# Inicializa parâmetros de rendering
def Inicializa():
    global angle,fAspect
    fAspect=1
    glClearColor(0.0, 0.0, 0.0, 1.0)
    angle=45
    iluminacao()

def EspecificaParametrosVisualizacao():
    global angle, fAspect
    global windowWidth,windowHeight,posy,posz,posx
    #Especifica sistema de coordenadas de projeção
    glMatrixMode(GL_PROJECTION);
    glLoadIdentity();
    #Especifica a projeção perspectiva
    gluPerspective(angle,fAspect,0.1,700);
    #Especifica sistema de coordenadas do modelo
    glMatrixMode(GL_MODELVIEW);
    # Inicializa sistema de coordenadas do modelo
    glLoadIdentity();
    glOrtho(0.0, 100, 0.0, 100,50,0)
    #Especifica posição do observador e do alvo
    gluLookAt(0,posy,posz, 0,0,0, 0,1,0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
    
def AlteraTamanhoJanela(w,h):
    global windowWidth,windowHeight
    global fAspect
    if(h == 0):  h = 1                           
    glViewport(0, 0, w, h)
    fAspect = 1#w/h # Calcula a correção de aspecto
    print (fAspect)
    windowHeight = h
    windowWidth = w
    EspecificaParametrosVisualizacao()

#Nesta função tem verificar as bordas por causa do ângulo de visão definido no
#gluLookAt
def Timer(value):
   global windowWidth,windowHeight,x1,xstep,rsize,ystep,y1,posy,posz,fAspect,posx
   # Muda a direção quando chega na borda esquerda ou direita
   if((x1) > (posz-rsize)*fAspect or (x1) < -(posy-rsize)*fAspect):
            xstep = -xstep
##   # Muda a direção quando chega na borda superior ou inferior
   if(y1 > posz-rsize or y1 < -(posy-rsize)*fAspect):
          ystep = -ystep
##          
##   # Verifica as bordas.  Se a window for menor e o 
##   # quadrado sair do volume de visualização 
   if(x1 > posz-rsize):
         x1 = posz-rsize-1
##
   if(y1 > posz-rsize):
         y1 = posz-rsize-1
         print(y1)

   # Move o quadrado
   x1 += xstep
   y1 += ystep
   #print(windowWidth,windowHeight,x1,y1,fAspect,posy,posz,posx)

   # Redesenha o quadrado com as novas coordenadas
   EspecificaParametrosVisualizacao();
   glutPostRedisplay()
   glutTimerFunc(33,Timer, 1)
#Função callback chamada para gerenciar eventos do mouse

def GerenciaMouse(button, state, x, y):
    global angle
    if (button == GLUT_LEFT_BUTTON):
        if (state == GLUT_DOWN):# Zoom-in
            if (angle >= 10): angle -= 5;print(x,y)
    if (button == GLUT_RIGHT_BUTTON):
        if (state == GLUT_DOWN):# Zoom-out
            if (angle <= 130): angle += 5;

    EspecificaParametrosVisualizacao();
    glutPostRedisplay();

#Programa Principal 
def main():
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_SINGLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(400,400)
    glutInitWindowPosition(10,10)
    glutCreateWindow(b"Exemplo de menu e Exibicao de Caracteres")
    glutDisplayFunc(Desenha)
    glutReshapeFunc(AlteraTamanhoJanela)
    glutMouseFunc(GerenciaMouse)
    glutTimerFunc(33, Timer, 1);
    Inicializa()
    glutMainLoop()

main()
