from datetime import datetime
import calendar

class Advisor:
    # PART 1: CATEGORY PRIORITY SYSTEM
    CATEGORY_SCORES = {
        "Rent": 3,
        "Bills": 3,
        "Health": 3,
        "Food": 1,
        "Transport": 1,
        "Travel": 0,
        "Other": 0,
        "Shopping": -2,
        "Entertainment": -2
    }
    
    @staticmethod
    def evaluate_expense(amount, category, date_str, data_manager):
        budget = data_manager.data.get("budget", 0)
        total_spent = data_manager.get_total_spent()
        remaining = data_manager.get_remaining_budget()
        daily_spent = data_manager.get_daily_spent(date_str)
        
        if amount <= 0:
            return "Enter an expense to get advice.", "gray", None
            
        new_total_spent = total_spent + amount
        new_remaining = budget - new_total_spent
        new_daily = daily_spent + amount
        
        # 1. Priority Score
        priority_score = Advisor.CATEGORY_SCORES.get(category, 0)
        
        # 2. Budget Score
        budget_pct_rem = (new_remaining / budget) if budget > 0 else 0
        if budget_pct_rem > 0.6:
            budget_score = 2
        elif budget_pct_rem >= 0.3:
            budget_score = 0
        else:
            budget_score = -3
            
        # 3. Behavior Analysis
        behavior_score = 0
        freq = data_manager.get_category_count_recent(category, date_str, days_back=3)
        if freq >= 2:
            behavior_score -= 2
            
        # Daily limit calculation
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            dt = datetime.now()
            
        _, last_day = calendar.monthrange(dt.year, dt.month)
        days_rem_in_month = max(1, last_day - dt.day + 1)
        daily_limit = remaining / days_rem_in_month if remaining > 0 else 0
        
        if daily_limit > 0 and new_daily > daily_limit:
            behavior_score -= 2
            
        if data_manager.is_spending_trend_increasing(date_str):
            behavior_score -= 1
            
        # 4. Final Score
        final_score = priority_score + budget_score + behavior_score
        
        alert = None
        context_msg = ""
        
        # 5 & 6. Context-Aware Messages & Rules
        if category == "Health":
            context_msg = " Your health is a priority, take care!"
        elif category in ["Shopping", "Entertainment"] and freq >= 2:
            context_msg = " Warning: High impulse spending detected."
        elif budget_pct_rem < 0.3 and priority_score < 0:
            context_msg = " Strict Warning: Low budget for optional expenses!"
            alert = "You are low on budget, avoid optional spending!"
            
        if final_score >= 3:
            color = "#28a745" # Green
            advice = "This is an essential or justified expense. Safe to proceed." + context_msg
        elif final_score >= 0:
            color = "#ffc107" # Yellow
            advice = "This expense is acceptable but monitor your spending." + context_msg
        else:
            color = "#dc3545" # Red
            advice = "This expense seems avoidable based on your priorities and current financial condition." + context_msg
            if not alert:
                alert = "Avoidable expense with negative overall score."
                
        if new_remaining < 0 and budget > 0:
            color = "#dc3545" # Red
            advice = "DANGER: This expense will exceed your total monthly budget!"
            alert = "This expense exceeds your monthly budget!"
            
        return advice, color, alert
