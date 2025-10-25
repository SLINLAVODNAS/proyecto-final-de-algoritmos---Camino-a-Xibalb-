# Proyecto Final – Juego en Python
# Nombre: Neils Sandoval
# Juego: Camino a Xibalba
# Fecha: 25/10/2025
# Carrera: Ingeniería en Sistemas

import pygame
import random
import sys

# CONFIGURACIÓN 
ANCHO = 400
ALTO = 600
FPS = 60
GRAVEDAD = 0.4
COLOR_FONDO_CIELO = (135, 206, 235)
COLOR_TIERRA = (34, 139, 34)
COLOR_PLATAFORMA = (0, 255, 0)
COLOR_JUGADOR = (255, 0, 0)
COLOR_MONEDA = (255, 223, 0)

# CLASES 
class Jugador(pygame.sprite.Sprite):
    def __init__(self, plataformas):
        super().__init__()
        self.image = pygame.Surface((50, 50), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, COLOR_JUGADOR, [0, 0, 50, 50])
        self.rect = self.image.get_rect()
        primer_plat = list(plataformas)[0]
        self.rect.midbottom = primer_plat.rect.midtop
        self.vel_y = 0
        self.super_saltos = 0

    def update(self, plataformas):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.rect.x -= 5
        if keys[pygame.K_RIGHT]:
            self.rect.x += 5

        # Solo se gasta 1 super salto por uso, no los 2 a la vez
        if keys[pygame.K_SPACE] and self.super_saltos > 0 and self.vel_y >= 0:
            self.vel_y = -18
            self.super_saltos -= 1

        self.vel_y += GRAVEDAD
        self.rect.y += self.vel_y

        if self.vel_y > 0:
            hits = pygame.sprite.spritecollide(self, plataformas, False)
            for plat in hits:
                if self.rect.bottom <= plat.rect.bottom:
                    self.rect.bottom = plat.rect.top
                    self.vel_y = -10

        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > ANCHO:
            self.rect.right = ANCHO

class Plataforma(pygame.sprite.Sprite):
    def __init__(self, x, y, ancho=100, alto=20):
        super().__init__()
        self.image = pygame.Surface((ancho, alto))
        self.image.fill(COLOR_PLATAFORMA)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class Moneda(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.circle(self.image, COLOR_MONEDA, (10, 10), 10)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

# FUNCIONES 
def crear_plataformas_seguras(cantidad):
    plataformas = pygame.sprite.Group()
    plat0 = Plataforma(ANCHO//2 - 50, ALTO - 50, 100, 20)
    plataformas.add(plat0)
    y_anterior = ALTO - 50
    x_anterior = plat0.rect.x

    SALTO_MAX = 130
    DESPLAZ_H = 120

    for i in range(1, cantidad):
        ancho = random.randint(70, 100)
        y = y_anterior - random.randint(80, SALTO_MAX)
        x_min = max(0, x_anterior - DESPLAZ_H)
        x_max = min(ANCHO - ancho, x_anterior + DESPLAZ_H)
        x = random.randint(x_min, x_max)
        plat = Plataforma(x, y, ancho, 20)
        plataformas.add(plat)
        y_anterior = y
        x_anterior = x
    return plataformas

def crear_monedas(plataformas):
    monedas = pygame.sprite.Group()
    for plat in plataformas:
        if random.random() < 0.4:
            moneda = Moneda(plat.rect.centerx, plat.rect.top - 15)
            monedas.add(moneda)
    return monedas

def mostrar_puntaje(pantalla, puntaje, monedas, super_saltos):
    font = pygame.font.SysFont(None, 36)
    texto = font.render(f"Puntaje: {puntaje}  Monedas: {monedas}  SS: {super_saltos}", True, (0,0,0))
    pantalla.blit(texto, (10,10))

def dibujar_fondo(pantalla):
    pantalla.fill(COLOR_FONDO_CIELO)
    pygame.draw.rect(pantalla, COLOR_TIERRA, (0, ALTO//2, ANCHO, ALTO//2))

def menu(pantalla):
    pantalla.fill(COLOR_FONDO_CIELO)
    font_titulo = pygame.font.SysFont(None, 60)
    texto_titulo = font_titulo.render("Camino a Xibalbá", True, (0, 0, 0))
    rect_titulo = texto_titulo.get_rect(center=(ANCHO // 2, ALTO // 3))
    pantalla.blit(texto_titulo, rect_titulo)

    # Cómo se juega
    font_peq = pygame.font.SysFont(None, 28)
    texto_como = font_peq.render("Izq/Dcha: Mover, ESP: Super Salto", True, (0,0,0))
    pantalla.blit(texto_como, (ANCHO//2 - texto_como.get_width()//2, ALTO//3 + 50))

    texto_jugar = font_peq.render("ENTER: Jugar", True, (0, 0, 0))
    texto_salir = font_peq.render("ESC: Salir", True, (0, 0, 0))
    pantalla.blit(texto_jugar, (ANCHO // 2 - texto_jugar.get_width() // 2, ALTO // 2))
    pantalla.blit(texto_salir, (ANCHO // 2 - texto_salir.get_width() // 2, ALTO // 2 + 50))

    pygame.display.flip()

    esperando = True
    while esperando:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    esperando = False
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

# FUNCIÓN PRINCIPAL 
def main():
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Camino a Xibalbá")
    reloj = pygame.time.Clock()

    menu(pantalla)

    plataformas = crear_plataformas_seguras(6)
    monedas = crear_monedas(plataformas)
    jugador = Jugador(plataformas)

    todos = pygame.sprite.Group()
    todos.add(jugador)
    todos.add(plataformas)
    todos.add(monedas)

    puntaje = 0
    contador_monedas = 0
    corriendo = True

    while corriendo:
        reloj.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        jugador.update(plataformas)

        hits_moneda = pygame.sprite.spritecollide(jugador, monedas, True)
        if hits_moneda:
            contador_monedas += len(hits_moneda)
            if contador_monedas >= 10:
                contador_monedas = 0
                if jugador.super_saltos < 2:
                    jugador.super_saltos += 1

        if jugador.rect.top < ALTO // 3:
            desplazamiento = ALTO // 3 - jugador.rect.top
            jugador.rect.top = ALTO // 3
            for plat in plataformas:
                plat.rect.y += desplazamiento
                if plat.rect.top > ALTO:
                    plat.rect.y = 0
                    plat.rect.x = random.randint(0, ANCHO - plat.rect.width)
                    puntaje += 1
                    if random.random() < 0.4:
                        moneda = Moneda(plat.rect.centerx, plat.rect.top - 15)
                        monedas.add(moneda)

            for moneda in monedas:
                moneda.rect.y += desplazamiento
                if moneda.rect.top > ALTO:
                    moneda.kill()

        dibujar_fondo(pantalla)
        todos = pygame.sprite.Group(jugador, plataformas, monedas)
        todos.draw(pantalla)
        mostrar_puntaje(pantalla, puntaje, contador_monedas, jugador.super_saltos)
        pygame.display.flip()

        if jugador.rect.top > ALTO:
            pantalla.fill(COLOR_FONDO_CIELO)
            font_grande = pygame.font.SysFont(None, 48)
            font_mediana = pygame.font.SysFont(None, 36)

            # Todo centrado en pantalla
            texto_final = "Tu alma vuelve a Xibalbá"
            texto_puntaje = f"Puntaje alcanzado: {puntaje}"
            texto_pregunta = "ENTER: Sí   ESC: No"

            y_inicial = ALTO//3 - 40
            for texto, color, font in [(texto_final, (255,0,0), font_grande), 
                                       (texto_puntaje, (0,0,0), font_mediana), 
                                       (texto_pregunta, (0,0,255), font_mediana)]:
                render = font.render(texto, True, color)
                rect = render.get_rect(center=(ANCHO//2, y_inicial))
                pantalla.blit(render, rect)
                y_inicial += 60

            pygame.display.flip()

            esperando = True
            while esperando:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_RETURN:
                            esperando = False
                            main()
                            return
                        elif event.key == pygame.K_ESCAPE:
                            pygame.quit()
                            sys.exit()

if __name__ == '__main__':
    main()
