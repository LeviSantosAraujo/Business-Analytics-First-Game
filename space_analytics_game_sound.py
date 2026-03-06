import pygame
import numpy as np
import math
import random
import os
from enum import Enum

# Initialize Pygame
pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

# Constants
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 100, 255)
GREEN = (0, 150, 50)
RED = (231, 76, 60)
YELLOW = (241, 196, 15)
PURPLE = (155, 89, 182)
ORANGE = (230, 126, 34)
CYAN = (26, 188, 156)
PINK = (255, 107, 129)

# Sound Manager Class
class SoundManager:
    def __init__(self):
        self.sounds = {}
        self.music_files = {}
        
    def load_sounds(self):
        """Load and create game sounds"""
        print("DEBUG: Sound system enabled")
        
        # Check audio system status
        print(f"DEBUG: Audio initialized: {pygame.mixer.get_init()}")
        print(f"DEBUG: Audio channels: {pygame.mixer.get_num_channels()}")
        
        # Create game sounds programmatically
        self.sounds['shoot'] = self.create_shoot_sound()
        self.sounds['engine'] = self.create_engine_sound(60, 120, 0.3)
        self.sounds['explosion'] = self.create_explosion_sound()
        self.sounds['powerup'] = self.create_powerup_sound()
        self.sounds['hit'] = self.create_hit_sound()
        self.sounds['beep'] = self.create_simple_beep()
        self.sounds['player_shoot'] = self.create_player_shoot_sound()
        self.sounds['movement'] = self.create_movement_sound()
        self.sounds['spaceship'] = self.create_spaceship_sound()
        
        # Set higher volumes for testing
        for sound_name, sound in self.sounds.items():
            sound.set_volume(1.0)  # Maximum volume
            print(f"DEBUG: {sound_name} sound loaded and volume set to 1.0")
        
        return True
    
    def create_simple_beep(self):
        """Create simple beep sound"""
        sample_rate = 22050
        duration = 0.1
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        
        # Simple sine wave beep
        wave = 0.3 * np.sin(2 * np.pi * 440 * t)  # 440 Hz tone
        wave = np.int16(wave / np.max(np.abs(wave)) * 32767)
        # Convert to stereo
        stereo_wave = np.column_stack((wave, wave))
        sound = pygame.sndarray.make_sound(stereo_wave)
        sound.set_volume(1.0)  # Maximum volume
        return sound
    
    def create_engine_sound(self, base_freq, max_freq, volume):
        """Load GameSong.mp3 as music or create fallback sound"""
        try:
            # Try to load GameSong.mp3 file as music
            import os
            game_dir = os.path.dirname(os.path.abspath(__file__))
            mp3_path = os.path.join(game_dir, "GameSong.mp3")
            
            if os.path.exists(mp3_path):
                # Load MP3 file as music using pygame.mixer.music
                pygame.mixer.init()
                pygame.mixer.music.load(mp3_path)
                pygame.mixer.music.set_volume(volume)
                print(f"DEBUG: Loaded GameSong.mp3 as music successfully")
                # Return a dummy sound object for compatibility
                return self.create_fallback_engine_sound(base_freq, max_freq, 0.0)  # Silent fallback
            else:
                print(f"DEBUG: GameSong.mp3 not found at {mp3_path}, using fallback")
                return self.create_fallback_engine_sound(base_freq, max_freq, volume)
                
        except Exception as e:
            print(f"DEBUG: Error loading GameSong.mp3 as music: {e}, using fallback")
            return self.create_fallback_engine_sound(base_freq, max_freq, volume)
    
    def play_movement_music(self):
        """Play music when ship starts moving"""
        try:
            pygame.mixer.music.play(-1)  # Loop indefinitely
            print("DEBUG: Started movement music")
        except Exception as e:
            print(f"DEBUG: Error playing movement music: {e}")
    
    def create_fallback_engine_sound(self, base_freq, max_freq, volume):
        """Create fallback propulsor sound if MP3 not available"""
        sample_rate = 22050
        duration = 1.5
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        
        # Create simple propulsor sound as fallback
        wave = np.zeros_like(t)
        for i, time_val in enumerate(t):
            envelope = np.exp(-2 * time_val)  # Simple decay
            freq = 200 + 100 * np.sin(2 * np.pi * 3 * time_val)
            wave[i] = envelope * np.sin(2 * np.pi * freq * time_val)
        
        # Add stereo movement
        stereo_modulation = 0.05 * np.sin(2 * np.pi * 0.8 * t)
        left_channel = wave * (1.0 + stereo_modulation)
        right_channel = wave * (1.0 - stereo_modulation)
        
        # Normalize and convert to stereo
        max_val = np.max(np.abs(wave))
        if max_val > 0:
            left_channel = np.int16(left_channel / max_val * 32767)
            right_channel = np.int16(right_channel / max_val * 32767)
        else:
            left_channel = np.int16(np.zeros_like(left_channel))
            right_channel = np.int16(np.zeros_like(right_channel))
        
        stereo_wave = np.column_stack((left_channel, right_channel))
        sound = pygame.sndarray.make_sound(stereo_wave)
        sound.set_volume(volume)
        return sound
    
    def create_shoot_sound(self):
        """Create realistic shooting sound"""
        sample_rate = 22050
        duration = 0.3
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        
        wave = np.zeros_like(t)
        for i, time_val in enumerate(t):
            if time_val < 0.01:
                envelope = time_val / 0.01
            elif time_val < 0.15:
                envelope = 1.0 - (time_val - 0.01) / 0.14
            else:
                envelope = 0.0
            
            # More complex harmonics for realistic sound
            wave[i] = envelope * (
                0.6 * np.sin(2 * np.pi * 800 * time_val) +
                0.3 * np.sin(2 * np.pi * 1200 * time_val) +
                0.2 * np.sin(2 * np.pi * 1600 * time_val) +
                0.1 * np.sin(2 * np.pi * 200 * time_val)  # Low frequency punch
            )
        
        # Add slight reverb effect
        wave += 0.1 * np.roll(wave, int(sample_rate * 0.05))
        
        wave = np.int16(wave / np.max(np.abs(wave)) * 32767)
        # Convert to stereo by duplicating the mono signal
        stereo_wave = np.column_stack((wave, wave))
        sound = pygame.sndarray.make_sound(stereo_wave)
        sound.set_volume(0.4)
        return sound
    
    def start_engine_sound(self):
        """Start engine sound"""
        if 'engine' in self.sounds:
            self.sounds['engine'].play()
    
    def play_shoot_sound(self):
        """Play shooting sound"""
        if 'shoot' in self.sounds:
            self.sounds['shoot'].play()
    
    def create_explosion_sound(self):
        """Create realistic explosion sound"""
        sample_rate = 22050
        duration = 0.8
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        
        # Create layered explosion with multiple frequency bands
        wave = np.zeros_like(t)
        
        # Low frequency rumble (the "boom")
        rumble_freq = 40 + np.random.uniform(-10, 10)
        rumble = 0.5 * np.sin(2 * np.pi * rumble_freq * t)
        
        # Mid frequency crackle
        crackle = np.random.normal(0, 0.2, len(t))
        crackle_freq = 200 + np.random.uniform(-50, 50)
        crackle *= np.sin(2 * np.pi * crackle_freq * t)
        
        # High frequency hiss
        hiss = np.random.normal(0, 0.1, len(t))
        
        # Combine layers
        wave = rumble + crackle + hiss
        
        # Complex envelope for realistic explosion
        envelope = np.zeros_like(t)
        for i, time_val in enumerate(t):
            if time_val < 0.05:
                envelope[i] = time_val / 0.05  # Quick attack
            elif time_val < 0.3:
                envelope[i] = 1.0 - (time_val - 0.05) / 0.25  # Initial decay
            else:
                envelope[i] = 0.3 * np.exp(-5 * (time_val - 0.3))  # Long tail
        
        wave *= envelope
        
        # Add slight stereo separation for depth
        left_channel = wave + 0.1 * np.random.normal(0, 0.05, len(wave))
        right_channel = wave + 0.1 * np.random.normal(0, 0.05, len(wave))
        
        wave = np.int16(wave / np.max(np.abs(wave)) * 32767)
        left_channel = np.int16(left_channel / np.max(np.abs(left_channel)) * 32767)
        right_channel = np.int16(right_channel / np.max(np.abs(right_channel)) * 32767)
        
        # Create stereo
        stereo_wave = np.column_stack((left_channel, right_channel))
        sound = pygame.sndarray.make_sound(stereo_wave)
        sound.set_volume(0.5)
        return sound
    
    def create_powerup_sound(self):
        """Create realistic powerup sound"""
        sample_rate = 22050
        duration = 0.5
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        
        # Create complex frequency sweep with harmonics
        wave = np.zeros_like(t)
        for i, time_val in enumerate(t):
            # Primary frequency sweep (400Hz to 1200Hz)
            freq1 = 400 + 800 * (time_val / duration)
            # Secondary harmonic (800Hz to 2400Hz)
            freq2 = 800 + 1600 * (time_val / duration)
            # Tertiary harmonic (1200Hz to 3600Hz)
            freq3 = 1200 + 2400 * (time_val / duration)
            
            # Complex envelope with shimmer effect
            envelope = np.sin(np.pi * time_val / duration) * (1.0 + 0.3 * np.sin(20 * np.pi * time_val))
            
            wave[i] = envelope * (
                0.5 * np.sin(2 * np.pi * freq1 * time_val) +
                0.3 * np.sin(2 * np.pi * freq2 * time_val) +
                0.2 * np.sin(2 * np.pi * freq3 * time_val)
            )
        
        # Add stereo panning effect
        left_channel = wave * (1.0 + 0.2 * np.sin(4 * np.pi * t))
        right_channel = wave * (1.0 - 0.2 * np.sin(4 * np.pi * t))
        
        left_channel = np.int16(left_channel / np.max(np.abs(left_channel)) * 32767)
        right_channel = np.int16(right_channel / np.max(np.abs(right_channel)) * 32767)
        
        # Create stereo
        stereo_wave = np.column_stack((left_channel, right_channel))
        sound = pygame.sndarray.make_sound(stereo_wave)
        sound.set_volume(0.6)
        return sound
    
    def create_hit_sound(self):
        """Create realistic hit sound"""
        sample_rate = 22050
        duration = 0.25
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        
        # Create metallic impact sound
        wave = np.zeros_like(t)
        for i, time_val in enumerate(t):
            # Sharp attack with metallic resonance
            if time_val < 0.005:
                envelope = time_val / 0.005
            else:
                envelope = np.exp(-25 * (time_val - 0.005))
            
            # Multiple frequencies for metallic impact
            wave[i] = envelope * (
                0.4 * np.sin(2 * np.pi * 150 * time_val) +  # Low frequency thud
                0.3 * np.sin(2 * np.pi * 800 * time_val) +  # Mid frequency impact
                0.2 * np.sin(2 * np.pi * 2000 * time_val) +  # High frequency metallic
                0.1 * np.sin(2 * np.pi * 4000 * time_val)    # Very high frequency shimmer
            )
        
        # Add metallic resonance tail
        resonance = 0.1 * np.sin(2 * np.pi * 1200 * t) * np.exp(-10 * t)
        wave += resonance
        
        # Create stereo with slight separation
        left_channel = wave + 0.05 * np.random.normal(0, 0.02, len(wave))
        right_channel = wave + 0.05 * np.random.normal(0, 0.02, len(wave))
        
        left_channel = np.int16(left_channel / np.max(np.abs(left_channel)) * 32767)
        right_channel = np.int16(right_channel / np.max(np.abs(right_channel)) * 32767)
        
        # Create stereo
        stereo_wave = np.column_stack((left_channel, right_channel))
        sound = pygame.sndarray.make_sound(stereo_wave)
        sound.set_volume(0.7)
        return sound
    
    def create_player_shoot_sound(self):
        """Create player shooting sound - high energy plasma burst"""
        sample_rate = 22050
        duration = 0.2
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        
        # Create high-energy plasma burst sound
        wave = np.zeros_like(t)
        for i, time_val in enumerate(t):
            # High frequency plasma core
            freq1 = 2000 * (1.0 + 0.3 * math.sin(100 * math.pi * time_val))
            # Mid frequency energy burst
            freq2 = 1200 * math.exp(-time_val * 3)
            # Low frequency power discharge
            freq3 = 600 * math.exp(-time_val * 2)
            
            # Sharp attack with quick decay
            envelope = math.exp(-time_val * 8) * (1.0 + 0.4 * math.sin(80 * math.pi * time_val))
            
            wave[i] = envelope * (
                0.5 * math.sin(2 * math.pi * freq1 * time_val) +
                0.3 * math.sin(2 * math.pi * freq2 * time_val) +
                0.2 * math.sin(2 * math.pi * freq3 * time_val)
            )
        
        # Add stereo panning with more movement (distinct from enemy)
        left_channel = wave * (1.0 + 0.3 * np.sin(15 * np.pi * t + np.pi/4))
        right_channel = wave * (1.0 - 0.3 * np.sin(15 * np.pi * t + np.pi/4))
        
        # Create stereo array
        left_channel = np.int16(left_channel / np.max(np.abs(left_channel)) * 32767)
        right_channel = np.int16(right_channel / np.max(np.abs(right_channel)) * 32767)
        stereo_wave = np.column_stack((left_channel, right_channel))
        
        # Convert to pygame sound
        sound = pygame.sndarray.make_sound(stereo_wave)
        sound.set_volume(0.9)  # Slightly louder than enemy
        return sound
    
    def create_movement_sound(self):
        """Create spacecraft movement/engines sound - continuous thruster hum"""
        sample_rate = 22050
        duration = 1.5
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        
        # Create continuous thruster/engine sound
        wave = np.zeros_like(t)
        for i, time_val in enumerate(t):
            # Very low frequency gentle hum (much less aggressive)
            freq1 = 40 + 5 * np.sin(2 * np.pi * 0.2 * time_val)
            # Soft mid-frequency thruster whisper
            freq2 = 120 + 10 * np.sin(4 * np.pi * 0.3 * time_val)
            # Gentle high-frequency energy
            freq3 = 400 + 30 * np.sin(6 * np.pi * 0.4 * time_val)
            
            # Very smooth, gentle envelope with minimal variation
            base_envelope = 0.4 + 0.1 * np.sin(2 * np.pi * 0.1 * time_val)
            # Very subtle pulsing (much less aggressive)
            pulse_envelope = 1.0 + 0.05 * np.sin(2 * np.pi * 0.8 * time_val)
            envelope = base_envelope * pulse_envelope
            
            # Combine frequencies for gentle spaceship sound
            wave[i] = envelope * (
                0.4 * np.sin(2 * np.pi * freq1 * time_val) +  # Gentle hum
                0.3 * np.sin(2 * np.pi * freq2 * time_val) +  # Soft thruster
                0.3 * np.sin(2 * np.pi * freq3 * time_val)    # Gentle energy
            )
        
        # Very subtle stereo movement (less aggressive)
        stereo_modulation = 0.03 * np.sin(2 * np.pi * 0.3 * t)
        left_channel = wave * (1.0 + stereo_modulation)
        right_channel = wave * (1.0 - stereo_modulation)
        
        # Create stereo array
        left_channel = np.int16(left_channel / np.max(np.abs(left_channel)) * 32767)
        right_channel = np.int16(right_channel / np.max(np.abs(right_channel)) * 32767)
        stereo_wave = np.column_stack((left_channel, right_channel))
        
        # Convert to pygame sound
        sound = pygame.sndarray.make_sound(stereo_wave)
        sound.set_volume(0.2)  # Much lower volume for gentle movement sound
        return sound
    
    def create_spaceship_sound(self):
        """Create realistic spaceship engine sound"""
        sample_rate = 22050
        duration = 2.5  # Longer for continuous spaceship sound
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        
        # Create realistic spaceship engine sound
        wave = np.zeros_like(t)
        for i, time_val in enumerate(t):
            # Low frequency engine rumble (spaceship engine core)
            freq1 = 45 + 8 * np.sin(2 * np.pi * 0.2 * time_val)
            # Mid-frequency thruster whine
            freq2 = 150 + 12 * np.sin(4 * np.pi * 0.3 * time_val)
            # High frequency plasma discharge
            freq3 = 600 + 25 * np.sin(6 * np.pi * 0.5 * time_val)
            # Very high frequency energy crackle
            freq4 = 1200 + 40 * np.sin(8 * np.pi * 0.7 * time_val)
            # Ultra-high frequency ionization
            freq5 = 2500 + 60 * np.sin(10 * np.pi * 0.9 * time_val)
            
            # Engine envelope with startup and steady state
            if time_val < 0.3:
                # Startup phase - ramping up
                envelope = (time_val / 0.3) * 0.8
            else:
                # Steady state with subtle variation
                base_envelope = 0.8 + 0.1 * np.sin(2 * np.pi * 0.1 * time_val)
                # Engine pulsing for realism
                pulse_envelope = 1.0 + 0.08 * np.sin(2 * np.pi * 0.4 * time_val)
                envelope = base_envelope * pulse_envelope
            
            # Combine frequencies for realistic spaceship sound
            wave[i] = envelope * (
                0.3 * np.sin(2 * np.pi * freq1 * time_val) +  # Engine rumble
                0.25 * np.sin(2 * np.pi * freq2 * time_val) +  # Thruster whine
                0.2 * np.sin(2 * np.pi * freq3 * time_val) +  # Plasma discharge
                0.15 * np.sin(2 * np.pi * freq4 * time_val) +  # Energy crackle
                0.1 * np.sin(2 * np.pi * freq5 * time_val)     # Ionization
            )
        
        # Add realistic stereo movement for spatial effect
        stereo_modulation = 0.05 * np.sin(2 * np.pi * 0.3 * t)
        left_channel = wave * (1.0 + stereo_modulation)
        right_channel = wave * (1.0 - stereo_modulation)
        
        # Create stereo array
        left_channel = np.int16(left_channel / np.max(np.abs(left_channel)) * 32767)
        right_channel = np.int16(right_channel / np.max(np.abs(right_channel)) * 32767)
        stereo_wave = np.column_stack((left_channel, right_channel))
        
        # Convert to pygame sound
        sound = pygame.sndarray.make_sound(stereo_wave)
        sound.set_volume(0.25)  # Moderate volume for spaceship sound
        return sound
    
    def play_explosion_sound(self):
        """Play explosion sound"""
        if 'explosion' in self.sounds:
            self.sounds['explosion'].play()
    
    def play_powerup_sound(self):
        """Play powerup sound"""
        if 'powerup' in self.sounds:
            self.sounds['powerup'].play()
    
    def play_hit_sound(self):
        """Play hit sound"""
        if 'hit' in self.sounds:
            self.sounds['hit'].play()
    
    def play_player_shoot_sound(self):
        """Play player shooting sound"""
        if 'player_shoot' in self.sounds:
            print("DEBUG: Playing player shoot sound")
            self.sounds['player_shoot'].play()
        else:
            print("DEBUG: player_shoot sound not found")
    
    def play_movement_sound(self):
        """Play movement sound"""
        if 'movement' in self.sounds:
            print("DEBUG: Playing movement sound")
            self.sounds['movement'].play()
        else:
            print("DEBUG: movement sound not found")
    
    def play_spaceship_sound(self):
        """Play spaceship ambient sound"""
        if 'spaceship' in self.sounds:
            print("DEBUG: Playing spaceship sound")
            self.sounds['spaceship'].play()
        else:
            print("DEBUG: spaceship sound not found")
    
    def stop_all_sounds(self):
        """Stop all currently playing sounds"""
        try:
            pygame.mixer.stop()
            print("DEBUG: Stopped all sounds")
        except Exception as e:
            print(f"DEBUG: Error stopping sounds: {e}")
    
    def fade_out_music(self, duration=2.0):
        """Fade out music over specified duration"""
        try:
            import threading
            import time
            
            def fade_thread():
                try:
                    # Get current volume
                    current_volume = pygame.mixer.music.get_volume() if pygame.mixer.get_init() else 0.0
                    
                    # Gradually decrease volume
                    steps = 20
                    step_duration = duration / steps
                    volume_step = current_volume / steps
                    
                    for i in range(steps):
                        new_volume = max(0, current_volume - (volume_step * (i + 1)))
                        pygame.mixer.music.set_volume(new_volume)
                        time.sleep(step_duration)
                    
                    # Stop music completely
                    pygame.mixer.music.stop()
                    pygame.mixer.music.set_volume(current_volume)  # Restore original volume
                    print("DEBUG: Music faded out successfully")
                    
                except Exception as e:
                    print(f"DEBUG: Error in fade thread: {e}")
            
            # Start fade in separate thread
            fade_thread = threading.Thread(target=fade_thread, daemon=True)
            fade_thread.start()
            
        except Exception as e:
            print(f"DEBUG: Error starting music fade: {e}")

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
        self.speed = self.size * 2  # Moving stars
        self.brightness = random.randint(100, 255)
        self.z = random.uniform(0.1, 1.0)  # Depth (0.1 = far, 1.0 = near)
        self.twinkle = random.uniform(0, math.pi * 2)  # Twinkle phase
        self.twinkle_speed = random.uniform(2, 5)  # Twinkle speed variation
        
    def reset(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(-50, SCREEN_HEIGHT)
        self.z = random.uniform(0.1, 1.0)  # Depth (0.1 = far, 1.0 = near)
        self.speed = self.z * 10  # Much slower speed based on depth (was 100)
        self.brightness = int(50 + self.z * 205)  # Enhanced brightness range (50-255)
        self.size = max(1, int(self.z * 4))  # Enhanced size range (1-4)
        self.twinkle = random.uniform(0, math.pi * 2)  # Twinkle phase
        self.twinkle_speed = random.uniform(2, 5)  # Twinkle speed variation
        
    def update(self, dt):
        self.y += self.speed  # Stars moving down
        self.twinkle += self.twinkle_speed * dt  # Update twinkle animation
        if self.y > SCREEN_HEIGHT:
            self.reset()
        
    def draw(self, screen):
        # Apply 3D perspective scaling
        scaled_x = SCREEN_WIDTH // 2 + (self.x - SCREEN_WIDTH // 2) * self.z
        scaled_y = self.y
        scaled_size = int(self.size * self.z)
        
        # 3D twinkle effect
        twinkle_factor = 0.7 + 0.3 * math.sin(self.twinkle)
        current_brightness = int(self.brightness * twinkle_factor)
        
        # Enhanced 3D star colors based on depth
        if self.z < 0.3:  # Far stars - blueish white
            color = (current_brightness, current_brightness, min(255, current_brightness + 20))
        elif self.z < 0.7:  # Mid stars - pure white
            color = (current_brightness, current_brightness, current_brightness)
        else:  # Near stars - yellowish white
            color = (min(255, current_brightness + 10), current_brightness, current_brightness - 10)
        
        # 3D star rendering with glow
        if scaled_size > 1:
            # Outer glow for larger stars
            glow_size = scaled_size + 2
            glow_alpha = int(50 * self.z * twinkle_factor)
            glow_surface = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (*color, glow_alpha), (glow_size, glow_size), glow_size)
            screen.blit(glow_surface, (scaled_x - glow_size, scaled_y - glow_size))
        
        # Main star body
        pygame.draw.circle(screen, color, (int(scaled_x), int(scaled_y)), scaled_size)
        
        # 3D bright core for larger stars
        if scaled_size > 2:
            core_size = max(1, scaled_size // 2)
            core_color = (min(255, color[0] + 50), min(255, color[1] + 50), min(255, color[2] + 50))
            pygame.draw.circle(screen, core_color, (int(scaled_x), int(scaled_y)), core_size)

class Projectile:
    def __init__(self, x, y, angle, damage, color, speed=500, owner="player"):
        self.x = x
        self.y = y
        self.angle = angle
        self.damage = damage
        self.color = color
        self.speed = speed
        self.radius = 6  # Increased from 4 for thicker projectiles
        self.lifetime = 3.0
        self.trail = []
        self.owner = owner  # Track who fired this projectile
        
    def update(self, dt):
        self.x += math.cos(self.angle) * self.speed * dt
        self.y += math.sin(self.angle) * self.speed * dt
        self.lifetime -= dt
        
        # Add to trail
        self.trail.append((self.x, self.y, self.lifetime))
        if len(self.trail) > 10:
            self.trail.pop(0)
            
    def draw(self, screen):
        # Draw trail
        for i, (trail_x, trail_y, trail_life) in enumerate(self.trail):
            trail_alpha = (i / len(self.trail)) * trail_life / 3.0
            trail_color = (int(self.color[0] * trail_alpha), 
                         int(self.color[1] * trail_alpha), 
                         int(self.color[2] * trail_alpha))
            pygame.draw.circle(screen, trail_color, 
                             (int(trail_x), int(trail_y)), 
                             max(1, int(self.radius * trail_alpha * 0.8)))
        
        # Draw projectile
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.radius, 1)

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
            'life_regen': {'color': GREEN, 'symbol': 'L', 'duration': 6.0}
        }
        
        # Life regen specific data
        self.regen_color = GREEN
        self.regen_symbol = 'L'
        
    def update(self, dt):
        self.pulse_time += dt
        self.float_offset += dt * 2
        
    def draw(self, screen):
        if not self.collected:
            # Floating animation
            float_y = self.y + math.sin(self.float_offset) * 5
            
            # Pulsing effect
            pulse = 1 + math.sin(self.pulse_time * 4) * 0.3
            
            # Make life regen power-up bigger
            if self.power_type == 'life_regen':
                current_radius = int(self.radius * pulse * 1.5)  # 50% bigger
                font_size = 28  # Bigger font for "L"
            else:
                current_radius = int(self.radius * pulse)
                font_size = 20  # Normal font size
            
            # Glow effect
            if self.power_type == 'life_regen':
                color = self.regen_color
            else:
                color = self.power_data[self.power_type]['color']
            for i in range(3):
                alpha = 60 - i * 20
                glow_radius = current_radius + i * 4
                glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(glow_surface, (*color, alpha), (glow_radius, glow_radius), glow_radius)
                screen.blit(glow_surface, (self.x - glow_radius, float_y - glow_radius))
            
            # Main shape - rounded square for life regen, circle for others
            if self.power_type == 'life_regen':
                # Draw rounded square shape
                rect_size = current_radius * 1.8
                rect_x = self.x - rect_size // 2
                rect_y = float_y - rect_size // 2
                # Draw main rounded rectangle
                pygame.draw.rect(screen, color, (rect_x, rect_y, rect_size, rect_size), border_radius=8)
                pygame.draw.rect(screen, WHITE, (rect_x, rect_y, rect_size, rect_size), 2, border_radius=8)
            else:
                # Draw circle for other power-ups
                pygame.draw.circle(screen, color, (int(self.x), int(float_y)), current_radius)
                pygame.draw.circle(screen, WHITE, (int(self.x), int(float_y)), current_radius, 2)
            
            # Symbol
            font = pygame.font.Font(None, font_size)
            if self.power_type == 'life_regen':
                symbol = self.regen_symbol
            else:
                symbol = self.power_data[self.power_type]['symbol']
            text = font.render(symbol, True, WHITE)
            text_rect = text.get_rect(center=(int(self.x), int(float_y)))
            screen.blit(text, text_rect)

class ScorePopup:
    def __init__(self, x, y, message, color):
        self.x = x
        self.y = y
        self.message = message
        self.color = color
        self.lifetime = 2.0
        self.velocity_y = -50  # Float upward
        
    def update(self, dt):
        self.y += self.velocity_y * dt
        self.lifetime -= dt
        self.velocity_y *= 0.98  # Slow down over time
        
    def draw(self, screen, font):
        if self.lifetime > 0:
            alpha = min(1.0, self.lifetime)
            text = font.render(self.message, True, self.color)
            text_rect = text.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(text, text_rect)

class SpaceEnemy:
    def __init__(self, x, y, enemy_type, sound_manager=None):
        self.x = x
        self.y = y
        self.enemy_type = enemy_type
        self.hp = 20 if enemy_type == 'drone' else 40 if enemy_type == 'fighter' else 80
        self.max_hp = self.hp
        self.speed = 80 if enemy_type == 'drone' else 60 if enemy_type == 'fighter' else 40
        self.base_radius = 15.75 if enemy_type == 'drone' else 21 if enemy_type == 'fighter' else 31.5  # +5% from 15, 20, 30
        self.radius = self.base_radius
        self.angle = random.uniform(0, math.pi * 2)
        self.shoot_cooldown = 0
        self.z = random.uniform(0.5, 1.0)  # 3D depth for enemies
        self.fire_trails = []  # Enhanced fire trail system for enemies
        self.animation_time = 0  # Animation time for natural effects
        self.sound_manager = sound_manager  # Store sound manager reference
        self.colors = {
            'drone': RED,
            'fighter': ORANGE,
            'battleship': PURPLE
        }
        
    def update(self, dt, player_x, player_y):
        self.animation_time += dt  # Update animation time
        
        # Calculate angle towards player
        dx = player_x - self.x
        dy = player_y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > 0:
            self.angle = math.atan2(dy, dx)
        
        # Move towards player
        if distance > 150:
            self.x += (dx / distance) * self.speed * dt
            self.y += (dy / distance) * self.speed * dt
        
        # Shoot when close enough
        if self.shoot_cooldown <= 0 and distance < 500:  # Shoot when close enough
            self.shoot_cooldown = 1.0 if self.enemy_type == 'drone' else 0.8 if self.enemy_type == 'fighter' else 0.5
            return self.shoot()
        
        # Update cooldown
        self.shoot_cooldown -= dt
        return None
        
    def can_shoot(self):
        return self.shoot_cooldown <= 0
        
    def shoot(self):
        self.shoot_cooldown = 2.0 if self.enemy_type == 'drone' else 1.5 if self.enemy_type == 'fighter' else 1.0
        
        # Play enemy shooting sound
        if self.sound_manager:
            self.sound_manager.play_shoot_sound()
        
        # Different shooting patterns based on enemy type
        if self.enemy_type == 'drone':
            # Drone - single red shot
            proj_x = self.x + math.cos(self.angle) * (self.radius + 20)
            proj_y = self.y + math.sin(self.angle) * (self.radius + 20)
            return Projectile(proj_x, proj_y, self.angle, 10, RED, 300, "enemy")
            
        elif self.enemy_type == 'fighter':
            # Fighter - 2 orange shots in spread
            projectiles = []
            for i in range(2):
                angle_offset = (i - 0.5) * 0.2  # Small spread
                proj_angle = self.angle + angle_offset
                proj_x = self.x + math.cos(proj_angle) * (self.radius + 20)
                proj_y = self.y + math.sin(proj_angle) * (self.radius + 20)
                projectile = Projectile(proj_x, proj_y, proj_angle, 8, ORANGE, 400, "enemy")
                projectiles.append(projectile)
            return projectiles
            
        else:  # default enemy type
            # Default - single purple shot
            proj_x = self.x + math.cos(self.angle) * (self.radius + 20)
            proj_y = self.y + math.sin(self.angle) * (self.radius + 20)
            projectile = Projectile(proj_x, proj_y, self.angle, 15, PURPLE, 350, "enemy")
            projectile.radius = 7  # Slightly larger
            return projectile
    
    def draw(self, screen):
        # Ship design based on type with enhanced visual details
        if self.enemy_type == 'drone':
            # Enhanced drone - triangle with wing details
            # Main triangle body
            points = [
                (self.x + math.cos(self.angle) * self.radius, 
                 self.y + math.sin(self.angle) * self.radius),
                (self.x + math.cos(self.angle + 2.5) * self.radius, 
                 self.y + math.sin(self.angle + 2.5) * self.radius),
                (self.x + math.cos(self.angle - 2.5) * self.radius, 
                 self.y + math.sin(self.angle - 2.5) * self.radius)
            ]
            pygame.draw.polygon(screen, self.colors[self.enemy_type], points)
            
            # Wing details
            wing_points = [
                (self.x + math.cos(self.angle + 2.5) * self.radius * 0.6, 
                 self.y + math.sin(self.angle + 2.5) * self.radius * 0.6),
                (self.x + math.cos(self.angle + 2.5) * self.radius * 0.3, 
                 self.y + math.sin(self.angle + 2.5) * self.radius * 0.3),
                (self.x + math.cos(self.angle) * self.radius * 0.8, 
                 self.y + math.sin(self.angle) * self.radius * 0.8)
            ]
            pygame.draw.polygon(screen, (150, 50, 50), wing_points)  # Darker red for wings
            
            # Cockpit detail
            pygame.draw.circle(screen, (255, 100, 100), (int(self.x), int(self.y)), 3)
            
        elif self.enemy_type == 'fighter':
            # Enhanced fighter - diamond with engine details
            # Main diamond body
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
            
            # Engine pods
            engine_left = (self.x + math.cos(self.angle + 1.57) * self.radius * 0.5, 
                          self.y + math.sin(self.angle + 1.57) * self.radius * 0.5)
            engine_right = (self.x + math.cos(self.angle - 1.57) * self.radius * 0.5, 
                           self.y + math.sin(self.angle - 1.57) * self.radius * 0.5)
            pygame.draw.circle(screen, (255, 200, 100), (int(engine_left[0]), int(engine_left[1])), 4)
            pygame.draw.circle(screen, (255, 200, 100), (int(engine_right[0]), int(engine_right[1])), 4)
            
            # Cockpit
            pygame.draw.circle(screen, (255, 255, 200), (int(self.x), int(self.y)), 4)
            
        else:  # battleship
            # Enhanced battleship - hexagon with armor plates
            # Main hexagon body
            points = []
            for i in range(6):
                angle = self.angle + (i * math.pi / 3)
                px = self.x + math.cos(angle) * self.radius
                py = self.y + math.sin(angle) * self.radius
                points.append((px, py))
            pygame.draw.polygon(screen, self.colors[self.enemy_type], points)
            
            # Armor plates on each vertex
            for i in range(6):
                angle = self.angle + (i * math.pi / 3)
                armor_x = self.x + math.cos(angle) * self.radius * 0.8
                armor_y = self.y + math.sin(angle) * self.radius * 0.8
                pygame.draw.circle(screen, (100, 50, 50), (int(armor_x), int(armor_y)), 3)
            
            # Central command deck
            pygame.draw.circle(screen, (200, 150, 255), (int(self.x), int(self.y)), 5)
            
            # Engine array
            for i in range(3):
                engine_angle = self.angle + (i * 2 * math.pi / 3) - math.pi / 2
                engine_x = self.x + math.cos(engine_angle) * self.radius * 0.6
                engine_y = self.y + math.sin(engine_angle) * self.radius * 0.6
                pygame.draw.circle(screen, (200, 150, 255), (int(engine_x), int(engine_y)), 4)
        
        # Enhanced engine glow
        engine_x = self.x - math.cos(self.angle) * self.radius * 0.8
        engine_y = self.y - math.sin(self.angle) * self.radius * 0.8
        pygame.draw.circle(screen, CYAN, (int(engine_x), int(engine_y)), 6)
        pygame.draw.circle(screen, (150, 255, 255), (int(engine_x), int(engine_y)), 3)
        
        # Realistic fire effects for enemy ships
        self.draw_engine_fire(screen)
        
        # HP bar
        if self.hp < self.max_hp:
            bar_width = 40
            bar_height = 4
            bar_x = self.x - bar_width // 2
            bar_y = self.y - self.radius - 10
            pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
            hp_width = int(bar_width * (self.hp / self.max_hp))
            pygame.draw.rect(screen, GREEN, (bar_x, bar_y, hp_width, bar_height))
    
    def draw_engine_fire(self, screen):
        """Draw natural movement indicators for enemy ships"""
        # Check if enemy is moving
        is_moving = True  # Enemies are always moving towards player
        
        if is_moving:
            # Natural pulsing glow based on enemy type
            pulse_speed = 6 if self.enemy_type == 'drone' else 4 if self.enemy_type == 'fighter' else 3
            glow_intensity = 0.4 + 0.3 * math.sin(self.animation_time * pulse_speed)
            
            # Glow position at the back of the ship (opposite to movement direction)
            glow_x = self.x - math.cos(self.angle) * self.radius * 0.7
            glow_y = self.y - math.sin(self.angle) * self.radius * 0.7
            
            # Color based on enemy type
            base_colors = {
                'drone': (255, 100, 100),
                'fighter': (255, 180, 100),
                'battleship': (200, 100, 255)
            }
            base_color = base_colors[self.enemy_type]
            
            # Draw natural glow
            glow_color = (
                int(base_color[0] * glow_intensity),
                int(base_color[1] * glow_intensity),
                int(base_color[2] * glow_intensity)
            )
            pygame.draw.circle(screen, glow_color, (int(glow_x), int(glow_y)), 5)
            
            # Inner brighter glow
            bright_color = (
                int(min(255, base_color[0] * 1.2 * glow_intensity)),
                int(min(255, base_color[1] * 1.2 * glow_intensity)),
                int(min(255, base_color[2] * 1.2 * glow_intensity))
            )
            pygame.draw.circle(screen, bright_color, (int(glow_x), int(glow_y)), 3)
            
            # Additional side glows for larger enemies
            if self.enemy_type in ['fighter', 'battleship']:
                # Left side glow
                left_glow_x = self.x + math.cos(self.angle + 1.5) * self.radius * 0.4
                left_glow_y = self.y + math.sin(self.angle + 1.5) * self.radius * 0.4
                pygame.draw.circle(screen, glow_color, (int(left_glow_x), int(left_glow_y)), 3)
                pygame.draw.circle(screen, bright_color, (int(left_glow_x), int(left_glow_y)), 2)
                
                # Right side glow
                right_glow_x = self.x + math.cos(self.angle - 1.5) * self.radius * 0.4
                right_glow_y = self.y + math.sin(self.angle - 1.5) * self.radius * 0.4
                pygame.draw.circle(screen, glow_color, (int(right_glow_x), int(right_glow_y)), 3)
                pygame.draw.circle(screen, bright_color, (int(right_glow_x), int(right_glow_y)), 2)
            
            # Extra glows for battleship
            if self.enemy_type == 'battleship':
                for i in range(2):
                    engine_angle = self.angle + (i * math.pi / 3) - math.pi / 2
                    extra_glow_x = self.x + math.cos(engine_angle) * self.radius * 0.6
                    extra_glow_y = self.y + math.sin(engine_angle) * self.radius * 0.6
                    pygame.draw.circle(screen, glow_color, (int(extra_glow_x), int(extra_glow_y)), 3)
                    pygame.draw.circle(screen, bright_color, (int(extra_glow_x), int(extra_glow_y)), 2)

class SpacePlayer:
    def __init__(self, x, y, game_time=0, sound_manager=None):
        self.x = x
        self.y = y
        self.game_time = game_time  # Add game_time parameter
        self.sound_manager = sound_manager  # Store the sound manager
        print(f"DEBUG: Player initialized with sound_manager: {sound_manager is not None}")
        self.angle = -math.pi / 2  # Point upwards
        self.radius = 35.0  # Increased from 30.0 for larger ship
        self.hp = 100
        self.max_hp = 100
        self.score = 0
        self.speed = 300
        self.active_powerups = {}
        self.shots_remaining = {}
        self.current_power_index = 0  # Cycle through powers
        self.shield_timer = 0  # Shield duration timer
        self.life_regen_display_timer = 0  # Life regen display timer
        self.animation_time = 0  # Animation timer
        self.bullet_damage = 15
        self.fire_particles = []  # Fire particles from engines
        self.fire_trails = []  # Enhanced fire trail system
        self.moving_forward = False  # Track if moving forward
        self.moving_backward = False  # Track if moving backward
        self.moving_left = False      # Track if moving left
        self.moving_right = False     # Track if moving right
        self.is_moving = False        # Track any movement
        self.shield_active = False
        self.sound_manager = sound_manager  # Store sound manager reference
        self.engine_sound_playing = False  # Track engine sound state
        
        # Entry animation system
        self.entry_animation = True  # Entry animation is active
        self.entry_start_y = SCREEN_HEIGHT + 50  # Start from bottom of screen
        self.entry_target_y = y  # Original target position
        self.entry_duration = 2.0  # 2 seconds for entry animation
        self.entry_timer = 0.0  # Current animation progress
        self.y = self.entry_start_y  # Start at bottom position
        
        # Initialize can_shoot property
        self.can_shoot = False  # Will be updated in update method
        
    def update(self, dt, keys):
        self.animation_time += dt
        # Removed shoot_cooldown update for instant shooting
        
        # Update life regen display timer
        if self.life_regen_display_timer > 0:
            self.life_regen_display_timer -= dt
        
        # Handle entry animation
        if self.entry_animation:
            self.entry_timer += dt
            progress = min(self.entry_timer / self.entry_duration, 1.0)
            
            # Smooth easing function (ease-out cubic)
            eased_progress = 1.0 - (1.0 - progress) ** 3
            
            # Move from bottom to target position
            self.y = self.entry_start_y - (self.entry_start_y - self.entry_target_y) * eased_progress
            
            # Entry animation complete
            if progress >= 1.0:
                self.entry_animation = False
                self.y = self.entry_target_y
                print("DEBUG: Entry animation complete")
            
            # Skip normal movement during entry animation
            return
        
        # Movement (only after entry animation is complete)
        dx = dy = 0
        old_moving = self.is_moving  # Store previous movement state
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -self.speed * dt
            self.moving_left = True
            self.is_moving = True
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = self.speed * dt
            self.moving_right = True
            self.is_moving = True
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -self.speed * dt
            self.moving_forward = True  # Ship is moving forward (up)
            self.is_moving = True
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = self.speed * dt
            self.moving_backward = True
            self.is_moving = True
        
        # Play music when ship starts moving
        if self.sound_manager:
            if self.is_moving and not self.engine_sound_playing:
                self.sound_manager.play_movement_music()
                self.engine_sound_playing = True
            elif not self.is_moving and self.engine_sound_playing:
                self.engine_sound_playing = False
        
        # Update position
        self.x += dx
        self.y += dy
        
        # Keep player on screen
        self.x = max(self.radius, min(SCREEN_WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(SCREEN_HEIGHT - self.radius, self.y))
        
        # Ship always points upwards (fixed angle)
        self.angle = -math.pi / 2  # Point straight up
        
        # Update power-ups and shield timer
        for power_type in list(self.active_powerups.keys()):
            self.active_powerups[power_type] -= dt
            if self.active_powerups[power_type] <= 0:
                del self.active_powerups[power_type]
                if power_type == 'shield':
                    self.shield_active = False
                    self.shield_timer = 0
        
        # Update shield timer
        if self.shield_active:
            self.shield_timer -= dt
            if self.shield_timer <= 0:
                self.shield_active = False
                # Remove shield from active powers if expired
                if 'shield' in self.active_powerups:
                    del self.active_powerups['shield']
        
        # Check if can shoot (needs power-up)
        self.can_shoot = len(self.shots_remaining) > 0
        
    def shoot(self):
        # Only shoot if player has power-ups and shots remaining
        if len(self.shots_remaining) == 0:
            return []
        
        # Play player shooting sound
        if hasattr(self, 'sound_manager') and self.sound_manager:
            print("DEBUG: Player shoot method called, attempting to play sound")
            self.sound_manager.play_player_shoot_sound()
        else:
            print("DEBUG: No sound manager available for player shoot")
        
        projectiles = []
        
        # Get list of available powers (excluding life_regen since it's not a weapon)
        available_powers = [p for p in list(self.shots_remaining.keys()) if p != 'life_regen']
        if len(available_powers) == 0:
            return []
        
        # Cycle through powers for different weapons
        current_power = available_powers[self.current_power_index % len(available_powers)]
        
        if current_power == 'rapid_fire':
            # Rapid fire - double yellow shots with more separation
            proj_angle = -math.pi / 2  # Point straight up
            # Always spawn from front of ship, regardless of ship position
            front_x = self.x + math.cos(proj_angle) * (self.radius + 25)
            front_y = self.y + math.sin(proj_angle) * (self.radius + 25)
            projectile = Projectile(front_x, front_y, proj_angle, 15, YELLOW, 1200, "player")  # Increased damage to 15
            projectiles.append(projectile)
            # Second shot for double power - more separation
            projectile2 = Projectile(front_x - 20, front_y, proj_angle, 15, YELLOW, 1200, "player")  # Increased damage to 15
            projectiles.append(projectile2)
            
        elif current_power == 'triple_shot':
            # Triple shot - ten blue shots in spread pattern (each shot doubled)
            base_angle = -math.pi / 2  # Point straight up
            spread_angle = 0.25  # Spread between shots
            
            for i in range(5):
                proj_angle = base_angle + (i - 2) * spread_angle  # -0.5, -0.25, 0, +0.25, +0.5
                # Always spawn from front of ship, regardless of ship position
                front_x = self.x + math.cos(proj_angle) * (self.radius + 25)
                front_y = self.y + math.sin(proj_angle) * (self.radius + 25)
                projectile = Projectile(front_x, front_y, proj_angle, 10, CYAN, 900, "player")  # Increased damage and speed
                projectiles.append(projectile)
                # Second shot for each position (doubled)
                projectile2 = Projectile(front_x - 15, front_y, proj_angle, 10, CYAN, 900, "player")
                projectiles.append(projectile2)
                
        elif current_power == 'laser':
            # Laser - 1 large high-damage beam
            proj_angle = -math.pi / 2  # Point straight up
            # Always spawn from front of ship, regardless of ship position
            front_x = self.x + math.cos(proj_angle) * (self.radius + 25)
            front_y = self.y + math.sin(proj_angle) * (self.radius + 25)
            projectile = Projectile(front_x, front_y, proj_angle, 25, PINK, 800, "player")  # High damage, fast speed
            projectiles.append(projectile)
                
        elif current_power == 'shield':
            # Shield - creates protective barrier
            self.shield_active = True
            self.shield_timer = 5.0  # Shield lasts 5 seconds
            projectiles = []  # Shield doesn't shoot projectiles
        
        # Decrease shots remaining for current power
        self.shots_remaining[current_power] -= 1
        if self.shots_remaining[current_power] <= 0:
            del self.shots_remaining[current_power]
            # Also remove from active_powerups if no shots remaining
            if current_power in self.active_powerups:
                del self.active_powerups[current_power]
            self.current_power_index = 0  # Reset index
        else:
            # Move to next power for variety
            self.current_power_index = (self.current_power_index + 1) % len(available_powers)
        
        return projectiles
    
    def activate_powerup(self, power_type, game_time=0):
        # Add power-up with 13 shots (allow multiple different powers to stack)
        if power_type == 'life_regen':
            # Life regen power heals 25% health immediately, just once
            heal_amount = int(self.max_hp * 0.25)
            self.hp = min(self.hp + heal_amount, self.max_hp)
            print(f"DEBUG: Life regen power healed {heal_amount} HP! New HP: {self.hp}")
            # Set display timer for 5 seconds
            self.life_regen_display_timer = 5.0
            # Create popup at collection point (need to get position from game)
            # Don't add life regen to active powers or shots - it's just a heal
            return
        elif power_type not in self.active_powerups:
            self.active_powerups[power_type] = 3.0  # 3 second duration instead of infinite
            self.shots_remaining[power_type] = 13  # 13 shots per power
            print(f"DEBUG: Collected new power: {power_type}")
            print(f"DEBUG: Active powers: {list(self.active_powerups.keys())}")
            print(f"DEBUG: Shots remaining: {self.shots_remaining}")
        else:
            print(f"DEBUG: Power {power_type} already active!")
    
    def update_game_time(self, dt):
        """Update player's game time from main game loop"""
        self.game_time += dt
        
        # Check if life regen timer has expired and add to active powers
        if self.life_regen_display_timer <= 0 and 'life_regen' not in self.active_powerups and self.game_time > 20.0:
            self.active_powerups['life_regen'] = 3.0
            self.shots_remaining['life_regen'] = 13
            print(f"DEBUG: Life regen power now available in active powers!")
            print(f"DEBUG: Active powers: {list(self.active_powerups.keys())}")
            print(f"DEBUG: Shots remaining: {self.shots_remaining}")
        
        if power_type == 'life_regen':
            # Life regen power heals 25% health immediately, just once
            heal_amount = int(self.max_hp * 0.25)
            self.hp = min(self.hp + heal_amount, self.max_hp)
            print(f"DEBUG: Life regen power healed {heal_amount} HP! New HP: {self.hp}")
            # Set display timer for 20 seconds before adding to active powers
            self.life_regen_display_timer = 20.0
            # Don't add life regen to active powers or shots initially - wait for timer
        elif power_type == 'rapid_fire':
            pass  # No additional effect needed
    
    def draw(self, screen):
        # Shield effect
        if self.shield_active:
            for i in range(3):
                alpha = 50 - i * 15
                shield_radius = self.radius + 5 + i * 3
                shield_surface = pygame.Surface((shield_radius * 2, shield_radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(shield_surface, (*GREEN, alpha), (shield_radius, shield_radius), shield_radius, 2)
                screen.blit(shield_surface, (self.x - shield_radius, self.y - shield_radius))
        
        # Draw fire trails first (behind ship)
        self.draw_engine_fire(screen)
        
        # New spaceship design based on the reference image
        # Main fuselage (elongated body)
        fuselage_length = self.radius * 2.5
        fuselage_width = self.radius * 0.8
        
        # Calculate fuselage points (elongated shape)
        fuselage_points = []
        # Front tip (pointed nose)
        front_x = self.x + math.cos(self.angle) * fuselage_length * 0.6
        front_y = self.y + math.sin(self.angle) * fuselage_length * 0.6
        fuselage_points.append((front_x, front_y))
        
        # Right side
        right_x = self.x + math.cos(self.angle - 1.3) * fuselage_width * 0.5
        right_y = self.y + math.sin(self.angle - 1.3) * fuselage_width * 0.5
        fuselage_points.append((right_x, right_y))
        
        # Back
        back_x = self.x - math.cos(self.angle) * fuselage_length * 0.4
        back_y = self.y - math.sin(self.angle) * fuselage_length * 0.4
        fuselage_points.append((back_x, back_y))
        
        # Left side
        left_x = self.x + math.cos(self.angle + 1.3) * fuselage_width * 0.5
        left_y = self.y + math.sin(self.angle + 1.3) * fuselage_width * 0.5
        fuselage_points.append((left_x, left_y))
        
        # Draw fuselage
        pygame.draw.polygon(screen, (150, 180, 220), fuselage_points)
        pygame.draw.polygon(screen, (100, 130, 170), fuselage_points, 2)
        
        # Wings
        wing_span = self.radius * 2.0
        wing_chord = self.radius * 0.6
        
        # Right wing
        right_wing_center_x = self.x + math.cos(self.angle - 1.57) * wing_span * 0.25  # Reduced from 0.4 to 0.25
        right_wing_center_y = self.y + math.sin(self.angle - 1.57) * wing_span * 0.25
        
        right_wing_points = []
        # Wing front edge
        wing_front_x = right_wing_center_x + math.cos(self.angle - 0.52) * wing_chord * 0.5  # -30 degrees (-0.52 radians)
        wing_front_y = right_wing_center_y + math.sin(self.angle - 0.52) * wing_chord * 0.5
        right_wing_points.append((wing_front_x, wing_front_y))
        
        # Wing tip
        wing_tip_x = right_wing_center_x + math.cos(self.angle - 1.57 - 0.52) * wing_span * 0.6
        wing_tip_y = right_wing_center_y + math.sin(self.angle - 1.57 - 0.52) * wing_span * 0.6
        right_wing_points.append((wing_tip_x, wing_tip_y))
        
        # Wing back edge
        wing_back_x = right_wing_center_x + math.cos(self.angle - 0.52) * (-wing_chord * 0.3)
        wing_back_y = right_wing_center_y + math.sin(self.angle - 0.52) * (-wing_chord * 0.3)
        right_wing_points.append((wing_back_x, wing_back_y))
        
        # Wing root
        wing_root_x = right_wing_center_x + math.cos(self.angle - 1.57 - 0.52) * wing_span * 0.2
        wing_root_y = right_wing_center_y + math.sin(self.angle - 1.57 - 0.52) * wing_span * 0.2
        right_wing_points.append((wing_root_x, wing_root_y))
        
        # Left wing (mirrored)
        left_wing_center_x = self.x + math.cos(self.angle + 1.57) * wing_span * 0.25  # Reduced from 0.4 to 0.25
        left_wing_center_y = self.y + math.sin(self.angle + 1.57) * wing_span * 0.25
        
        left_wing_points = []
        # Wing front edge
        left_wing_front_x = left_wing_center_x + math.cos(self.angle + 0.52) * wing_chord * 0.5  # +30 degrees (0.52 radians)
        left_wing_front_y = left_wing_center_y + math.sin(self.angle + 0.52) * wing_chord * 0.5
        left_wing_points.append((left_wing_front_x, left_wing_front_y))
        
        # Wing tip
        left_wing_tip_x = left_wing_center_x + math.cos(self.angle + 1.57 + 0.52) * wing_span * 0.6
        left_wing_tip_y = left_wing_center_y + math.sin(self.angle + 1.57 + 0.52) * wing_span * 0.6
        left_wing_points.append((left_wing_tip_x, left_wing_tip_y))
        
        # Wing back edge
        left_wing_back_x = left_wing_center_x + math.cos(self.angle + 0.52) * (-wing_chord * 0.3)
        left_wing_back_y = left_wing_center_y + math.sin(self.angle + 0.52) * (-wing_chord * 0.3)
        left_wing_points.append((left_wing_back_x, left_wing_back_y))
        
        # Wing root
        left_wing_root_x = left_wing_center_x + math.cos(self.angle + 1.57 + 0.52) * wing_span * 0.2
        left_wing_root_y = left_wing_center_y + math.sin(self.angle + 1.57 + 0.52) * wing_span * 0.2
        left_wing_points.append((left_wing_root_x, left_wing_root_y))
        
        # Wing colors based on active powers
        target_left_color = (80, 120, 160)  # Default dark blue
        target_left_outline_color = (120, 160, 200)  # Default light blue
        target_right_color = (80, 120, 160)  # Default dark blue
        target_right_outline_color = (120, 160, 200)  # Default light blue
        
        # Count weapon powers (exclude life_regen)
        weapon_powers = [power for power in self.active_powerups.keys() if power != 'life_regen']
        
        if len(weapon_powers) == 1:
            # One power - both wings get that color
            if 'rapid_fire' in weapon_powers:
                target_left_color = target_right_color = (200, 150, 50)  # Gold
                target_left_outline_color = target_right_outline_color = (255, 200, 100)  # Light gold
            elif 'triple_shot' in weapon_powers:
                target_left_color = target_right_color = (0, 100, 255)  # Blue
                target_left_outline_color = target_right_outline_color = (100, 150, 255)  # Light blue
            elif 'laser' in weapon_powers:
                target_left_color = target_right_color = (200, 50, 150)  # Pink
                target_left_outline_color = target_right_outline_color = (255, 100, 200)  # Light pink
                
        elif len(weapon_powers) == 2:
            # Two powers - different wing colors
            if 'rapid_fire' in weapon_powers:
                target_right_color = (200, 150, 50)  # Gold for rapid fire
                target_right_outline_color = (255, 200, 100)  # Light gold
            elif 'triple_shot' in weapon_powers:
                target_right_color = (0, 100, 255)  # Blue for triple shot
                target_right_outline_color = (100, 150, 255)  # Light blue
            elif 'laser' in weapon_powers:
                target_right_color = (200, 50, 150)  # Pink for laser
                target_right_outline_color = (255, 100, 200)  # Light pink
            
            # Left wing gets the other power color
            remaining_powers = [p for p in weapon_powers if p not in ['rapid_fire', 'triple_shot', 'laser']]
            if len(remaining_powers) > 0:
                if 'rapid_fire' in remaining_powers:
                    target_left_color = (200, 150, 50)  # Gold
                    target_left_outline_color = (255, 200, 100)  # Light gold
                elif 'triple_shot' in remaining_powers:
                    target_left_color = (0, 100, 255)  # Blue
                    target_left_outline_color = (100, 150, 255)  # Light blue
                elif 'laser' in remaining_powers:
                    target_left_color = (200, 50, 150)  # Pink
                    target_left_outline_color = (255, 100, 200)  # Light pink
            else:
                # If the first power was already assigned to right, assign the second to left
                if target_right_color == (200, 150, 50):  # Right is gold
                    target_left_color = (0, 100, 255)  # Left is blue
                    target_left_outline_color = (100, 150, 255)  # Light blue
                elif target_right_color == (0, 100, 255):  # Right is blue
                    target_left_color = (200, 50, 150)  # Left is pink
                    target_left_outline_color = (255, 100, 200)  # Light pink
                elif target_right_color == (200, 50, 150):  # Right is pink
                    target_left_color = (200, 150, 50)  # Left is gold
                    target_left_outline_color = (255, 200, 100)  # Light gold
                    
        elif len(weapon_powers) >= 3:
            # Three or more powers - both wings white
            target_left_color = target_right_color = (255, 255, 255)  # White
            target_left_outline_color = target_right_outline_color = (200, 200, 200)  # Light gray
        
        # Smooth color transition (initialize if not exists)
        if not hasattr(self, 'wing_colors'):
            self.wing_colors = {
                'left': target_left_color,
                'left_outline': target_left_outline_color,
                'right': target_right_color,
                'right_outline': target_right_outline_color
            }
        
        # Smoothly interpolate colors
        transition_speed = 0.1  # Speed of color change
        for wing in ['left', 'right', 'left_outline', 'right_outline']:
            current_color = self.wing_colors[wing]
            target_color = locals()[f'target_{wing}_color']
            
            # Interpolate each color channel
            new_color = tuple(
                int(current_color[i] + (target_color[i] - current_color[i]) * transition_speed)
                for i in range(3)
            )
            self.wing_colors[wing] = new_color
        
        # Use the smoothly transitioned colors
        left_wing_color = self.wing_colors['left']
        left_wing_outline_color = self.wing_colors['left_outline']
        right_wing_color = self.wing_colors['right']
        right_wing_outline_color = self.wing_colors['right_outline']
        
        # Draw wings with power colors (no contour)
        pygame.draw.polygon(screen, right_wing_color, right_wing_points)
        pygame.draw.polygon(screen, left_wing_color, left_wing_points)
        
        # Small tail wings (closer to the tail)
        tail_wing_span = self.radius * 1.2  # Smaller than main wings
        tail_wing_chord = self.radius * 0.4  # Smaller chord
        
        # Right tail wing
        right_tail_center_x = self.x - math.cos(self.angle) * fuselage_length * 0.3 + math.cos(self.angle - 1.57) * tail_wing_span * 0.2
        right_tail_center_y = self.y - math.sin(self.angle) * fuselage_length * 0.3 + math.sin(self.angle - 1.57) * tail_wing_span * 0.2
        
        right_tail_points = []
        # Tail wing front edge
        tail_front_x = right_tail_center_x + math.cos(self.angle - 0.3) * tail_wing_chord * 0.4
        tail_front_y = right_tail_center_y + math.sin(self.angle - 0.3) * tail_wing_chord * 0.4
        right_tail_points.append((tail_front_x, tail_front_y))
        
        # Tail wing tip
        tail_tip_x = right_tail_center_x + math.cos(self.angle - 1.57 - 0.2) * tail_wing_span * 0.4
        tail_tip_y = right_tail_center_y + math.sin(self.angle - 1.57 - 0.2) * tail_wing_span * 0.4
        right_tail_points.append((tail_tip_x, tail_tip_y))
        
        # Tail wing back edge
        tail_back_x = right_tail_center_x + math.cos(self.angle - 0.3) * (-tail_wing_chord * 0.2)
        tail_back_y = right_tail_center_y + math.sin(self.angle - 0.3) * (-tail_wing_chord * 0.2)
        right_tail_points.append((tail_back_x, tail_back_y))
        
        # Tail wing root
        tail_root_x = right_tail_center_x + math.cos(self.angle - 1.57 - 0.2) * tail_wing_span * 0.1
        tail_root_y = right_tail_center_y + math.sin(self.angle - 1.57 - 0.2) * tail_wing_span * 0.1
        right_tail_points.append((tail_root_x, tail_root_y))
        
        # Left tail wing (mirrored)
        left_tail_center_x = self.x - math.cos(self.angle) * fuselage_length * 0.3 + math.cos(self.angle + 1.57) * tail_wing_span * 0.2
        left_tail_center_y = self.y - math.sin(self.angle) * fuselage_length * 0.3 + math.sin(self.angle + 1.57) * tail_wing_span * 0.2
        
        left_tail_points = []
        # Tail wing front edge
        left_tail_front_x = left_tail_center_x + math.cos(self.angle + 0.3) * tail_wing_chord * 0.4
        left_tail_front_y = left_tail_center_y + math.sin(self.angle + 0.3) * tail_wing_chord * 0.4
        left_tail_points.append((left_tail_front_x, left_tail_front_y))
        
        # Tail wing tip
        left_tail_tip_x = left_tail_center_x + math.cos(self.angle + 1.57 + 0.2) * tail_wing_span * 0.4
        left_tail_tip_y = left_tail_center_y + math.sin(self.angle + 1.57 + 0.2) * tail_wing_span * 0.4
        left_tail_points.append((left_tail_tip_x, left_tail_tip_y))
        
        # Tail wing back edge
        left_tail_back_x = left_tail_center_x + math.cos(self.angle + 0.3) * (-tail_wing_chord * 0.2)
        left_tail_back_y = left_tail_center_y + math.sin(self.angle + 0.3) * (-tail_wing_chord * 0.2)
        left_tail_points.append((left_tail_back_x, left_tail_back_y))
        
        # Tail wing root
        left_tail_root_x = left_tail_center_x + math.cos(self.angle + 1.57 + 0.2) * tail_wing_span * 0.1
        left_tail_root_y = left_tail_center_y + math.sin(self.angle + 1.57 + 0.2) * tail_wing_span * 0.1
        left_tail_points.append((left_tail_root_x, left_tail_root_y))
        
        # Draw tail wings with darker color (no contour)
        tail_color = (80, 100, 140)  # Darker blue-gray
        pygame.draw.polygon(screen, tail_color, right_tail_points)
        pygame.draw.polygon(screen, tail_color, left_tail_points)
        
        # Cockpit
        cockpit_x = self.x + math.cos(self.angle) * fuselage_length * 0.2
        cockpit_y = self.y + math.sin(self.angle) * fuselage_length * 0.2
        pygame.draw.circle(screen, (100, 150, 200), (int(cockpit_x), int(cockpit_y)), int(self.radius * 0.3))
        pygame.draw.circle(screen, (200, 220, 255), (int(cockpit_x), int(cockpit_y)), int(self.radius * 0.2))
        
        # Engine glow
        engine_x = self.x - math.cos(self.angle) * fuselage_length * 0.4
        engine_y = self.y - math.sin(self.angle) * fuselage_length * 0.4
        pygame.draw.circle(screen, ORANGE, (int(engine_x), int(engine_y)), 6)
        pygame.draw.circle(screen, YELLOW, (int(engine_x), int(engine_y)), 3)
        
        # Movement indicators (drawn last, behind ship but visible)
        self.draw_movement_indicator(screen)
    
    def draw_engine_fire(self, screen):
        """Draw enhanced fire effects without trails from ship engines"""
        # Main engine fire without trails
        engine_x = self.x - math.cos(self.angle) * self.radius * 0.7
        engine_y = self.y - math.sin(self.angle) * self.radius * 0.7
        
        # Create fire particles for main engine only (no trails)
        for i in range(3):
            # Random fire offset
            fire_offset_x = random.uniform(-2, 2)
            fire_offset_y = random.uniform(-2, 2)
            fire_x = engine_x + fire_offset_x
            fire_y = engine_y + fire_offset_y
            
            # Fire gradient from yellow to red
            fire_colors = [(255, 255, 0), (255, 200, 0), (255, 140, 0), (255, 69, 0), (255, 0, 0)]
            for j, color in enumerate(fire_colors):
                fire_size = 6 - j
                fire_alpha = 255 - (j * 40)
                fire_surface = pygame.Surface((fire_size * 2, fire_size * 2), pygame.SRCALPHA)
                pygame.draw.circle(fire_surface, (*color, fire_alpha), (fire_size, fire_size), fire_size)
                screen.blit(fire_surface, (fire_x - fire_size, fire_y - fire_size))
        
        # Side engine fires without trails
        left_engine_x = self.x + math.cos(self.angle + 1.3) * self.radius * 0.5
        left_engine_y = self.y + math.sin(self.angle + 1.3) * self.radius * 0.5
        right_engine_x = self.x + math.cos(self.angle - 1.3) * self.radius * 0.5
        right_engine_y = self.y + math.sin(self.angle - 1.3) * self.radius * 0.5
        
        # Smaller fires for side engines (no trails)
        for engine_x, engine_y in [(left_engine_x, left_engine_y), (right_engine_x, right_engine_y)]:
            for i in range(2):
                fire_offset_x = random.uniform(-1, 1)
                fire_offset_y = random.uniform(-1, 1)
                fire_x = engine_x + fire_offset_x
                fire_y = engine_y + fire_offset_y
                
                fire_colors = [(255, 200, 0), (255, 140, 0), (255, 69, 0)]
                for j, color in enumerate(fire_colors):
                    fire_size = 4 - j
                    fire_alpha = 200 - (j * 50)
                    fire_surface = pygame.Surface((fire_size * 2, fire_size * 2), pygame.SRCALPHA)
                    pygame.draw.circle(fire_surface, (*color, fire_alpha), (fire_size, fire_size), fire_size)
                    screen.blit(fire_surface, (fire_x - fire_size, fire_y - fire_size))
    
    def draw_fire_trails(self, screen):
        """Draw smoother fire trails from back engine only"""
        # Update and draw fire trails with smoother physics
        for trail in self.fire_trails[:]:
            # Smoother physics with slight acceleration
            trail['vx'] *= 0.98  # Slight deceleration
            trail['vy'] *= 0.98
            trail['x'] += trail['vx'] * 0.016  # Assuming 60 FPS
            trail['y'] += trail['vy'] * 0.016
            trail['life'] -= 0.015  # Slower fade for smoother trails
            trail['age'] += 0.016  # Age for color variation
            trail['size'] *= 0.995  # Slower shrinking
            trail['size'] = max(0.5, trail['size'])  # Minimum size
            
            if trail['life'] > 0:
                # Enhanced color variation based on age
                base_color = trail['color']
                age_factor = min(1.0, trail['age'] * 2)  # Color gets darker with age
                
                # Calculate color with age-based darkening
                trail_color = (
                    int(base_color[0] * (1 - age_factor * 0.3)),
                    int(base_color[1] * (1 - age_factor * 0.2)),
                    int(base_color[2] * (1 - age_factor * 0.1))
                )
                
                # Draw smoother trail particle with enhanced effects
                alpha = int(trail['life'] * 200)  # Lower max alpha for smoother blending
                trail_surface = pygame.Surface((int(trail['size'] * 2), int(trail['size'] * 2)), pygame.SRCALPHA)
                
                # Multi-layer trail effect with smoother blending
                for layer in range(2):
                    layer_size = trail['size'] * (1 - layer * 0.4)
                    layer_alpha = alpha * (1 - layer * 0.3)
                    layer_color = (*trail_color, int(layer_alpha))
                    pygame.draw.circle(trail_surface, layer_color, (int(trail['size']), int(trail['size'])), int(layer_size))
                
                screen.blit(trail_surface, (trail['x'] - trail['size'], trail['y'] - trail['size']))
            else:
                self.fire_trails.remove(trail)
        
        # Limit trail count for performance
        if len(self.fire_trails) > 40:  # Reduced limit for performance
            self.fire_trails = self.fire_trails[-40:]     
    def draw_movement_indicator(self, screen):
        """Draw constantly moving fire indicators that are always active"""
        # Always show fire regardless of movement - constant animation
        pulse_speed = 5  # Medium pulsing speed like enemies
        glow_intensity = 0.4 + 0.3 * math.sin(self.animation_time * pulse_speed)
        
        # Always position at the very tail of the ship (back of ship)
        glow_x = self.x - math.cos(self.angle) * self.radius * 1.0
        glow_y = self.y - math.sin(self.angle) * self.radius * 1.0
        
        # Orange glow color like enemy fighters
        base_color = (255, 180, 100)
        
        # Draw larger natural glow
        glow_color = (
            int(base_color[0] * glow_intensity),
            int(base_color[1] * glow_intensity),
            int(base_color[2] * glow_intensity)
        )
        pygame.draw.circle(screen, glow_color, (int(glow_x), int(glow_y)), 8)  # Increased from 5 to 8
        
        # Inner brighter glow (larger)
        bright_color = (
            int(min(255, base_color[0] * 1.2 * glow_intensity)),
            int(min(255, base_color[1] * 1.2 * glow_intensity)),
            int(min(255, base_color[2] * 1.2 * glow_intensity))
        )
        pygame.draw.circle(screen, bright_color, (int(glow_x), int(glow_y)), 5)  # Increased from 3 to 5
        
        # Core bright center (larger)
        core_color = (
            int(min(255, base_color[0] * 1.5 * glow_intensity)),
            int(min(255, base_color[1] * 1.5 * glow_intensity)),
            int(min(255, base_color[2] * 1.5 * glow_intensity))
        )
        pygame.draw.circle(screen, core_color, (int(glow_x), int(glow_y)), 3)  # Added core glow
        
        # Additional side glows like enemy fighters (positioned at tail sides, larger)
        # Left side glow at tail
        left_glow_x = self.x + math.cos(self.angle + 1.5) * self.radius * 0.6
        left_glow_y = self.y + math.sin(self.angle + 1.5) * self.radius * 0.6
        pygame.draw.circle(screen, glow_color, (int(left_glow_x), int(left_glow_y)), 5)  # Increased from 3 to 5
        pygame.draw.circle(screen, bright_color, (int(left_glow_x), int(left_glow_y)), 3)  # Increased from 2 to 3
        
        # Right side glow at tail
        right_glow_x = self.x + math.cos(self.angle - 1.5) * self.radius * 0.6
        right_glow_y = self.y + math.sin(self.angle - 1.5) * self.radius * 0.6
        pygame.draw.circle(screen, glow_color, (int(right_glow_x), int(right_glow_y)), 5)  # Increased from 3 to 5
        pygame.draw.circle(screen, bright_color, (int(right_glow_x), int(right_glow_y)), 3)  # Increased from 2 to 3

class SpaceAnalyticsGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
        pygame.display.set_caption("Space Analytics Warrior")
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState.MENU
        self.game_time = 0  # Initialize game_time before creating player
        
        # Sound system - initialize BEFORE creating player
        self.sound_manager = SoundManager()
        self.sound_manager.load_sounds()
        
        # Reset game
        self.player = SpacePlayer(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100, game_time=self.game_time, sound_manager=self.sound_manager)
        self.enemies = []
        self.projectiles = []
        self.powerups = []
        self.score_popups = []  # Add score popups list
        self.stars = [Star() for _ in range(100)]  # Moving stars background
        
        # Analytics tracking
        self.analytics = {
            'powerups_collected': {
                'rapid_fire': 0,
                'triple_shot': 0,
                'laser': 0,
                'shield': 0,
                'life_regen': 0
            },
            'enemies_destroyed': {
                'drone': 0,
                'fighter': 0,
                'battleship': 0
            },
            'total_shots_fired': 0,
            'total_damage_dealt': 0,
            'total_damage_taken': 0,
            'powerups_spawned': 0,
            'enemies_spawned': 0
        }
        self.game_time = 0  # Add game_time attribute
        
        # Stars
        self.stars = [Star() for _ in range(100)]
        
        # Timers
        self.spawn_timer = 0
        self.powerup_timer = 0
        self.game_time = 0
        
        # Fonts
        self.title_font = pygame.font.Font(None, 72)
        self.ui_font = pygame.font.Font(None, 28)
        self.small_font = pygame.font.Font(None, 24)
        
    def spawn_enemy(self):
        x = random.randint(50, SCREEN_WIDTH - 50)
        y = random.randint(-50, -20)  # Spawn at top
        enemy_type = random.choice(['drone', 'fighter', 'battleship'])
        self.enemies.append(SpaceEnemy(x, y, enemy_type, self.sound_manager))
        # Track analytics
        self.analytics['enemies_spawned'] += 1
        
    def spawn_powerup(self):
        x = random.randint(50, SCREEN_WIDTH - 50)
        y = random.randint(50, SCREEN_HEIGHT - 200)
        power_type = random.choice(['rapid_fire', 'triple_shot', 'laser', 'life_regen'])
        self.powerups.append(PowerUp(x, y, power_type))
        # Track analytics
        self.analytics['powerups_spawned'] += 1
        
    def check_collisions(self):
        # Player projectiles vs enemies
        for projectile in self.projectiles[:]:
            if projectile.lifetime <= 0:
                if projectile in self.projectiles:
                    self.projectiles.remove(projectile)
                continue
                
            if projectile.owner == "player":
                for enemy in self.enemies[:]:
                    dist = math.sqrt((projectile.x - enemy.x)**2 + (projectile.y - enemy.y)**2)
                    if dist < projectile.radius + enemy.radius:
                        enemy.hp -= projectile.damage
                        # Track analytics
                        self.analytics['total_damage_dealt'] += projectile.damage
                        if projectile in self.projectiles:
                            self.projectiles.remove(projectile)
                        
                        if enemy.hp <= 0:
                            self.player.score += 10
                            # Track analytics for enemy destruction
                            self.analytics['enemies_destroyed'][enemy.enemy_type] += 1
                            # Show business analytics popup with enemy color
                            business_meaning = {
                                'drone': 'Revenue +$50,050',
                                'fighter': 'Market Share +2%',
                                'battleship': 'Units Sold +200'
                            }
                            meaning = business_meaning.get(enemy.enemy_type, 'Unknown')
                            # Use same color as enemy type
                            enemy_colors = {
                                'drone': (255, 215, 0),    # Gold/Orange - Revenue color
                                'fighter': (0, 128, 255),    # Blue - Corporate color  
                                'battleship': (128, 0, 128)   # Purple - Executive color
                            }
                            popup_color = enemy_colors.get(enemy.enemy_type, (255, 255, 255))
                            popup = ScorePopup(enemy.x, enemy.y, f"{enemy.enemy_type.title()}: {meaning}", popup_color)
                            self.score_popups.append(popup)
                            self.enemies.remove(enemy)
                            # Play explosion sound
                            self.sound_manager.play_explosion_sound()
        
        # Enemy projectiles vs player
        for projectile in self.projectiles[:]:
            if projectile.lifetime <= 0:
                if projectile in self.projectiles:
                    self.projectiles.remove(projectile)
                continue
                
            if projectile.owner == "enemy":
                dist = math.sqrt((projectile.x - self.player.x)**2 + (projectile.y - self.player.y)**2)
                if dist < projectile.radius + self.player.radius:
                    print(f"DEBUG: Player hit by enemy projectile! Damage: {projectile.damage}, Shield: {self.player.shield_active}")
                    if not self.player.shield_active:
                        # Track analytics
                        self.analytics['total_damage_taken'] += projectile.damage
                        self.player.hp -= projectile.damage
                        print(f"DEBUG: Player HP after hit: {self.player.hp}")
                        # Play hit sound
                        self.sound_manager.play_hit_sound()
                    if projectile in self.projectiles:
                        self.projectiles.remove(projectile)
        
        # Player vs powerups
        for powerup in self.powerups[:]:
            if not powerup.collected:
                dist = math.sqrt((self.player.x - powerup.x)**2 + (self.player.y - powerup.y)**2)
                if dist < self.player.radius + powerup.radius:
                    powerup.collected = True
                    self.player.activate_powerup(powerup.power_type, self.game_time)
                    self.player.score += 25
                    self.powerups.remove(powerup)
                    # Play powerup sound
                    self.sound_manager.play_powerup_sound()
        
        # Player vs enemies (collision damage)
        for enemy in self.enemies:
            dist = math.sqrt((self.player.x - enemy.x)**2 + (self.player.y - enemy.y)**2)
            if dist < self.player.radius + enemy.radius:
                print(f"DEBUG: Player collided with enemy! Shield: {self.player.shield_active}")
                if not self.player.shield_active:
                    self.player.hp -= 20
                    print(f"DEBUG: Player HP after collision: {self.player.hp}")
                    # Play hit sound
                    self.sound_manager.play_hit_sound()
                # Push enemy away
                dx = self.player.x - enemy.x
                dy = self.player.y - enemy.y
                distance = math.sqrt(dx**2 + dy**2)
                if distance > 0:
                    enemy.x -= (dx / distance) * 50
                    enemy.y -= (dy / distance) * 50
        
        # Remove off-screen projectiles
        self.projectiles = [p for p in self.projectiles if 
                           0 <= p.x <= SCREEN_WIDTH and 0 <= p.y <= SCREEN_HEIGHT and p.lifetime > 0]
        # Power-ups display (no countdowns)
        y_offset = 80
        if self.player.active_powerups or self.player.life_regen_display_timer > 0:
            power_text = self.small_font.render("ACTIVE POWERS:", True, WHITE)
            self.screen.blit(power_text, (10, y_offset))
            y_offset += 25
            
            # Show life regen based on timer
            if self.player.life_regen_display_timer > 0:
                regen_text = self.small_font.render("LIFE REGEN", True, GREEN)
                self.screen.blit(regen_text, (10, y_offset))
                y_offset += 20
            
            # Show weapon powers with shots
            weapon_shots = {k: v for k, v in self.player.shots_remaining.items() if k != 'life_regen'}
            if len(weapon_shots) == 0:
                no_shots = self.small_font.render("No weapon power-ups collected", True, WHITE)
                self.screen.blit(no_shots, (10, y_offset))
                y_offset += 20
            else:
                for power_type, shots in weapon_shots.items():
                    # Color code by power type
                    power_colors = {
                        'rapid_fire': YELLOW,
                        'triple_shot': BLUE,
                        'laser': PINK
                    }
                    color = power_colors.get(power_type, WHITE)
                    
                    # Display power name and shots remaining
                    power_text = self.small_font.render(f"{power_type.replace('_', ' ').title()}: {shots}", True, color)
                    self.screen.blit(power_text, (10, y_offset))
                    y_offset += 20
                    
                    # Show visual shot counter (dots)
                    for i in range(min(shots, 13)):  # Show max 13 dots
                        dot_x = 10 + (i % 13) * 8
                        dot_y = y_offset + 5
                        pygame.draw.circle(self.screen, color, (dot_x, dot_y), 3)
                    y_offset += 15
        hp_text = self.small_font.render(f"HP: {self.player.hp}/{self.player.max_hp}", True, WHITE)
        self.screen.blit(hp_text, (15, 40))
        
                
        # Shooting status
        if self.player.can_shoot:
            shoot_text = self.small_font.render("READY TO FIRE! Press SPACE", True, GREEN)
            self.screen.blit(shoot_text, (SCREEN_WIDTH - 250, 10))
        else:
            collect_text = self.small_font.render("Collect power-ups to shoot!", True, YELLOW)
            self.screen.blit(collect_text, (SCREEN_WIDTH - 250, 10))
        
    def draw_ui(self):
        # Score
        score_text = self.ui_font.render(f"Score: {self.player.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # HP Bar
        bar_width = 200
        bar_height = 20
        bar_x = 10
        bar_y = 40
        pygame.draw.rect(self.screen, RED, (bar_x, bar_y, bar_width, bar_height))
        hp_width = int(bar_width * (self.player.hp / self.player.max_hp))
        pygame.draw.rect(self.screen, GREEN, (bar_x, bar_y, hp_width, bar_height))
        
        # Shots counter on the left side
        y_offset = 80
        shots_title = self.small_font.render("SHOTS REMAINING:", True, WHITE)
        self.screen.blit(shots_title, (10, y_offset))
        y_offset += 25
        
        # Filter out shield from shots display since it's not a weapon
        weapon_shots = {k: v for k, v in self.player.shots_remaining.items() if k != 'shield'}
        
        if len(weapon_shots) == 0:
            no_shots = self.small_font.render("No weapon power-ups collected", True, WHITE)
            self.screen.blit(no_shots, (10, y_offset))
        else:
            for power_type, shots in weapon_shots.items():
                # Color code by power type
                power_colors = {
                    'rapid_fire': YELLOW,
                    'triple_shot': BLUE,
                    'laser': PINK
                }
                color = power_colors.get(power_type, WHITE)
                
                # Display power name and shots remaining
                power_text = self.small_font.render(f"{power_type.replace('_', ' ').title()}: {shots}", True, color)
                self.screen.blit(power_text, (10, y_offset))
                y_offset += 20
                
                # Show visual shot counter (dots)
                for i in range(min(shots, 13)):  # Show max 13 dots
                    dot_x = 10 + (i % 13) * 8
                    dot_y = y_offset + 5
                    pygame.draw.circle(self.screen, color, (dot_x, dot_y), 3)
                y_offset += 15
        hp_text = self.small_font.render(f"HP: {self.player.hp}/{self.player.max_hp}", True, WHITE)
        self.screen.blit(hp_text, (15, 40))
        
                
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
            "Press ENTER to start",
            "Press ESC to quit"
        ]
        
        y_offset = 280
        for instruction in instructions:
            if "Rapid Fire" in instruction:
                color = YELLOW
            elif "Triple Shot" in instruction:
                color = BLUE
            elif "Laser" in instruction:
                color = PINK
            elif "Shield" in instruction:
                color = GREEN
            else:
                color = WHITE if not instruction.startswith("  ") else YELLOW
            
            text = self.small_font.render(instruction, True, color)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 25
            
    def draw_game_over(self):
        # Colorful game over display
        game_over_text = self.title_font.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(game_over_text, game_over_rect)
        
        # Final score
        score_text = self.ui_font.render(f"Final Score: {self.player.score}", True, WHITE)
        score_text_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 140))
        self.screen.blit(score_text, score_text_rect)
        
        # Analytics Summary
        analytics_title = self.ui_font.render("MISSION ANALYTICS", True, CYAN)
        analytics_rect = analytics_title.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(analytics_title, analytics_rect)
        
        # Power-ups collected
        y_offset = 240
        powerup_title = self.small_font.render("Power-ups Collected:", True, WHITE)
        powerup_rect = powerup_title.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
        self.screen.blit(powerup_title, powerup_rect)
        y_offset += 25
        
        powerup_colors = {
            'rapid_fire': YELLOW,
            'triple_shot': BLUE,
            'laser': PINK,
            'shield': GREEN,
            'life_regen': GREEN
        }
        
        for power_type, count in self.analytics['powerups_collected'].items():
            if count > 0:
                color = powerup_colors.get(power_type, WHITE)
                power_text = self.small_font.render(f"  {power_type.replace('_', ' ').title()}: {count}", True, color)
                power_text_rect = power_text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
                self.screen.blit(power_text, power_text_rect)
                y_offset += 25  # Increased spacing to prevent overlap
        
        # Enemies destroyed
        y_offset += 10
        enemy_title = self.small_font.render("Enemies Destroyed:", True, WHITE)
        enemy_rect = enemy_title.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
        self.screen.blit(enemy_title, enemy_rect)
        y_offset += 25
        
        # Individual enemy counts with business colors
        enemy_colors = {
            'drone': (255, 215, 0),    # Gold/Orange - Revenue color
            'fighter': (0, 128, 255),    # Blue - Corporate color  
            'battleship': (128, 0, 128)   # Purple - Executive color
        }
        
        for enemy_type, count in self.analytics['enemies_destroyed'].items():
            if count > 0:
                color = enemy_colors.get(enemy_type, WHITE)
                enemy_text = self.small_font.render(f"  {enemy_type.title()}: {count}", True, color)
                enemy_text_rect = enemy_text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
                self.screen.blit(enemy_text, enemy_text_rect)
                y_offset += 25  # Increased spacing to prevent overlap
        
        # Calculate totals with base revenue
        base_revenue_per_kill = 50000  # Base revenue for each enemy kill
        total_revenue = self.analytics['enemies_destroyed']['drone'] * 50 + (self.analytics['enemies_destroyed']['drone'] * base_revenue_per_kill)
        total_market_share = self.analytics['enemies_destroyed']['fighter'] * 2  # Changed from 15% to 2%
        total_units_sold = self.analytics['enemies_destroyed']['battleship'] * 200
        
        # Display totals
        y_offset += 10
        
        totals = [
            f"Total Revenue: ${total_revenue:,}",
            f"Market Share: {total_market_share}%",
            f"Units Sold: {total_units_sold}"
        ]
        
        for i, total_text in enumerate(totals):
            color = WHITE if i == 1 else (255, 255, 200)  # Highlight middle item
            text = self.small_font.render(total_text, True, color)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 25  # Update y_offset after each total
        
        # Combat stats (start after analytics with more spacing)
        y_offset += 30  # Extra spacing before combat stats
        combat_title = self.small_font.render("Combat Statistics:", True, WHITE)
        combat_rect = combat_title.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
        self.screen.blit(combat_title, combat_rect)
        y_offset += 25
        
        stats = [
            f"Shots Fired: {self.analytics['total_shots_fired']}",
            f"Damage Dealt: {self.analytics['total_damage_dealt']}",
            f"Damage Taken: {self.analytics['total_damage_taken']}",
            f"Power-ups Spawned: {self.analytics['powerups_spawned']}",
            f"Enemies Spawned: {self.analytics['enemies_spawned']}"
        ]
        
        for stat in stats:
            stat_text = self.small_font.render(stat, True, WHITE)
            stat_rect = stat_text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(stat_text, stat_rect)
            y_offset += 25  # Increased spacing to prevent overlap
        
        # Restart instruction
        restart_text = self.small_font.render("Press ENTER to play again or ESC to quit", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        self.screen.blit(restart_text, restart_rect)
        
    def reset_game(self):
        self.player = SpacePlayer(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100, game_time=self.game_time, sound_manager=self.sound_manager)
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
                            # Stop all sounds when exiting from game over or menu
                            self.sound_manager.stop_all_sounds()
                            self.running = False
                    elif event.key == pygame.K_p:
                        if self.state == GameState.PLAYING:
                            self.state = GameState.PAUSED
                        elif self.state == GameState.PAUSED:
                            self.state = GameState.PLAYING
                    elif event.key == pygame.K_RETURN:
                        if self.state == GameState.MENU:
                            self.state = GameState.PLAYING
                            self.reset_game()
                        elif self.state == GameState.GAME_OVER:
                            # Stop all sounds when restarting from game over
                            self.sound_manager.stop_all_sounds()
                            self.state = GameState.PLAYING
                            self.reset_game()
                    elif event.key == pygame.K_SPACE:
                        if self.state == GameState.PLAYING:
                            # Shoot on SPACE press (not hold)
                            new_projectiles = self.player.shoot()
                            # Track analytics
                            self.analytics['total_shots_fired'] += len(new_projectiles)
                            self.projectiles.extend(new_projectiles)
                    elif event.key == pygame.K_p:
                        if self.state == GameState.PAUSED:
                            self.state = GameState.PLAYING
                            
            # Update game logic
            if self.state == GameState.PLAYING:
                keys = pygame.key.get_pressed()
                self.player.update(dt, keys)
                
                # Shooting only on SPACE press (not hold)
                # Removed continuous shooting - now only shoots on key press
                
                # Update stars
                for star in self.stars:
                    star.update(dt)
                
                # Update game objects
                for enemy in self.enemies:
                    enemy_projectiles = enemy.update(dt, self.player.x, self.player.y)
                    if enemy_projectiles:
                        if isinstance(enemy_projectiles, list):
                            # Multiple projectiles from fighter enemy
                            self.projectiles.extend(enemy_projectiles)
                        else:
                            # Single projectile from drone/default enemy
                            self.projectiles.append(enemy_projectiles)
                
                # Update score popups
                for popup in self.score_popups[:]:
                    popup.update(dt)
                    if popup.lifetime <= 0:
                        self.score_popups.remove(popup)
                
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
                    # Start fading out music when game over begins
                    self.sound_manager.fade_out_music(duration=3.0)
                    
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
                    
                # Draw score popups
                for popup in self.score_popups:
                    popup.draw(self.screen, self.small_font)
                    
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
                # Clean background for game over
                self.screen.fill(BLACK)
                for star in self.stars:
                    star.draw(self.screen)
                
                self.draw_game_over()
                
            pygame.display.flip()
            
        pygame.quit()

if __name__ == "__main__":
    game = SpaceAnalyticsGame()
    game.run()
