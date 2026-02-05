import pygame
import random
import os
import json
import math
import array

# --- CONFIGURATION ---
WIDTH, HEIGHT = 900, 700
GRID_SIZE = 25
BASE_FPS = 10

# --- THEMES ---
THEMES = {
    "NEON": {"bg": (10, 10, 20), "snake": (0, 255, 150), "food": (255, 0, 100), "ui": (0, 200, 255)},
    "SUNSET": {"bg": (45, 20, 44), "snake": (255, 140, 66), "food": (191, 6, 3), "ui": (255, 239, 159)},
    "CYBER": {"bg": (5, 5, 5), "snake": (255, 0, 255), "food": (0, 255, 255), "ui": (255, 255, 0)}
}

class SnakeGame:
    def __init__(self):
        pygame.init()
        pygame.mixer.init(frequency=44100, size=-16, channels=1)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Snake Pro Aesthetic Max")
        self.clock = pygame.time.Clock()
        
        self.font_title = pygame.font.SysFont("Impact", 70)
        self.font_main = pygame.font.SysFont("Segoe UI", 30, bold=True)
        self.font_small = pygame.font.SysFont("Segoe UI", 20)
        
        self.current_theme = "NEON"
        self.state = "MENU"
        self.high_score = self.load_score()
        
        # --- GENERATE SYNTHETIC SOUNDS ---
        self.sound_eat = self.generate_beep(600, 0.1)  # High pitch pop
        self.sound_fail = self.generate_beep(150, 0.5) # Low pitch thud
        
        self.reset_game()

    def generate_beep(self, frequency, duration):
        """Generates a mathematical beep sound so no external files are needed."""
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        buf = array.array('h', [0] * n_samples)
        for i in range(n_samples):
            t = float(i) / sample_rate
            # Sine wave formula: A * sin(2 * pi * f * t)
            buf[i] = int(16000 * math.sin(2 * math.pi * frequency * t))
        return pygame.mixer.Sound(buf)

    def load_score(self):
        if os.path.exists("save.json"):
            try:
                with open("save.json", "r") as f: return json.load(f).get("hi", 0)
            except: return 0
        return 0

    def reset_game(self):
        self.snake = [(WIDTH//2, HEIGHT//2)]
        self.direction = (GRID_SIZE, 0)
        self.new_direction = self.direction
        self.food = self.spawn_food()
        self.score = 0
        self.fps = BASE_FPS

    def spawn_food(self):
        while True:
            x = random.randrange(0, WIDTH, GRID_SIZE)
            y = random.randrange(0, HEIGHT, GRID_SIZE)
            if (x, y) not in self.snake: return (x, y)

    def draw_text(self, text, font, color, x, y):
        img = font.render(text, True, color)
        rect = img.get_rect(center=(x, y))
        self.screen.blit(img, rect)

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return False
            if event.type == pygame.KEYDOWN:
                if self.state == "MENU":
                    if event.key == pygame.K_SPACE: self.state = "PLAYING"
                    if event.key == pygame.K_t:
                        keys = list(THEMES.keys())
                        self.current_theme = keys[(keys.index(self.current_theme) + 1) % len(keys)]
                
                elif self.state == "PLAYING":
                    # FIXED DIRECTION LOGIC (The 'Right' bug is gone)
                    if event.key == pygame.K_UP and self.direction != (0, GRID_SIZE):
                        self.new_direction = (0, -GRID_SIZE)
                    elif event.key == pygame.K_DOWN and self.direction != (0, -GRID_SIZE):
                        self.new_direction = (0, GRID_SIZE)
                    elif event.key == pygame.K_LEFT and self.direction != (GRID_SIZE, 0):
                        self.new_direction = (-GRID_SIZE, 0)
                    elif event.key == pygame.K_RIGHT and self.direction != (-GRID_SIZE, 0):
                        self.new_direction = (GRID_SIZE, 0)
                    elif event.key == pygame.K_p: self.state = "PAUSED"

                elif self.state in ["PAUSED", "GAMEOVER"]:
                    if event.key == pygame.K_SPACE:
                        if self.state == "GAMEOVER": self.reset_game()
                        self.state = "PLAYING"
        return True

    def update(self):
        if self.state != "PLAYING": return
        self.direction = self.new_direction
        head = (self.snake[0][0] + self.direction[0], self.snake[0][1] + self.direction[1])

        # Collision Check
        if (head[0] < 0 or head[0] >= WIDTH or head[1] < 0 or head[1] >= HEIGHT or head in self.snake):
            self.sound_fail.play()
            self.state = "GAMEOVER"
            if self.score > self.high_score:
                self.high_score = self.score
                with open("save.json", "w") as f: json.dump({"hi": self.high_score}, f)
            return

        self.snake.insert(0, head)
        if head == self.food:
            self.sound_eat.play()
            self.score += 10
            self.fps += 0.4 # SPEED CONTROLLER: Increases as you eat!
            self.food = self.spawn_food()
        else:
            self.snake.pop()

    def draw(self):
        theme = THEMES[self.current_theme]
        self.screen.fill(theme["bg"])

        if self.state == "MENU":
            # Title Glow Effect
            self.draw_text("SNAKE PRO MAX", self.font_title, theme["ui"], WIDTH//2 + 4, HEIGHT//2 - 100 + 4) # Shadow
            self.draw_text("SNAKE PRO MAX", self.font_title, theme["snake"], WIDTH//2, HEIGHT//2 - 100)
            
            self.draw_text("Press [SPACE] to Start", self.font_main, (255,255,255), WIDTH//2, HEIGHT//2)
            self.draw_text(f"Theme: {self.current_theme} (Press 'T')", self.font_small, theme["ui"], WIDTH//2, HEIGHT//2 + 60)
            self.draw_text(f"Best: {self.high_score}", self.font_small, (150,150,150), WIDTH//2, HEIGHT//2 + 100)

        else:
            # Draw Food with a "Halo"
            pygame.draw.circle(self.screen, theme["food"], (self.food[0]+12, self.food[1]+12), 15, 2)
            pygame.draw.circle(self.screen, theme["food"], (self.food[0]+12, self.food[1]+12), 10)

            # Draw 3D Snake
            for i, seg in enumerate(self.snake):
                # Subtle Shadow
                pygame.draw.rect(self.screen, (0,0,0), (seg[0]+4, seg[1]+4, GRID_SIZE-2, GRID_SIZE-2), border_radius=8)
                
                # Gradient Body
                color = theme["snake"]
                if i > 0:
                    color = (max(0, color[0]-20), max(0, color[1]-20), max(0, color[2]-20))
                
                pygame.draw.rect(self.screen, color, (seg[0], seg[1], GRID_SIZE-2, GRID_SIZE-2), border_radius=8)
                
                # Eyes for the head
                if i == 0:
                    eye_color = (255, 255, 255)
                    pygame.draw.circle(self.screen, eye_color, (seg[0]+7, seg[1]+7), 3)
                    pygame.draw.circle(self.screen, eye_color, (seg[0]+18, seg[1]+7), 3)

            # Modern HUD
            self.draw_text(f"SCORE: {self.score}", self.font_small, theme["ui"], 80, 30)
            self.draw_text(f"SPEED: {round(self.fps, 1)}", self.font_small, theme["ui"], 80, 60)

            if self.state == "PAUSED":
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 180))
                self.screen.blit(overlay, (0,0))
                self.draw_text("PAUSED", self.font_title, (255, 255, 255), WIDTH//2, HEIGHT//2)

            if self.state == "GAMEOVER":
                self.draw_text("GAME OVER", self.font_title, theme["food"], WIDTH//2, HEIGHT//2)
                self.draw_text("SPACE TO REPLAY", self.font_main, (255,255,255), WIDTH//2, HEIGHT//2 + 80)

        pygame.display.flip()

    def run(self):
        while self.handle_input():
            self.update()
            self.draw()
            self.clock.tick(int(self.fps))
        pygame.quit()

if __name__ == "__main__":
    game = SnakeGame()
    game.run()