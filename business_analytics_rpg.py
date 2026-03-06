import random
import time
import os
from dataclasses import dataclass
from typing import List, Dict, Tuple

@dataclass
class Character:
    name: str
    x: int
    y: int
    level: int
    hp: int
    max_hp: int
    analytics_power: int
    business_intelligence: int
    data_visualization: int
    experience: int
    
    def display_stats(self):
        return f"""
╔════════════════════════════════╗
║     {self.name:^20}     ║
╠════════════════════════════════╣
║ Level: {self.level:<24} ║
║ HP: {self.hp}/{self.max_hp:<22} ║
║ EXP: {self.experience:<23} ║
╠════════════════════════════════╣
║ 📊 Analytics Power: {self.analytics_power:<10} ║
║ 🧠 Business Intel: {self.business_intelligence:<10} ║
║ 📈 Data Viz: {self.data_visualization:<13} ║
╚════════════════════════════════╝"""

class BusinessAnalyticsRPG:
    def __init__(self):
        self.world_width = 20
        self.world_height = 10
        self.player = Character(
            name="Data Warrior",
            x=1, y=1,
            level=1, hp=100, max_hp=100,
            analytics_power=10, business_intelligence=8, data_visualization=5,
            experience=0
        )
        self.data_points = self.generate_data_points()
        self.enemies = self.generate_enemies()
        self.npcs = self.generate_npcs()
        self.game_running = True
        
    def generate_data_points(self) -> List[Dict]:
        """Generate collectible data points on the map"""
        points = []
        for _ in range(8):
            points.append({
                'x': random.randint(0, self.world_width-1),
                'y': random.randint(0, self.world_height-1),
                'type': random.choice(['sales', 'customer', 'market', 'financial']),
                'value': random.randint(10, 50)
            })
        return points
    
    def generate_enemies(self) -> List[Dict]:
        """Generate data corruption enemies"""
        enemies = []
        enemy_types = [
            {'name': 'Bad Data', 'symbol': '👾', 'hp': 30, 'power': 5},
            {'name': 'Outlier', 'symbol': '💀', 'hp': 50, 'power': 8},
            {'name': 'Corruption', 'symbol': '👹', 'hp': 70, 'power': 12}
        ]
        
        for _ in range(5):
            enemy_type = random.choice(enemy_types)
            enemies.append({
                'x': random.randint(0, self.world_width-1),
                'y': random.randint(0, self.world_height-1),
                'name': enemy_type['name'],
                'symbol': enemy_type['symbol'],
                'hp': enemy_type['hp'],
                'max_hp': enemy_type['hp'],
                'power': enemy_type['power']
            })
        return enemies
    
    def generate_npcs(self) -> List[Dict]:
        """Generate NPCs that give quests"""
        npcs = [
            {'x': 10, 'y': 5, 'name': 'CEO', 'symbol': '👔', 'quest': 'Analyze Q3 sales data'},
            {'x': 15, 'y': 8, 'name': 'CTO', 'symbol': '👨‍💻', 'quest': 'Optimize data pipeline'},
            {'x': 5, 'y': 7, 'name': 'Analyst', 'symbol': '👩‍💼', 'quest': 'Create dashboard'}
        ]
        return npcs
    
    def render_world(self):
        """Render the game world with top-down view"""
        os.system('clear' if os.name == 'posix' else 'cls')
        
        print("╔" + "═" * (self.world_width * 2) + "╗")
        
        for y in range(self.world_height):
            print("║", end="")
            for x in range(self.world_width):
                # Check if player is here
                if self.player.x == x and self.player.y == y:
                    print("🦸", end=" ")
                # Check for enemies
                elif any(e['x'] == x and e['y'] == y for e in self.enemies):
                    enemy = next(e for e in self.enemies if e['x'] == x and e['y'] == y)
                    print(enemy['symbol'], end=" ")
                # Check for NPCs
                elif any(n['x'] == x and n['y'] == y for n in self.npcs):
                    npc = next(n for n in self.npcs if n['x'] == x and n['y'] == y)
                    print(npc['symbol'], end=" ")
                # Check for data points
                elif any(d['x'] == x and d['y'] == y for d in self.data_points):
                    print("💎", end=" ")
                else:
                    print("· ", end="")
            print("║")
        
        print("╚" + "═" * (self.world_width * 2) + "╝")
        print("\nControls: WASD=Move, Q=Quest, I=Stats, X=Attack, Quit=Exit")
    
    def move_player(self, dx: int, dy: int):
        """Move the player character"""
        new_x = self.player.x + dx
        new_y = self.player.y + dy
        
        # Check boundaries
        if 0 <= new_x < self.world_width and 0 <= new_y < self.world_height:
            # Check for enemy collision
            enemy = next((e for e in self.enemies if e['x'] == new_x and e['y'] == new_y), None)
            if enemy:
                self.start_battle(enemy)
                return
            
            # Check for NPC collision
            npc = next((n for n in self.npcs if n['x'] == new_x and n['y'] == new_y), None)
            if npc:
                self.interact_with_npc(npc)
                return
            
            self.player.x = new_x
            self.player.y = new_y
            
            # Check for data point collection
            data_point = next((d for d in self.data_points if d['x'] == new_x and d['y'] == new_y), None)
            if data_point:
                self.collect_data_point(data_point)
    
    def collect_data_point(self, data_point):
        """Collect a data point and gain experience"""
        self.data_points.remove(data_point)
        exp_gained = data_point['value']
        self.player.experience += exp_gained
        print(f"\n💎 Collected {data_point['type']} data! +{exp_gained} EXP")
        
        # Level up check
        if self.player.experience >= self.player.level * 100:
            self.level_up()
        
        time.sleep(1)
    
    def level_up(self):
        """Level up the character"""
        self.player.level += 1
        self.player.max_hp += 20
        self.player.hp = self.player.max_hp
        self.player.analytics_power += 5
        self.player.business_intelligence += 3
        self.player.data_visualization += 2
        print(f"\n🎉 LEVEL UP! You are now level {self.player.level}!")
        time.sleep(2)
    
    def start_battle(self, enemy):
        """Start a battle with an enemy"""
        print(f"\n⚔️ Battle started with {enemy['name']} {enemy['symbol']}!")
        print(f"Enemy HP: {enemy['hp']}/{enemy['max_hp']}")
        
        while enemy['hp'] > 0 and self.player.hp > 0:
            print(f"\nYour HP: {self.player.hp}/{self.player.max_hp}")
            print("Choose action: (A)ttack, (D)efend, (R)un")
            action = input("> ").upper()
            
            if action == 'A':
                damage = self.player.analytics_power + random.randint(-5, 5)
                enemy['hp'] -= damage
                print(f"You deal {damage} damage with Analytics Power!")
                
                if enemy['hp'] > 0:
                    enemy_damage = enemy['power'] + random.randint(-3, 3)
                    self.player.hp -= enemy_damage
                    print(f"{enemy['name']} deals {enemy_damage} damage!")
                    
            elif action == 'D':
                print("You defend, reducing damage!")
                enemy_damage = max(1, enemy['power'] // 2 + random.randint(-2, 2))
                self.player.hp -= enemy_damage
                print(f"{enemy['name']} deals only {enemy_damage} damage!")
                
            elif action == 'R':
                if random.random() < 0.5:
                    print("You escaped successfully!")
                    self.move_player(random.randint(-1, 1), random.randint(-1, 1))
                    return
                else:
                    print("Failed to escape!")
                    enemy_damage = enemy['power']
                    self.player.hp -= enemy_damage
                    print(f"{enemy['name']} deals {enemy_damage} damage!")
            
            time.sleep(1)
        
        if enemy['hp'] <= 0:
            print(f"\n🎉 Victory! You defeated {enemy['name']}!")
            self.enemies.remove(enemy)
            self.player.experience += 30
            self.player.analytics_power += 2
            print("+30 EXP, +2 Analytics Power")
            time.sleep(2)
        elif self.player.hp <= 0:
            print("\n💀 You were defeated! Game Over!")
            self.game_running = False
    
    def interact_with_npc(self, npc):
        """Interact with an NPC"""
        print(f"\n💬 {npc['name']}: {npc['quest']}")
        print("Complete this quest to gain rewards!")
        time.sleep(2)
    
    def show_quests(self):
        """Display active quests"""
        print("\n📋 ACTIVE QUESTS:")
        for npc in self.npcs:
            print(f"• {npc['name']}: {npc['quest']}")
        input("\nPress Enter to continue...")
    
    def show_stats(self):
        """Display character stats"""
        print(self.player.display_stats())
        input("\nPress Enter to continue...")
    
    def game_loop(self):
        """Main game loop"""
        print("🎮 Welcome to Business Analytics RPG!")
        print("You are a Data Warrior on a quest to clean up corrupted data!")
        time.sleep(3)
        
        while self.game_running:
            self.render_world()
            
            command = input("\n> ").lower()
            
            if command == 'w':
                self.move_player(0, -1)
            elif command == 's':
                self.move_player(0, 1)
            elif command == 'a':
                self.move_player(-1, 0)
            elif command == 'd':
                self.move_player(1, 0)
            elif command == 'q':
                self.show_quests()
            elif command == 'i':
                self.show_stats()
            elif command == 'x':
                # Attack in current direction
                print("Which direction to attack? (WASD)")
                direction = input("> ").lower()
                dx, dy = 0, 0
                if direction == 'w': dy = -1
                elif direction == 's': dy = 1
                elif direction == 'a': dx = -1
                elif direction == 'd': dx = 1
                
                target_x = self.player.x + dx
                target_y = self.player.y + dy
                enemy = next((e for e in self.enemies if e['x'] == target_x and e['y'] == target_y), None)
                if enemy:
                    self.start_battle(enemy)
            elif command == 'quit':
                self.game_running = False
                print("Thanks for playing!")
        
        print(f"\n🏁 Game Over! Final Stats:")
        print(f"Level: {self.player.level}")
        print(f"Experience: {self.player.experience}")
        print(f"Analytics Power: {self.player.analytics_power}")

if __name__ == "__main__":
    game = BusinessAnalyticsRPG()
    game.game_loop()
