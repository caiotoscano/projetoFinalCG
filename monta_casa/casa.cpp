#include <GL/freeglut.h>
#include <stdio.h>

bool bichinhos[5] = { true, true, true, true };
GLfloat passoB = 0.0f;
GLfloat passoXB = 7.0f;
GLfloat passoN = 0.0f;
GLfloat alturaJanela = 520.0f;
GLfloat larguraJanela = 520.0f;
GLfloat larguraNave = 40.0f;
GLfloat larguraBicho = 40.0f;
GLfloat passoXNave = 5.0f;
GLfloat centroNave = 0.0f;
GLfloat win;
GLfloat alturaTiro = 50.0f;
GLfloat passoYTiro = 20.0f;
GLfloat xTexto, yTexto;
GLfloat acertos = 0;

bool disparando = false;
GLfloat inicioB[5];
GLfloat finalB[5];
GLfloat tiroCor[3] = { 1, 1, 0 };

int INICIO = 0;
int ANDAMENTO = 1;
int PAUSADO = 2;
int ENCERRA = 3;
int ESTADO = INICIO;
char texto[] = "SCORE ";
int score = 0;
void init(void) {
	glClearColor(0.0f, 0.0f, 0.0f, 1.0f);
	gluOrtho2D(0.0f, 520.0f, 0.0f, 520.0f);
}

void desenhaNave(void) {
	if (disparando == false) {
		centroNave = (passoN + 15);
	}

	glBegin(GL_POLYGON);
	glColor3f(0.229f, 0.56f, 0.56f);
	glVertex2i(passoN + 0, 20);
	glVertex2i(passoN + 10, 20);
	glVertex2i(passoN + 10, 10);
	glVertex2i(passoN + 0, 10);
	glEnd();

	glBegin(GL_POLYGON);
	glColor3f(0.229f, 0.56f, 0.56f);
	glVertex2i(passoN + 30, 20);
	glVertex2i(passoN + 40, 20);
	glVertex2i(passoN + 40, 10);
	glVertex2i(passoN + 30, 10);
	glEnd();

	glBegin(GL_POLYGON);
	glColor3f(0.229f, 0.56f, 0.56f);
	glVertex2i(passoN + 5, 30);
	glVertex2i(passoN + 35, 30);
	glVertex2i(passoN + 35, 20);
	glVertex2i(passoN + 5, 20);
	glEnd();

	glBegin(GL_POLYGON);
	glColor3f(0.229f, 0.56f, 0.56f);
	glVertex2i(passoN + 10, 30);
	glVertex2i(passoN + 30, 30);
	glVertex2i(passoN + 30, 40);
	glVertex2i(passoN + 10, 40);
	glEnd();

	glBegin(GL_POLYGON);
	glColor3f(0.229f, 0.56f, 0.56f);
	glVertex2i(passoN + 15, 40);
	glVertex2i(passoN + 25, 40);
	glVertex2i(passoN + 25, 50);
	glVertex2i(passoN + 15, 50);
	glEnd();

	// DESENHA TIRO
	glBegin(GL_POLYGON);
	if (disparando == true) {
		glColor3f(tiroCor[0], tiroCor[1], tiroCor[2]);
	} else {
		glColor3f(0, 0, 0);
	}
	glVertex2i(centroNave, alturaTiro + 10);
	glVertex2i(centroNave + 10, alturaTiro + 10);
	glVertex2i(centroNave + 10, alturaTiro);
	glVertex2i(centroNave, alturaTiro);
	glEnd();

}

void desenhaBichinho(void) {
	int red[5] = { 1, 0, 0, 4, 1 };
	int green[5] = { 0, 1, 0, 3, 0 };
	int blue[5] = { 0, 0, 1, 4, 1 };

	int cB = 0;
	int x = 0;

	while (cB < 5) {
		inicioB[cB] = x + passoB-5;
		finalB[cB] = x + passoB + 25;

		if (bichinhos[cB] == false) {
			red[cB] = 0;
			green[cB] = 0;
			blue[cB] = 0;
		}

		// DESENHA PERNA ESQUERDA
		glBegin(GL_POLYGON);
		glColor3f(red[cB], green[cB], blue[cB]);
		glVertex2i(x + passoB + 0, 460);
		glVertex2i(x + passoB + 10, 460);
		glVertex2i(x + passoB + 10, 450);
		glVertex2i(x + passoB + 0, 450);
		glEnd();

		// DESENHA PERNA DIREITA
		glBegin(GL_POLYGON);
		glColor3f(red[cB], green[cB], blue[cB]);
		glVertex2i(x + passoB + 20, 460);
		glVertex2i(x + passoB + 30, 460);
		glVertex2i(x + passoB + 30, 450);
		glVertex2i(x + passoB + 20, 450);
		glEnd();

		// DESENHA CORPO
		glBegin(GL_POLYGON);
		glColor3f(red[cB], green[cB], blue[cB]);
		glVertex2i(x + passoB + 0, 460);
		glVertex2i(x + passoB + 30, 460);
		glVertex2i(x + passoB + 30, 480);
		glVertex2i(x + passoB + 0, 480);
		glEnd();

		// DESENHA CABECA
		glBegin(GL_POLYGON);
		glColor3f(red[cB], green[cB], blue[cB]);
		glVertex2i(x + passoB + 5, 460);
		glVertex2i(x + passoB + 25, 460);
		glVertex2i(x + passoB + 25, 490);
		glVertex2i(x + passoB + 5, 490);
		glEnd();

		x += 55;
		cB += 1;
	}
}

void desenhaObstaculo(void){
	// DESENHA OBSTACULO
	glBegin(GL_POLYGON);
	glColor3f(1, 0,1);
	glVertex2i(190, 250);
	glVertex2i(300, 250);
	glVertex2i(300, 280);
	glVertex2i(190, 280);
	glEnd();
}

void DesenhaTexto(char *string) { // Desenha um texto na janela GLUT
	glPushMatrix();
	// Posição no universo onde o texto será colocado
	glRasterPos2f(xTexto, yTexto);
	// Exibe caracter a caracter
	while (*string)
		glutBitmapCharacter(GLUT_BITMAP_TIMES_ROMAN_10, *string++);
	glPopMatrix();
}

void desenhaCenario(void) {
	glMatrixMode(GL_PROJECTION);
	glLoadIdentity();
	glClear(GL_COLOR_BUFFER_BIT);
	glColor3f(1.0f, 0.0f, 0.0f);

	if (ESTADO == ANDAMENTO && acertos != 4) {
		desenhaBichinho();
		desenhaNave();
		desenhaObstaculo();
		sprintf(texto, "Score %d", score);
		xTexto = 10;
		yTexto = 500;
		DesenhaTexto( texto);
	} else if (ESTADO == INICIO) {
		passoB = 0.0f;
		passoN = 0.0f;
		alturaTiro = 50.0f;
		desenhaBichinho();
		desenhaNave();
		desenhaObstaculo();
		ESTADO = ANDAMENTO;
		xTexto = 10;
		yTexto = 500;
		sprintf(texto, "Score %d", score);
		DesenhaTexto( texto);
	} else if (ESTADO == ENCERRA) {
		passoB = 0.0f;
		passoN = 0.0f;
		alturaTiro = 50.0f;
		score = 0;
		bichinhos[0] = true;
		bichinhos[1] = true;
		bichinhos[2] = true;
		bichinhos[3] = true;
		xTexto = 220;
		yTexto = 250;
		DesenhaTexto("ENCERRADO");
	}else if (ESTADO == PAUSADO){
		xTexto = 220;
		yTexto = 250;
		DesenhaTexto("PAUSADO");
	}else{
		acertos = 0;
		ESTADO = ENCERRA;
		sprintf(texto, "FIM DE JOGO - SCORE %d", score);
		xTexto = 180;
		yTexto = 250;
		DesenhaTexto(texto);
		glColor3f(1.0f,1.0f,1.0f);
		glutSwapBuffers();
		int c = 0;
		while(c < 900000000){
			c+=1;
		}
	}

	glColor3f(1.0f,1.0f,1.0f);
	glutSwapBuffers();
}
bool acertouBichinho(void) {
	int contador = 0;
	while (contador < 5) {
		if (centroNave >= inicioB[contador] && centroNave <= finalB[contador] && bichinhos[contador]== true) {
			bichinhos[contador] = false;
			score += 100;
			acertos +=1;

			return true;
		}
		contador += 1;
	}

	return false;
}
void moveBichinhos(int value) {
	if (passoB > larguraJanela - (200) || passoB < 0) {
		passoXB = -passoXB;
	}

	passoB += passoXB;

	glutPostRedisplay();
	glutTimerFunc(40, moveBichinhos, 1);
}

void acertouObstaculo(void){
	if (centroNave >= 190 && centroNave <= 300){
		score -= 100;
		tiroCor[0] = 0;
		tiroCor[1] = 0;
		tiroCor[2] = 0;
		alturaTiro = 50.0f;
		disparando = false;
	}
}
void tiro(int value) {

	alturaTiro += passoYTiro;
	if (alturaTiro >= 450 && disparando == true) {
		tiroCor[0] = 0;
		tiroCor[1] = 0;
		tiroCor[2] = 0;
		alturaTiro = 50.0f;
		acertouBichinho();
		disparando = false;
	}else if (alturaTiro == 250 ){
		acertouObstaculo();
	}
	if (disparando == true) {
		glutPostRedisplay();
		glutTimerFunc(40, tiro, 1);
	} else {
		glutPostRedisplay();
	}
}
void moveBichinhos(int key, int x1, int y1) {

	if (key == GLUT_KEY_UP) {
		if (disparando == false) {
			disparando = true;
			tiroCor[0] = 1;
			tiroCor[1] = 1;
			tiroCor[2] = 0;
			glutTimerFunc(40, tiro, 1);
		}
	}

	if (key == GLUT_KEY_LEFT && passoN > 0) {
		passoN -= passoXNave;
	}

	if (key == GLUT_KEY_RIGHT && passoN < larguraJanela - larguraNave) {
		passoN += passoXNave;
	}

	glutPostRedisplay();
}

void menuPrincipal(int op) // Gerenciamento do menu principal
		{
	ESTADO = op;
	glutPostRedisplay();
}

void criaMenu() // Criação do Menu
{
	int menu;
	menu = glutCreateMenu(menuPrincipal);
	glutAddMenuEntry("PAUSAR", PAUSADO);
	glutAddMenuEntry("INICIAR", INICIO);
	glutAddMenuEntry("ENCERRAR", ENCERRA);

	glutAttachMenu(GLUT_RIGHT_BUTTON);
}
void gerenciaMouse(int button, int state, int x, int y) {
	if (button == GLUT_RIGHT_BUTTON)
		if (state == GLUT_DOWN)
			criaMenu();
	glutPostRedisplay();
}
int main(int argc, char** argv) {
	glutInit(&argc, argv);
	glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB);
	glClearColor(0.0f, 0.0f, 0.0f, 1.0f);
	win=150.0f;
	glutInitWindowSize(350, 300);
	glutInitWindowPosition(10, 10);
	glutCreateWindow("Jogo");
	glutDisplayFunc(desenhaCenario);
	glutSpecialFunc(moveBichinhos);
	glutMouseFunc(gerenciaMouse);
	glutTimerFunc(40, moveBichinhos, 1);
	//glutMouseFunc(move);
	init();
	glutMainLoop();
	return 1;
}
