import pygame
import random

# --- COSTANTI ---
WIDTH, HEIGHT = 500, 600
WHITE, RED, BLUE, BLACK, GREEN, GRAY, YELLOW = (255, 255, 255), (200, 0, 0), (0, 0, 200), (0, 0, 0), (0, 200, 0), (100, 100, 100), (255, 255, 0)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Gam6 Version 5.0")
clock = pygame.time.Clock()

font = pygame.font.SysFont(None, 36)
game_over_font = pygame.font.SysFont(None, 72)
title_font = pygame.font.SysFont(None, 80)

high_score = 0

# --- CLASSI ---
class Auto(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 80))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect(center=(WIDTH//2, HEIGHT-70))
        self.speed = 7

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 100:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < WIDTH - 100:
            self.rect.x += self.speed

class Ostacolo(pygame.sprite.Sprite):
    def __init__(self, speed):
        super().__init__()
        self.image = pygame.Surface((50, 80))
        self.image.fill(RED)
        self.rect = self.image.get_rect(topleft=(random.randint(100, WIDTH-150), -100))
        self.speed = speed

    def update(self):
        self.rect.y += self.speed

# --- NUOVA CLASSE POWER-UP (STELLA SCUDO) ---
class PowerUp(pygame.sprite.Sprite):
    def __init__(self, speed):
        super().__init__()
        self.image = pygame.Surface((30, 30))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect(topleft=(random.randint(110, WIDTH-140), -100))
        self.speed = speed

    def update(self):
        self.rect.y += self.speed

# --- NUOVO MENÙ DIFFICOLTÀ ---
def select_difficulty():
    while True:
        screen.fill(BLACK)
        txt = title_font.render("DIFFICOLTÀ", True, WHITE)
        screen.blit(txt, (WIDTH//2 - 180, 100))

        # Bottoni: (Testo, Y, Colore, Velocità Iniziale, Spawn Rate)
        diffs = [
            ("Facile", 250, GREEN, 4, 40),
            ("Media", 330, YELLOW, 7, 25),
            ("Difficile", 410, RED, 10, 15)
        ]
        
        rects = []
        for text, y, color, s, r in diffs:
            rct = pygame.draw.rect(screen, color, (WIDTH//2 - 100, y, 200, 50))
            rects.append((rct, s, r))
            surf = font.render(text, True, BLACK)
            screen.blit(surf, (WIDTH//2 - 40, y + 10))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); return
            if event.type == pygame.MOUSEBUTTONDOWN:
                for rct, s, r in rects:
                    if rct.collidepoint(event.pos):
                        return s, r  # Ritorna velocità e spawn rate

# --- MENÙ PRINCIPALE ---
def main_menu():
    global high_score
    while True:
        screen.fill(BLACK)
        title_text = title_font.render("GAME /IO!", True, GREEN)
        screen.blit(title_text, (WIDTH//2 - 150, HEIGHT//2 - 200))

        buttons = [("Gioca", HEIGHT//2 - 40, GREEN), ("Istruzioni", HEIGHT//2 + 40, BLUE), ("Esci", HEIGHT//2 + 120, RED)]
        button_rects = []
        for text, y, color in buttons:
            rect = pygame.draw.rect(screen, color, (WIDTH//2 - 100, y, 200, 50))
            button_rects.append(rect)
            txt_surf = font.render(text, True, WHITE)
            screen.blit(txt_surf, (WIDTH//2 - 40 if text != "Istruzioni" else WIDTH//2 - 60, y + 10))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); return
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = event.pos
                if button_rects[0].collidepoint(pos):
                    speed, spawn = select_difficulty()
                    game_loop(speed, spawn)
                if button_rects[1].collidepoint(pos): instructions_screen()
                if button_rects[2].collidepoint(pos): pygame.quit(); return

def instructions_screen():
    showing = True
    while showing:
        screen.fill(BLACK)
        instr_title = game_over_font.render("ISTRUZIONI", True, GREEN)
        screen.blit(instr_title, (WIDTH//2 - 150, 80))
        lines = ["Frecce per muoverti.", "Evita i blocchi rossi.", "Prendi le stelle gialle (Scudo)!", "ESC per tornare."]
        for i, line in enumerate(lines):
            screen.blit(font.render(line, True, WHITE), (50, 200 + i*50))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: showing = False

# --- GAME LOOP ---
def game_loop(start_speed, spawn_rate):
    global high_score
    player = Auto()
    all_sprites = pygame.sprite.Group(player)
    obstacles = pygame.sprite.Group()
    powerups = pygame.sprite.Group()  # Gruppo per i potenziamenti
    
    score = 0
    obs_speed = start_speed
    running = True

    # Variabili per gestire lo scudo di invincibilità
    shield_active = False
    shield_timer = 0

    while running:
        clock.tick(60)
        screen.fill(GRAY)
        pygame.draw.rect(screen, BLACK, (100, 0, 300, HEIGHT)) 
        for i in range(0, HEIGHT, 40): 
            pygame.draw.rect(screen, WHITE, (WIDTH//2 - 5, i, 10, 20))

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); return

        all_sprites.update()

        # Spawn ostacoli
        if random.randint(1, spawn_rate) == 1:
            new_obs = Ostacolo(obs_speed)
            all_sprites.add(new_obs)
            obstacles.add(new_obs)

        # Spawn casuale Power-Up (Stella Scudo)
        if random.randint(1, 300) == 1:
            new_pw = PowerUp(obs_speed)
            all_sprites.add(new_pw)
            powerups.add(new_pw)

        # Gestione scudo a tempo (5 secondi = 300 frame a 60 FPS)
        if shield_active:
            player.image.fill(YELLOW) # Auto diventa gialla se protetta
            shield_timer -= 1
            if shield_timer <= 0:
                shield_active = False
                player.image.fill(BLUE) # Torna blu allo scadere dello scudo
        else:
            player.image.fill(BLUE)

        for o in list(obstacles):
            if o.rect.top > HEIGHT:
                score += 1
                o.kill()
                if score % 5 == 0:
                    obs_speed += 0.5 # Aumento velocità più bilanciato

        # Gestione uscita schermo power-up
        for p in list(powerups):
            if p.rect.top > HEIGHT:
                p.kill()

        # Collisione con i power-up (Stella)
        if pygame.sprite.spritecollide(player, powerups, True):
            shield_active = True
            shield_timer = 300 # Durata dello scudo in frame (300 = 5 secondi)

        # Collisione con gli ostacoli (gestita in base allo scudo)
        if pygame.sprite.spritecollide(player, obstacles, False):
            if shield_active:
                # Se lo scudo è attivo, distruggiamo l'ostacolo toccato senza morire
                for o in pygame.sprite.spritecollide(player, obstacles, True):
                    pass
            else:
                running = False

        all_sprites.draw(screen)
        
        # Testi a schermo (Punteggio e stato dello scudo)
        score_surf = font.render(f"Punteggio: {score}", True, WHITE)
        screen.blit(score_surf, (10, 10))

        if shield_active:
            shield_surf = font.render(f"SCUDO: {shield_timer // 60 + 1}s", True, YELLOW)
            screen.blit(shield_surf, (10, 50))

        pygame.display.flip()

    if score > high_score: high_score = score
    game_over_screen(score)

def game_over_screen(score):
    while True:
        screen.fill(BLACK)
        over_text = game_over_font.render("GAME OVER", True, RED)
        res_text = font.render(f"Punti: {score}  Record: {high_score}", True, WHITE)
        screen.blit(over_text, (WIDTH//2 - 150, HEIGHT//2 - 50))
        screen.blit(res_text, (WIDTH//2 - 120, HEIGHT//2 + 30))
        btn = pygame.draw.rect(screen, GREEN, (WIDTH//2 - 100, HEIGHT//2 + 100, 200, 50))
        screen.blit(font.render("Menu", True, WHITE), (WIDTH//2 - 40, HEIGHT//2 + 110))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); return
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn.collidepoint(event.pos): return

if __name__ == "__main__":
    main_menu()