import random
import json
from datetime import datetime, timedelta

class DataDetective:
    def __init__(self):
        self.score = 0
        self.current_case = None
        self.cases = self.generate_cases()
        
    def generate_cases(self):
        """Generate different business scenarios for players to solve"""
        return [
            {
                "id": 1,
                "title": "Mysterious Sales Drop",
                "description": "Sales dropped 30% last month. Find out why!",
                "data": {
                    "monthly_sales": [45000, 48000, 52000, 35000],
                    "product_performance": {
                        "Product A": [15000, 16000, 17000, 8000],
                        "Product B": [20000, 21000, 22000, 18000],
                        "Product C": [10000, 11000, 13000, 9000]
                    },
                    "customer_complaints": {
                        "Quality": 5,
                        "Price": 15,
                        "Service": 3,
                        "Availability": 25
                    }
                },
                "solution": "Product availability issues - 25 complaints about stock shortages",
                "hints": ["Check customer complaints", "Look at product performance", "Compare monthly trends"]
            },
            {
                "id": 2,
                "title": "Marketing ROI Mystery",
                "description": "Which marketing channel gives the best return?",
                "data": {
                    "channels": {
                        "Social Media": {"cost": 5000, "revenue": 15000, "customers": 150},
                        "Email": {"cost": 2000, "revenue": 12000, "customers": 80},
                        "Google Ads": {"cost": 8000, "revenue": 20000, "customers": 120},
                        "TV": {"cost": 15000, "revenue": 18000, "customers": 90}
                    }
                },
                "solution": "Email marketing has highest ROI (6:1)",
                "hints": ["Calculate ROI for each channel", "Consider cost vs revenue", "Don't forget customer acquisition"]
            }
        ]
    
    def display_data(self, data):
        """Format and display data for analysis"""
        print("\n" + "="*50)
        print("📊 AVAILABLE DATA")
        print("="*50)
        
        if isinstance(data, dict):
            for key, value in data.items():
                print(f"\n🔍 {key.upper()}:")
                if isinstance(value, dict):
                    for sub_key, sub_value in value.items():
                        if isinstance(sub_value, dict):
                            print(f"  {sub_key}:")
                            for k, v in sub_value.items():
                                print(f"    - {k}: ${v:,}")
                        else:
                            print(f"  {sub_key}: {sub_value}")
                else:
                    print(f"  {value}")
        elif isinstance(data, list):
            for i, item in enumerate(data):
                print(f"  Month {i+1}: ${item:,}")
    
    def get_user_analysis(self):
        """Get player's analysis of the data"""
        print("\n" + "="*50)
        print("🕵️ YOUR ANALYSIS")
        print("="*50)
        print("Based on the data, what's your conclusion?")
        print("Type your answer or 'hint' for a clue:")
        
        return input("\n> ").strip()
    
    def provide_hint(self, case):
        """Give hints to help the player"""
        if not hasattr(self, 'hint_index'):
            self.hint_index = 0
        
        if self.hint_index < len(case["hints"]):
            print(f"\n💡 Hint {self.hint_index + 1}: {case['hints'][self.hint_index]}")
            self.hint_index += 1
        else:
            print("\n❌ No more hints available!")
    
    def check_answer(self, user_answer, correct_answer):
        """Check if the player's answer is correct"""
        user_lower = user_answer.lower()
        correct_lower = correct_answer.lower()
        
        # Simple keyword matching for flexibility
        keywords = correct_lower.split()
        matches = sum(1 for keyword in keywords if keyword in user_lower)
        
        return matches >= len(keywords) // 2  # At least half the keywords match
    
    def play_case(self, case):
        """Play a single case"""
        self.current_case = case
        self.hint_index = 0
        
        print(f"\n🎯 CASE {case['id']}: {case['title']}")
        print(f"📝 {case['description']}")
        
        self.display_data(case["data"])
        
        while True:
            user_answer = self.get_user_analysis()
            
            if user_answer.lower() == 'hint':
                self.provide_hint(case)
                continue
            elif user_answer.lower() == 'quit':
                return False
            
            if self.check_answer(user_answer, case["solution"]):
                print(f"\n🎉 CORRECT! {case['solution']}")
                self.score += 100
                print(f"🏆 Score: {self.score}")
                return True
            else:
                print(f"\n❌ Not quite right. Try again or type 'hint'!")
                print(f"(The answer involves: {case['solution'][:20]}...)")
    
    def run_game(self):
        """Main game loop"""
        print("🕵️‍♂️ Welcome to DATA DETECTIVE!")
        print("Solve business mysteries using data analysis!")
        print("Type 'quit' anytime to exit.\n")
        
        while True:
            print("\n" + "="*50)
            print("📋 AVAILABLE CASES")
            print("="*50)
            
            for case in self.cases:
                status = "✅ SOLVED" if case["id"] < getattr(self, 'solved_up_to', 1) else "🔓 LOCKED"
                print(f"Case {case['id']}: {case['title']} - {status}")
            
            choice = input(f"\nSelect case (1-{len(self.cases)}) or 'quit': ").strip()
            
            if choice.lower() == 'quit':
                break
            
            try:
                case_num = int(choice)
                if 1 <= case_num <= len(self.cases):
                    case = self.cases[case_num - 1]
                    if self.play_case(case):
                        self.solved_up_to = max(getattr(self, 'solved_up_to', 0), case_num)
                else:
                    print("❌ Invalid case number!")
            except ValueError:
                print("❌ Please enter a valid number!")
        
        print(f"\n🏁 Game Over! Final Score: {self.score}")
        print("Thanks for playing Data Detective!")

if __name__ == "__main__":
    game = DataDetective()
    game.run_game()
