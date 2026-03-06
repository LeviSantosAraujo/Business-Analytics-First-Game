import pygame
import random
import math
import numpy as np
from enum import Enum

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (52, 152, 219)
GREEN = (46, 204, 113)
RED = (231, 76, 60)
YELLOW = (241, 196, 15)
PURPLE = (155, 89, 182)
ORANGE = (230, 126, 34)
GRAY = (149, 165, 166)
DARK_GRAY = (52, 73, 94)
LIGHT_BLUE = (174, 214, 241)

class GameState(Enum):
    MENU = 1
    PLAYING = 2
    PAUSED = 3
    GAME_OVER = 4

class Particle:
    def __init__(self, x, y, color, velocity, lifetime):
        self.x = x
        self.y = y
        self.color = color
        self.vx, self.vy = velocity
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = random.randint(2, 6)
        
    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.lifetime -= dt
        self.vy += 200 * dt  # Gravity
        
    def draw(self, screen):
        if self.lifetime > 0:
            alpha = self.lifetime / self.max_lifetime
            size = int(self.size * alpha)
            if size > 0:
                pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), size)

class DataNode:
    def __init__(self, x, y, data_type, value):
        self.x = x
        self.y = y
        self.data_type = data_type
        self.value = value
        self.radius = 20
        self.collected = False
        self.float_offset = random.uniform(0, math.pi * 2)
        self.pulse_time = 0
        
        # Colors based on data type
        self.colors = {
            'sales': GREEN,
            'customer': BLUE,
            'market': PURPLE,
            'financial': YELLOW
        }
        
    def update(self, dt):
        self.pulse_time += dt
        self.float_offset += dt * 2
        
    def draw(self, screen):
        if not self.collected:
            # Floating animation
            float_y = self.y + math.sin(self.float_offset) * 5
            
            # Pulsing effect
            pulse = 1 + math.sin(self.pulse_time * 3) * 0.2
            current_radius = int(self.radius * pulse)
            
            # Glow effect
            for i in range(3):
                alpha = 50 - i * 15
                glow_radius = current_radius + i * 5
                glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
                color = (*self.colors[self.data_type], alpha)
                pygame.draw.circle(glow_surface, color, (glow_radius, glow_radius), glow_radius)
                screen.blit(glow_surface, (self.x - glow_radius, float_y - glow_radius))
            
            # Main circle
            pygame.draw.circle(screen, self.colors[self.data_type], (int(self.x), int(float_y)), current_radius)
            pygame.draw.circle(screen, WHITE, (int(self.x), int(float_y)), current_radius, 2)
            
            # Icon
            font = pygame.font.Font(None, 20)
            icons = {'sales': '$', 'customer': '👤', 'market': '📊', 'financial': '📈'}
            text = font.render(self.data_type[0].upper(), True, WHITE)
            text_rect = text.get_rect(center=(int(self.x), int(float_y)))
            screen.blit(text, text_rect)

class Enemy:
    def __init__(self, x, y, enemy_type):
        self.x = x
        self.y = y
        self.enemy_type = enemy_type
        self.hp = 30 if enemy_type == 'bad_data' else 50 if enemy_type == 'outlier' else 70
        self.max_hp = self.hp
        self.speed = 50 if enemy_type == 'bad_data' else 40 if enemy_type == 'outlier' else 30
        self.radius = 25
        self.direction = random.uniform(0, math.pi * 2)
        self.animation_time = 0
        
        self.colors = {
            'bad_data': RED,
            'outlier': ORANGE,
            'corruption': PURPLE
        }
        
    def update(self, dt, player_x, player_y):
        self.animation_time += dt
        
        # Move towards player
        dx = player_x - self.x
        dy = player_y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > 0:
            dx /= distance
            dy /= distance
            self.x += dx * self.speed * dt
            self.y += dy * self.speed * dt
    
    def draw(self, screen):
        # Animated enemy
        wobble = math.sin(self.animation_time * 5) * 3
        
        # Shadow
        pygame.draw.ellipse(screen, (0, 0, 0, 50), 
                          (self.x - self.radius + 5, self.y - self.radius + 5 + wobble, 
                           self.radius * 2, self.radius))
        
        # Main body
        pygame.draw.circle(screen, self.colors[self.enemy_type], 
                         (int(self.x), int(self.y + wobble)), self.radius)
        
        # Evil eyes
        eye_offset = 8
        pygame.draw.circle(screen, WHITE, 
                         (int(self.x - eye_offset), int(self.y - 5 + wobble)), 5)
        pygame.draw.circle(screen, WHITE, 
                         (int(self.x + eye_offset), int(self.y - 5 + wobble)), 5)
        pygame.draw.circle(screen, BLACK, 
                         (int(self.x - eye_offset), int(self.y - 5 + wobble)), 2)
        pygame.draw.circle(screen, BLACK, 
                         (int(self.x + eye_offset), int(self.y - 5 + wobble)), 2)
        
        # HP bar
        bar_width = 40
        bar_height = 4
        bar_x = self.x - bar_width // 2
        bar_y = self.y - self.radius - 10
        
        pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
        hp_width = int(bar_width * (self.hp / self.max_hp))
        pygame.draw.rect(screen, GREEN, (bar_x, bar_y, hp_width, bar_height))

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 20
        self.speed = 200
        self.hp = 100
        self.max_hp = 100
        self.analytics_power = 10
        self.score = 0
        self.animation_time = 0
        self.facing_right = True
        
    def update(self, dt, keys):
        self.animation_time += dt
        
        # Movement
        dx = dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -self.speed * dt
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = self.speed * dt
            self.facing_right = True
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -self.speed * dt
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = self.speed * dt
            
        self.x += dx
        self.y += dy
        
        # Keep player on screen
        self.x = max(self.radius, min(SCREEN_WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(SCREEN_HEIGHT - self.radius, self.y))
        
    def draw(self, screen):
        # Animated hero
        bounce = abs(math.sin(self.animation_time * 3)) * 3
        
        # Shadow
        pygame.draw.ellipse(screen, (0, 0, 0, 50), 
                          (self.x - self.radius + 3, self.y - self.radius + 8, 
                           self.radius * 2, self.radius // 2))
        
        # Main body
        pygame.draw.circle(screen, BLUE, (int(self.x), int(self.y - bounce)), self.radius)
        
        # Cape
        cape_points = [
            (self.x - 15 if self.facing_right else self.x + 15, self.y),
            (self.x - 25 if self.facing_right else self.x + 25, self.y + 20),
            (self.x - 20 if self.facing_right else self.x + 20, self.y + 30),
            (self.x - 10 if self.facing_right else self.x + 10, self.y + 15)
        ]
        pygame.draw.polygon(screen, RED, cape_points)
        
        # Eyes
        eye_offset = 6
        pygame.draw.circle(screen, WHITE, 
                         (int(self.x - eye_offset), int(self.y - 5 - bounce)), 4)
        pygame.draw.circle(screen, WHITE, 
                         (int(self.x + eye_offset), int(self.y - 5 - bounce)), 4)
        
        # Power aura
        if self.analytics_power > 10:
            for i in range(3):
                alpha = 30 - i * 10
                aura_radius = self.radius + 5 + i * 3
                aura_surface = pygame.Surface((aura_radius * 2, aura_radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(aura_surface, (*LIGHT_BLUE, alpha), 
                                 (aura_radius, aura_radius), aura_radius, 2)
                screen.blit(aura_surface, (self.x - aura_radius, self.y - bounce - aura_radius))

class AnalyticsGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Business Analytics Hero")
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState.MENU
        
        # Game objects
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.data_nodes = []
        self.enemies = []
        self.particles = []
        
        # Timers
        self.spawn_timer = 0
        self.game_time = 0
        
        # Fonts
        self.title_font = pygame.font.Font(None, 72)
        self.ui_font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
    def spawn_data_node(self):
        x = random.randint(50, SCREEN_WIDTH - 50)
        y = random.randint(50, SCREEN_HEIGHT - 50)
        data_type = random.choice(['sales', 'customer', 'market', 'financial'])
        value = random.randint(10, 50)
        self.data_nodes.append(DataNode(x, y, data_type, value))
        
    def spawn_enemy(self):
        x = random.choice([50, SCREEN_WIDTH - 50])
        y = random.randint(50, SCREEN_HEIGHT - 50)
        enemy_type = random.choice(['bad_data', 'outlier', 'corruption'])
        self.enemies.append(Enemy(x, y, enemy_type))
        
    def create_explosion(self, x, y, color):
        for _ in range(20):
            velocity = (random.uniform(-200, 200), random.uniform(-300, -100))
            lifetime = random.uniform(0.5, 1.5)
            self.particles.append(Particle(x, y, color, velocity, lifetime))
            
    def check_collisions(self):
        # Player vs Data Nodes
        for node in self.data_nodes[:]:
            if not node.collected:
                dist = math.sqrt((self.player.x - node.x)**2 + (self.player.y - node.y)**2)
                if dist < self.player.radius + node.radius:
                    node.collected = True
                    self.player.score += node.value
                    self.player.analytics_power += 1
                    self.create_explosion(node.x, node.y, node.colors[node.data_type])
                    self.data_nodes.remove(node)
                    
        # Player vs Enemies
        for enemy in self.enemies[:]:
            dist = math.sqrt((self.player.x - enemy.x)**2 + (self.player.y - enemy.y)**2)
            if dist < self.player.radius + enemy.radius:
                # Battle!
                damage = self.player.analytics_power
                enemy.hp -= damage
                self.create_explosion(enemy.x, enemy.y, enemy.colors[enemy.enemy_type])
                
                if enemy.hp <= 0:
                    self.player.score += 100
                    self.enemies.remove(enemy)
                    self.create_explosion(enemy.x, enemy.y, YELLOW)
                else:
                    self.player.hp -= 10
                    
    def draw_ui(self):
        # Score
        score_text = self.ui_font.render(f"Score: {self.player.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # HP Bar
        bar_width = 200
        bar_height = 20
        bar_x = 10
        bar_y = 50
        pygame.draw.rect(self.screen, RED, (bar_x, bar_y, bar_width, bar_height))
        hp_width = int(bar_width * (self.player.hp / self.player.max_hp))
        pygame.draw.rect(self.screen, GREEN, (bar_x, bar_y, hp_width, bar_height))
        hp_text = self.small_font.render(f"HP: {self.player.hp}/{self.player.max_hp}", True, WHITE)
        self.screen.blit(hp_text, (bar_x + 5, bar_y))
        
        # Analytics Power
        power_text = self.ui_font.render(f"Analytics Power: {self.player.analytics_power}", True, LIGHT_BLUE)
        self.screen.blit(power_text, (10, 80))
        
    def draw_menu(self):
        self.screen.fill(DARK_GRAY)
        
        # Title
        title = self.title_font.render("Business Analytics Hero", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title, title_rect)
        
        # Subtitle
        subtitle = self.ui_font.render("Collect data, defeat corruption, become an analytics master!", True, LIGHT_BLUE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 220))
        self.screen.blit(subtitle, subtitle_rect)
        
        # Instructions
        instructions = [
            "Use WASD or Arrow Keys to move",
            "Collect data nodes to increase your power",
            "Defeat enemies with your analytics skills",
            "Survive as long as possible!",
            "",
            "Press SPACE to start",
            "Press ESC to quit"
        ]
        
        y_offset = 300
        for instruction in instructions:
            text = self.small_font.render(instruction, True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 30
            
    def draw_game_over(self):
        # Darken screen
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Game Over text
        game_over_text = self.title_font.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(game_over_text, game_over_rect)
        
        # Final score
        score_text = self.ui_font.render(f"Final Score: {self.player.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(score_text, score_rect)
        
        # Restart instruction
        restart_text = self.small_font.render("Press SPACE to play again or ESC to quit", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
        self.screen.blit(restart_text, restart_rect)
        
    def reset_game(self):
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.data_nodes = []
        self.enemies = []
        self.particles = []
        self.game_time = 0
        self.spawn_timer = 0
        
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == GameState.PLAYING:
                            self.state = GameState.PAUSED
                        else:
                            self.running = False
                    elif event.key == pygame.K_SPACE:
                        if self.state == GameState.MENU:
                            self.state = GameState.PLAYING
                            self.reset_game()
                        elif self.state == GameState.GAME_OVER:
                            self.state = GameState.PLAYING
                            self.reset_game()
                    elif event.key == pygame.K_p:
                        if self.state == GameState.PAUSED:
                            self.state = GameState.PLAYING
                            
            # Update game logic
            if self.state == GameState.PLAYING:
                keys = pygame.key.get_pressed()
                self.player.update(dt, keys)
                
                # Update game objects
                for node in self.data_nodes:
                    node.update(dt)
                    
                for enemy in self.enemies:
                    enemy.update(dt, self.player.x, self.player.y)
                    
                # Update particles
                for particle in self.particles[:]:
                    particle.update(dt)
                    if particle.lifetime <= 0:
                        self.particles.remove(particle)
                        
                # Spawn new objects
                self.spawn_timer += dt
                if self.spawn_timer > 2.0:
                    self.spawn_timer = 0
                    if random.random() < 0.7:
                        self.spawn_data_node()
                    if random.random() < 0.3:
                        self.spawn_enemy()
                        
                # Check collisions
                self.check_collisions()
                
                # Check game over
                if self.player.hp <= 0:
                    self.state = GameState.GAME_OVER
                    
                self.game_time += dt
                
            # Draw everything
            if self.state == GameState.MENU:
                self.draw_menu()
            elif self.state == GameState.PLAYING:
                # Background
                self.screen.fill(DARK_GRAY)
                
                # Grid pattern
                for x in range(0, SCREEN_WIDTH, 50):
                    pygame.draw.line(self.screen, (40, 50, 60), (x, 0), (x, SCREEN_HEIGHT), 1)
                for y in range(0, SCREEN_HEIGHT, 50):
                    pygame.draw.line(self.screen, (40, 50, 60), (0, y), (SCREEN_WIDTH, y), 1)
                
                # Game objects
                for node in self.data_nodes:
                    node.draw(self.screen)
                    
                for enemy in self.enemies:
                    enemy.draw(self.screen)
                    
                self.player.draw(self.screen)
                
                for particle in self.particles:
                    particle.draw(self.screen)
                    
                self.draw_ui()
                
            elif self.state == GameState.PAUSED:
                # Draw game in background
                self.screen.fill(DARK_GRAY)
                for node in self.data_nodes:
                    node.draw(self.screen)
                for enemy in self.enemies:
                    enemy.draw(self.screen)
                self.player.draw(self.screen)
                self.draw_ui()
                
                # Pause overlay
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
                overlay.set_alpha(128)
                overlay.fill(BLACK)
                self.screen.blit(overlay, (0, 0))
                
                pause_text = self.title_font.render("PAUSED", True, WHITE)
                pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                self.screen.blit(pause_text, pause_rect)
                
                resume_text = self.small_font.render("Press P to resume or ESC to quit", True, WHITE)
                resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
                self.screen.blit(resume_text, resume_rect)
                
            elif self.state == GameState.GAME_OVER:
                # Draw game in background
                self.screen.fill(DARK_GRAY)
                for node in self.data_nodes:
                    node.draw(self.screen)
                for enemy in self.enemies:
                    enemy.draw(self.screen)
                self.player.draw(self.screen)
                self.draw_ui()
                
                self.draw_game_over()
                
            pygame.display.flip()
            
        pygame.quit()

if __name__ == "__main__":
    game = AnalyticsGame()
    game.run()
