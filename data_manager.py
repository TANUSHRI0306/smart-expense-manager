import json
import os
from datetime import datetime, timedelta
import uuid

class DataManager:
    def __init__(self, data_file="data.json"):
        self.data_file = data_file
        self.data = self._load_data()

    def _load_data(self):
        if not os.path.exists(self.data_file):
            return {"budget": 0.0, "goal": 0.0, "expenses": []}
        try:
            with open(self.data_file, "r") as f:
                return json.load(f)
        except Exception:
            return {"budget": 0.0, "goal": 0.0, "expenses": []}

    def _save_data(self):
        with open(self.data_file, "w") as f:
            json.dump(self.data, f, indent=4)

    def set_budget(self, amount):
        self.data["budget"] = float(amount)
        self._save_data()

    def set_goal(self, amount):
        self.data["goal"] = float(amount)
        self._save_data()

    def add_expense(self, amount, category, date_str, time_str=None):
        if not time_str:
            time_str = datetime.now().strftime("%H:%M:%S")
        expense = {
            "id": str(uuid.uuid4()),
            "amount": float(amount),
            "category": category,
            "date": date_str,
            "time": time_str
        }
        self.data["expenses"].append(expense)
        self._save_data()
        return expense

    def get_expenses(self, category_filter="All"):
        if category_filter == "All":
            return self.data["expenses"]
        return [e for e in self.data["expenses"] if e["category"] == category_filter]

    def get_total_spent(self, category_filter="All"):
        return sum(e["amount"] for e in self.get_expenses(category_filter))

    def get_remaining_budget(self):
        return self.data.get("budget", 0) - self.get_total_spent()

    def get_category_breakdown(self):
        breakdown = {}
        for e in self.data["expenses"]:
            cat = e["category"]
            breakdown[cat] = breakdown.get(cat, 0.0) + e["amount"]
        return breakdown

    def get_daily_spent(self, date_str):
        return sum(e["amount"] for e in self.data["expenses"] if e.get("date") == date_str)

    def get_category_count_recent(self, category, current_date_str, days_back=3):
        count = 0
        try:
            current_date = datetime.strptime(current_date_str, "%Y-%m-%d")
        except ValueError:
            current_date = datetime.now()
            
        for e in self.data["expenses"]:
            e_date_str = e.get("date")
            if not e_date_str: continue
            try:
                e_date = datetime.strptime(e_date_str, "%Y-%m-%d")
                delta = (current_date - e_date).days
                if 0 <= delta <= days_back and e["category"] == category:
                    count += 1
            except ValueError:
                continue
        return count

    def is_spending_trend_increasing(self, current_date_str):
        try:
            current_date = datetime.strptime(current_date_str, "%Y-%m-%d")
        except ValueError:
            current_date = datetime.now()
        
        recent_3 = 0
        prev_3 = 0
        
        for e in self.data["expenses"]:
            e_date_str = e.get("date")
            if not e_date_str: continue
            try:
                e_date = datetime.strptime(e_date_str, "%Y-%m-%d")
                delta = (current_date - e_date).days
                if 0 <= delta <= 3:
                    recent_3 += e["amount"]
                elif 4 <= delta <= 6:
                    prev_3 += e["amount"]
            except ValueError:
                continue
                
        if prev_3 > 0 and recent_3 > prev_3 * 1.3:
            return True
        elif prev_3 == 0 and recent_3 > self.data.get("budget", 0) * 0.1: 
            return True
            
        return False
