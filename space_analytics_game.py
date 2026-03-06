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
CYAN = (26, 188, 156)
PINK = (255, 107, 129)

class GameState(Enum):
    MENU = 1
    PLAYING = 2
    PAUSED = 3
    GAME_OVER = 4

class Star:
    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(0, SCREEN_HEIGHT)
        self.size = random.uniform(0.5, 2)
        self.speed = self.size * 0.5
        self.brightness = random.randint(100, 255)
        
    def update(self, dt):
        self.y += self.speed
        if self.y > SCREEN_HEIGHT:
            self.y = -10
            self.x = random.randint(0, SCREEN_WIDTH)
            
    def draw(self, screen):
        color = (self.brightness, self.brightness, self.brightness)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), int(self.size))

class Projectile:
    def __init__(self, x, y, angle, damage, color, speed=500):
        self.x = x
        self.y = y
        self.angle = angle
        self.damage = damage
        self.color = color
        self.speed = speed
        self.radius = 4
        self.lifetime = 2.0
        self.trail = []
        
    def update(self, dt):
        self.x += math.cos(self.angle) * self.speed * dt
        self.y += math.sin(self.angle) * self.speed * dt
        self.lifetime -= dt
        
        # Add to trail
        self.trail.append((self.x, self.y))
        if len(self.trail) > 10:
            self.trail.pop(0)
            
    def draw(self, screen):
        # Draw trail
        for i, pos in enumerate(self.trail):
            alpha = i / len(self.trail)
            size = int(self.radius * alpha)
            if size > 0:
                pygame.draw.circle(screen, self.color, (int(pos[0]), int(pos[1])), size)
        
        # Draw projectile with glow
        for i in range(3):
            alpha = 100 - i * 30
            glow_radius = self.radius + i * 2
            glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            color_with_alpha = (*self.color, alpha)
            pygame.draw.circle(glow_surface, color_with_alpha, (glow_radius, glow_radius), glow_radius)
            screen.blit(glow_surface, (self.x - glow_radius, self.y - glow_radius))
        
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

class PowerUp:
    def __init__(self, x, y, power_type):
        self.x = x
        self.y = y
        self.power_type = power_type
        self.radius = 15
        self.collected = False
        self.float_offset = random.uniform(0, math.pi * 2)
        self.pulse_time = 0
        
        # Power-up types and colors
        self.power_data = {
            'rapid_fire': {'color': YELLOW, 'symbol': '⚡', 'duration': 5.0},
            'triple_shot': {'color': CYAN, 'symbol': '▲', 'duration': 4.0},
            'laser': {'color': PINK, 'symbol': '━', 'duration': 3.0},
            'shield': {'color': GREEN, 'symbol': '◉', 'duration': 6.0}
        }
        
    def update(self, dt):
        self.pulse_time += dt
        self.float_offset += dt * 2
        
    def draw(self, screen):
        if not self.collected:
            # Floating animation
            float_y = self.y + math.sin(self.float_offset) * 5
            
            # Pulsing effect
            pulse = 1 + math.sin(self.pulse_time * 4) * 0.3
            current_radius = int(self.radius * pulse)
            
            # Glow effect
            color = self.power_data[self.power_type]['color']
            for i in range(3):
                alpha = 60 - i * 20
                glow_radius = current_radius + i * 4
                glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(glow_surface, (*color, alpha), (glow_radius, glow_radius), glow_radius)
                screen.blit(glow_surface, (self.x - glow_radius, float_y - glow_radius))
            
            # Main circle
            pygame.draw.circle(screen, color, (int(self.x), int(float_y)), current_radius)
            pygame.draw.circle(screen, WHITE, (int(self.x), int(float_y)), current_radius, 2)
            
            # Symbol
            font = pygame.font.Font(None, 20)
            symbol = self.power_data[self.power_type]['symbol']
            text = font.render(symbol, True, WHITE)
            text_rect = text.get_rect(center=(int(self.x), int(float_y)))
            screen.blit(text, text_rect)

class SpaceEnemy:
    def __init__(self, x, y, enemy_type):
        self.x = x
        self.y = y
        self.enemy_type = enemy_type
        self.hp = 20 if enemy_type == 'drone' else 40 if enemy_type == 'fighter' else 80
        self.max_hp = self.hp
        self.speed = 80 if enemy_type == 'drone' else 60 if enemy_type == 'fighter' else 40
        self.radius = 15 if enemy_type == 'drone' else 20 if enemy_type == 'fighter' else 30
        self.angle = random.uniform(0, math.pi * 2)
        self.shoot_cooldown = 0
        self.animation_time = 0
        
        self.colors = {
            'drone': ORANGE,
            'fighter': RED,
            'battleship': PURPLE
        }
        
    def update(self, dt, player_x, player_y):
        self.animation_time += dt
        self.shoot_cooldown = max(0, self.shoot_cooldown - dt)
        
        # Move towards player
        dx = player_x - self.x
        dy = player_y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > 100:  # Keep some distance
            if distance > 0:
                dx /= distance
                dy /= distance
                self.x += dx * self.speed * dt
                self.y += dy * self.speed * dt
        
        self.angle = math.atan2(dy, dx)
        
    def can_shoot(self):
        return self.shoot_cooldown <= 0
        
    def shoot(self):
        self.shoot_cooldown = 2.0 if self.enemy_type == 'drone' else 1.5 if self.enemy_type == 'fighter' else 1.0
        return Projectile(self.x, self.y, self.angle, 10, self.colors[self.enemy_type], 300)
    
    def draw(self, screen):
        # Ship design based on type
        if self.enemy_type == 'drone':
            # Triangle ship
            points = [
                (self.x + math.cos(self.angle) * self.radius, 
                 self.y + math.sin(self.angle) * self.radius),
                (self.x + math.cos(self.angle + 2.5) * self.radius, 
                 self.y + math.sin(self.angle + 2.5) * self.radius),
                (self.x + math.cos(self.angle - 2.5) * self.radius, 
                 self.y + math.sin(self.angle - 2.5) * self.radius)
            ]
            pygame.draw.polygon(screen, self.colors[self.enemy_type], points)
            
        elif self.enemy_type == 'fighter':
            # Diamond shape
            points = [
                (self.x + math.cos(self.angle) * self.radius, 
                 self.y + math.sin(self.angle) * self.radius),
                (self.x + math.cos(self.angle + 1.57) * self.radius * 0.7, 
                 self.y + math.sin(self.angle + 1.57) * self.radius * 0.7),
                (self.x + math.cos(self.angle + 3.14) * self.radius * 0.5, 
                 self.y + math.sin(self.angle + 3.14) * self.radius * 0.5),
                (self.x + math.cos(self.angle - 1.57) * self.radius * 0.7, 
                 self.y + math.sin(self.angle - 1.57) * self.radius * 0.7)
            ]
            pygame.draw.polygon(screen, self.colors[self.enemy_type], points)
            
        else:  # battleship
            # Hexagon shape
            points = []
            for i in range(6):
                angle = self.angle + (i * math.pi / 3)
                px = self.x + math.cos(angle) * self.radius
                py = self.y + math.sin(angle) * self.radius
                points.append((px, py))
            pygame.draw.polygon(screen, self.colors[self.enemy_type], points)
        
        # Engine glow
        engine_x = self.x - math.cos(self.angle) * self.radius * 0.8
        engine_y = self.y - math.sin(self.angle) * self.radius * 0.8
        pygame.draw.circle(screen, CYAN, (int(engine_x), int(engine_y)), 5)
        
        # HP bar
        if self.hp < self.max_hp:
            bar_width = 40
            bar_height = 4
            bar_x = self.x - bar_width // 2
            bar_y = self.y - self.radius - 10
            pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
            hp_width = int(bar_width * (self.hp / self.max_hp))
            pygame.draw.rect(screen, GREEN, (bar_x, bar_y, hp_width, bar_height))

class SpacePlayer:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 18
        self.speed = 250
        self.hp = 100
        self.max_hp = 100
        self.angle = -math.pi / 2  # Facing up
        self.score = 0
        self.animation_time = 0
        
        # Shooting mechanics
        self.can_shoot = False
        self.shoot_cooldown = 0
        self.fire_rate = 0.2  # Seconds between shots
        self.bullet_damage = 15
        
        # Power-ups
        self.active_powerups = {}
        self.shield_active = False
        
    def update(self, dt, keys):
        self.animation_time += dt
        self.shoot_cooldown = max(0, self.shoot_cooldown - dt)
        
        # Movement
        dx = dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -self.speed * dt
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = self.speed * dt
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -self.speed * dt
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = self.speed * dt
            
        # Update position
        self.x += dx
        self.y += dy
        
        # Keep player on screen
        self.x = max(self.radius, min(SCREEN_WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(SCREEN_HEIGHT - self.radius, self.y))
        
        # Update angle based on movement
        if dx != 0 or dy != 0:
            self.angle = math.atan2(dy, dx)
        
        # Update power-ups
        for power_type in list(self.active_powerups.keys()):
            self.active_powerups[power_type] -= dt
            if self.active_powerups[power_type] <= 0:
                del self.active_powerups[power_type]
                if power_type == 'shield':
                    self.shield_active = False
        
        # Check if can shoot (needs power-up)
        self.can_shoot = len(self.active_powerups) > 0
        
    def shoot(self):
        if not self.can_shoot or self.shoot_cooldown > 0:
            return []
        
        self.shoot_cooldown = self.fire_rate
        projectiles = []
        
        if 'triple_shot' in self.active_powerups:
            # Triple shot
            for angle_offset in [-0.2, 0, 0.2]:
                proj_angle = self.angle + angle_offset
                projectiles.append(Projectile(self.x, self.y, proj_angle, self.bullet_damage, CYAN))
        elif 'laser' in self.active_powerups:
            # Laser beam (instant hit)
            projectiles.append(Projectile(self.x, self.y, self.angle, self.bullet_damage * 2, PINK, 1000))
        else:
            # Single shot
            projectiles.append(Projectile(self.x, self.y, self.angle, self.bullet_damage, YELLOW))
        
        return projectiles
    
    def activate_powerup(self, power_type):
        duration = {'rapid_fire': 5.0, 'triple_shot': 4.0, 'laser': 3.0, 'shield': 6.0}[power_type]
        self.active_powerups[power_type] = duration
        
        if power_type == 'shield':
            self.shield_active = True
        elif power_type == 'rapid_fire':
            self.fire_rate = 0.1
        else:
            self.fire_rate = 0.2
    
    def draw(self, screen):
        # Shield effect
        if self.shield_active:
            for i in range(3):
                alpha = 50 - i * 15
                shield_radius = self.radius + 5 + i * 3
                shield_surface = pygame.Surface((shield_radius * 2, shield_radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(shield_surface, (*GREEN, alpha), (shield_radius, shield_radius), shield_radius, 2)
                screen.blit(shield_surface, (self.x - shield_radius, self.y - shield_radius))
        
        # Player ship (triangle)
        points = [
            (self.x + math.cos(self.angle) * self.radius, 
             self.y + math.sin(self.angle) * self.radius),
            (self.x + math.cos(self.angle + 2.4) * self.radius, 
             self.y + math.sin(self.angle + 2.4) * self.radius),
            (self.x + math.cos(self.angle - 2.4) * self.radius, 
             self.y + math.sin(self.angle - 2.4) * self.radius)
        ]
        pygame.draw.polygon(screen, BLUE, points)
        pygame.draw.polygon(screen, WHITE, points, 2)
        
        # Engine glow
        engine_x = self.x - math.cos(self.angle) * self.radius * 0.7
        engine_y = self.y - math.sin(self.angle) * self.radius * 0.7
        pygame.draw.circle(screen, ORANGE, (int(engine_x), int(engine_y)), 6)
        pygame.draw.circle(screen, YELLOW, (int(engine_x), int(engine_y)), 3)

class SpaceAnalyticsGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Space Analytics Warrior")
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState.MENU
        
        # Game objects
        self.player = SpacePlayer(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
        self.enemies = []
        self.projectiles = []
        self.powerups = []
        self.stars = [Star() for _ in range(100)]
        
        # Timers
        self.spawn_timer = 0
        self.powerup_timer = 0
        self.game_time = 0
        
        # Fonts
        self.title_font = pygame.font.Font(None, 72)
        self.ui_font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
    def spawn_enemy(self):
        x = random.randint(50, SCREEN_WIDTH - 50)
        y = random.randint(-50, -20)  # Spawn at top
        enemy_type = random.choice(['drone', 'fighter', 'battleship'])
        self.enemies.append(SpaceEnemy(x, y, enemy_type))
        
    def spawn_powerup(self):
        x = random.randint(50, SCREEN_WIDTH - 50)
        y = random.randint(50, SCREEN_HEIGHT - 200)
        power_type = random.choice(['rapid_fire', 'triple_shot', 'laser', 'shield'])
        self.powerups.append(PowerUp(x, y, power_type))
        
    def check_collisions(self):
        # Player projectiles vs enemies
        for projectile in self.projectiles[:]:
            if projectile.lifetime <= 0:
                self.projectiles.remove(projectile)
                continue
                
            for enemy in self.enemies[:]:
                dist = math.sqrt((projectile.x - enemy.x)**2 + (projectile.y - enemy.y)**2)
                if dist < projectile.radius + enemy.radius:
                    enemy.hp -= projectile.damage
                    if projectile in self.projectiles:
                        self.projectiles.remove(projectile)
                    
                    if enemy.hp <= 0:
                        self.player.score += 50 if enemy.enemy_type == 'drone' else 100 if enemy.enemy_type == 'fighter' else 200
                        self.enemies.remove(enemy)
                    break
        
        # Enemy projectiles vs player
        for projectile in self.projectiles[:]:
            if projectile.color in [ORANGE, RED, PURPLE]:  # Enemy projectiles
                dist = math.sqrt((projectile.x - self.player.x)**2 + (projectile.y - self.player.y)**2)
                if dist < projectile.radius + self.player.radius:
                    if not self.player.shield_active:
                        self.player.hp -= projectile.damage
                    if projectile in self.projectiles:
                        self.projectiles.remove(projectile)
        
        # Player vs powerups
        for powerup in self.powerups[:]:
            if not powerup.collected:
                dist = math.sqrt((self.player.x - powerup.x)**2 + (self.player.y - powerup.y)**2)
                if dist < self.player.radius + powerup.radius:
                    powerup.collected = True
                    self.player.activate_powerup(powerup.power_type)
                    self.player.score += 25
                    self.powerups.remove(powerup)
        
        # Player vs enemies (collision damage)
        for enemy in self.enemies:
            dist = math.sqrt((self.player.x - enemy.x)**2 + (self.player.y - enemy.y)**2)
            if dist < self.player.radius + enemy.radius:
                if not self.player.shield_active:
                    self.player.hp -= 20
                # Push enemy away
                dx = self.player.x - enemy.x
                dy = self.player.y - enemy.y
                dist = max(dist, 0.1)
                enemy.x -= (dx / dist) * 50
                enemy.y -= (dy / dist) * 50
        
        # Remove off-screen projectiles
        self.projectiles = [p for p in self.projectiles if 
                           0 <= p.x <= SCREEN_WIDTH and 0 <= p.y <= SCREEN_HEIGHT and p.lifetime > 0]
        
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
        
        # Power-ups
        y_offset = 80
        if self.player.active_powerups:
            power_text = self.small_font.render("Active Power-ups:", True, WHITE)
            self.screen.blit(power_text, (10, y_offset))
            y_offset += 25
            
            for power_type, time_left in self.player.active_powerups.items():
                color = {'rapid_fire': YELLOW, 'triple_shot': CYAN, 'laser': PINK, 'shield': GREEN}[power_type]
                text = self.small_font.render(f"{power_type.replace('_', ' ').title()}: {time_left:.1f}s", True, color)
                self.screen.blit(text, (10, y_offset))
                y_offset += 25
        
        # Shooting status
        if self.player.can_shoot:
            shoot_text = self.small_font.render("READY TO FIRE! Press SPACE", True, GREEN)
            self.screen.blit(shoot_text, (SCREEN_WIDTH - 250, 10))
        else:
            collect_text = self.small_font.render("Collect power-ups to shoot!", True, YELLOW)
            self.screen.blit(collect_text, (SCREEN_WIDTH - 250, 10))
        
    def draw_menu(self):
        self.screen.fill(BLACK)
        
        # Draw stars
        for star in self.stars:
            star.draw(self.screen)
        
        # Title
        title = self.title_font.render("Space Analytics Warrior", True, CYAN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title, title_rect)
        
        # Subtitle
        subtitle = self.ui_font.render("Collect power-ups, destroy enemies, master the data cosmos!", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 220))
        self.screen.blit(subtitle, subtitle_rect)
        
        # Instructions
        instructions = [
            "WASD or Arrow Keys - Move your spaceship",
            "SPACE - Fire weapons (requires power-ups)",
            "Collect power-ups to gain different weapons:",
            "  ⚡ Rapid Fire - Fast shooting",
            "  ▲ Triple Shot - Three bullets at once", 
            "  ━ Laser - High damage beam",
            "  ◉ Shield - Protection from damage",
            "",
            "Press SPACE to start",
            "Press ESC to quit"
        ]
        
        y_offset = 280
        for instruction in instructions:
            color = WHITE if not instruction.startswith("  ") else YELLOW
            text = self.small_font.render(instruction, True, color)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 25
            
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
        self.player = SpacePlayer(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
        self.enemies = []
        self.projectiles = []
        self.powerups = []
        self.game_time = 0
        self.spawn_timer = 0
        self.powerup_timer = 0
        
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
                        elif self.state == GameState.PLAYING:
                            # Shoot!
                            new_projectiles = self.player.shoot()
                            self.projectiles.extend(new_projectiles)
                    elif event.key == pygame.K_p:
                        if self.state == GameState.PAUSED:
                            self.state = GameState.PLAYING
                            
            # Update game logic
            if self.state == GameState.PLAYING:
                keys = pygame.key.get_pressed()
                self.player.update(dt, keys)
                
                # Update stars
                for star in self.stars:
                    star.update(dt)
                
                # Update game objects
                for enemy in self.enemies:
                    enemy.update(dt, self.player.x, self.player.y)
                    
                    # Enemy shooting
                    if enemy.can_shoot() and random.random() < 0.01:
                        enemy_projectile = enemy.shoot()
                        self.projectiles.append(enemy_projectile)
                
                for projectile in self.projectiles:
                    projectile.update(dt)
                    
                for powerup in self.powerups:
                    powerup.update(dt)
                        
                # Spawn new objects
                self.spawn_timer += dt
                self.powerup_timer += dt
                
                spawn_rate = max(0.5, 2.0 - self.game_time * 0.01)  # Gets harder over time
                if self.spawn_timer > spawn_rate:
                    self.spawn_timer = 0
                    self.spawn_enemy()
                    
                if self.powerup_timer > 5.0:
                    self.powerup_timer = 0
                    self.spawn_powerup()
                        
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
                self.screen.fill(BLACK)
                
                # Draw stars
                for star in self.stars:
                    star.draw(self.screen)
                
                # Game objects
                for powerup in self.powerups:
                    powerup.draw(self.screen)
                    
                for enemy in self.enemies:
                    enemy.draw(self.screen)
                    
                for projectile in self.projectiles:
                    projectile.draw(self.screen)
                    
                self.player.draw(self.screen)
                
                self.draw_ui()
                
            elif self.state == GameState.PAUSED:
                # Draw game in background
                self.screen.fill(BLACK)
                for star in self.stars:
                    star.draw(self.screen)
                for powerup in self.powerups:
                    powerup.draw(self.screen)
                for enemy in self.enemies:
                    enemy.draw(self.screen)
                for projectile in self.projectiles:
                    projectile.draw(self.screen)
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
                self.screen.fill(BLACK)
                for star in self.stars:
                    star.draw(self.screen)
                for powerup in self.powerups:
                    powerup.draw(self.screen)
                for enemy in self.enemies:
                    enemy.draw(self.screen)
                for projectile in self.projectiles:
                    projectile.draw(self.screen)
                self.player.draw(self.screen)
                self.draw_ui()
                
                self.draw_game_over()
                
            pygame.display.flip()
            
        pygame.quit()

if __name__ == "__main__":
    game = SpaceAnalyticsGame()
    game.run()
