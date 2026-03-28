import customtkinter as ctk
from datetime import datetime
from data_manager import DataManager
from advisor import Advisor
import tkinter.messagebox as messagebox
from tkcalendar import Calendar

def format_currency(amount):
    return f"₹{amount:,.2f}"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class SmartExpenseManager(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Smart Expense Manager")
        self.geometry("1000x650")
        self.minsize(900, 600)
        
        self.data_manager = DataManager()
        self.categories = ["Rent", "Bills", "Health", "Food", "Transport", "Travel", "Shopping", "Entertainment", "Other"]
        self.selected_date = datetime.now().strftime("%Y-%m-%d")

        # Configure main grid
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.setup_ui()
        self.refresh_ui()

    def setup_ui(self):
        font_h1 = ("Segoe UI", 24, "bold")
        font_h2 = ("Segoe UI", 18, "bold")
        font_body = ("Segoe UI", 14)
        
        # ----------------------------------------------------
        # 1. TOP BAR (Budget Section)
        # ----------------------------------------------------
        self.top_frame = ctk.CTkFrame(self, corner_radius=15)
        self.top_frame.grid(row=0, column=0, columnspan=2, padx=20, pady=20, sticky="ew")
        self.top_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.lbl_budget = ctk.CTkLabel(self.top_frame, text=f"Total Budget: {format_currency(0)}", font=font_h2)
        self.lbl_budget.grid(row=0, column=0, padx=20, pady=20, sticky="w")
        
        self.lbl_remaining = ctk.CTkLabel(self.top_frame, text=f"Remaining: {format_currency(0)}", font=font_h2)
        self.lbl_remaining.grid(row=0, column=1, padx=20, pady=20, sticky="w")

        self.lbl_goal = ctk.CTkLabel(self.top_frame, text=f"Savings Goal: {format_currency(0)}", font=font_h2, text_color="#17a2b8")
        self.lbl_goal.grid(row=0, column=2, padx=20, pady=20, sticky="w")
        
        # Controls for Budget/Goal
        ctrl_frame = ctk.CTkFrame(self.top_frame, fg_color="transparent")
        ctrl_frame.grid(row=0, column=3, padx=20, pady=10, sticky="e")
        
        self.entry_setting = ctk.CTkEntry(ctrl_frame, placeholder_text="Amount...", width=100)
        self.entry_setting.pack(side="left", padx=5)
        
        self.btn_budget = ctk.CTkButton(ctrl_frame, text="Set Budget", command=self.set_budget, width=90)
        self.btn_budget.pack(side="left", padx=5)
        
        self.btn_goal = ctk.CTkButton(ctrl_frame, text="Set Goal", command=self.set_goal, width=90, fg_color="#17a2b8", hover_color="#138496")
        self.btn_goal.pack(side="left", padx=5)

        # ----------------------------------------------------
        # 2. LEFT SECTION (Expense Entry Panel)
        # ----------------------------------------------------
        self.left_frame = ctk.CTkFrame(self, corner_radius=15)
        self.left_frame.grid(row=1, column=0, padx=(20, 10), pady=(0, 20), sticky="nsew")

        ctk.CTkLabel(self.left_frame, text="Add New Expense", font=font_h2).pack(pady=(25, 15))
        
        self.entry_amount = ctk.CTkEntry(self.left_frame, placeholder_text="Amount (e.g., 50.00)", height=40, font=font_body)
        self.entry_amount.pack(padx=30, pady=10, fill="x")
        
        self.combo_category = ctk.CTkComboBox(self.left_frame, values=self.categories, height=40, font=font_body)
        self.combo_category.pack(padx=30, pady=10, fill="x")
        
        # Date Selection Component
        date_wrapper = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        date_wrapper.pack(padx=30, pady=10, fill="x")
        
        ctk.CTkLabel(date_wrapper, text="Date:", font=font_body, text_color="white").pack(side="left", padx=(0, 15))

        self.btn_select_date = ctk.CTkButton(date_wrapper, text="📅 Select Date", font=font_body, 
                                             command=self.open_calendar_popup, width=130, height=40, 
                                             fg_color="#343638", hover_color="#565b5e", text_color="white")
        self.btn_select_date.pack(side="left", padx=5)

        self.lbl_selected_date = ctk.CTkLabel(date_wrapper, text=self.selected_date, font=("Segoe UI", 15, "bold"), text_color="#17a2b8")
        self.lbl_selected_date.pack(side="left", padx=15)

        self.btn_add = ctk.CTkButton(self.left_frame, text="Add Expense", command=self.add_expense, 
                                     height=45, font=font_h2, fg_color="#28a745", hover_color="#218838")
        self.btn_add.pack(padx=30, pady=25, fill="x")

        self.entry_amount.bind("<KeyRelease>", self.update_advisor)
        self.combo_category.configure(command=self.update_advisor)

        # ----------------------------------------------------
        # 3. RIGHT SECTION (Advice Panel)
        # ----------------------------------------------------
        self.right_frame = ctk.CTkFrame(self, corner_radius=15)
        self.right_frame.grid(row=1, column=1, padx=(10, 20), pady=(0, 20), sticky="nsew")

        ctk.CTkLabel(self.right_frame, text="Intelligent Advisor", font=font_h2).pack(pady=(25, 10))
        
        self.lbl_advice_status = ctk.CTkLabel(self.right_frame, text="Type amount to see AI advice", font=("Segoe UI", 20, "bold"), text_color="gray")
        self.lbl_advice_status.pack(padx=20, pady=(40, 10))

        self.lbl_advice_details = ctk.CTkLabel(self.right_frame, text="Waiting for input...", font=font_body, text_color="gray", wraplength=400, justify="center")
        self.lbl_advice_details.pack(padx=20, pady=10)

        # Filter Section in Right Panel
        filter_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        filter_frame.pack(side="bottom", fill="x", pady=20)
        
        ctk.CTkLabel(filter_frame, text="Filter Expenses:", font=font_body).pack(side="left", padx=(20, 5))
        filter_opts = ["All"] + self.categories
        self.combo_filter = ctk.CTkComboBox(filter_frame, values=filter_opts, command=self.apply_filter, width=120)
        self.combo_filter.pack(side="left", padx=5)

        # ----------------------------------------------------
        # 4. BOTTOM SECTION (Summary Dashboard)
        # ----------------------------------------------------
        self.bottom_frame = ctk.CTkFrame(self, corner_radius=15)
        self.bottom_frame.grid(row=2, column=0, columnspan=2, padx=20, pady=(0, 20), sticky="ew")
        self.bottom_frame.grid_columnconfigure((0, 1, 2), weight=1)

        summary_left = ctk.CTkFrame(self.bottom_frame, fg_color="transparent")
        summary_left.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        
        self.lbl_total_spent = ctk.CTkLabel(summary_left, text=f"Total Spent: {format_currency(0)}", font=font_h2)
        self.lbl_total_spent.pack(anchor="w", pady=5)
        self.lbl_filtered_spent = ctk.CTkLabel(summary_left, text="", font=font_body, text_color="gray")
        self.lbl_filtered_spent.pack(anchor="w")

        summary_mid = ctk.CTkFrame(self.bottom_frame, fg_color="transparent")
        summary_mid.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        
        ctk.CTkLabel(summary_mid, text="Budget Usage", font=font_body).pack(pady=5)
        self.progress_bar = ctk.CTkProgressBar(summary_mid, width=300, height=15)
        self.progress_bar.pack(pady=5)
        self.progress_bar.set(0)

        summary_right = ctk.CTkFrame(self.bottom_frame, fg_color="transparent")
        summary_right.grid(row=0, column=2, padx=20, pady=20, sticky="nsew")
        
        self.lbl_breakdown = ctk.CTkLabel(summary_right, text="Category Breakdown\nNone", font=font_body, justify="left")
        self.lbl_breakdown.pack(anchor="w")

    def open_calendar_popup(self):
        popup = ctk.CTkToplevel(self)
        popup.title("Select Date")
        popup.geometry("320x300")
        popup.resizable(False, False)
        popup.attributes("-topmost", True)
        
        # Center popup relative to main window
        x = self.winfo_x() + (self.winfo_width() // 2) - 160
        y = self.winfo_y() + (self.winfo_height() // 2) - 150
        popup.geometry(f"+{x}+{y}")
        
        cal_frame = ctk.CTkFrame(popup, corner_radius=10)
        cal_frame.pack(padx=15, pady=15, fill="both", expand=True)

        try:
            current_date = datetime.strptime(self.selected_date, "%Y-%m-%d")
            year, month, day = current_date.year, current_date.month, current_date.day
        except ValueError:
            now = datetime.now()
            year, month, day = now.year, now.month, now.day

        cal = Calendar(cal_frame, selectmode='day', year=year, month=month, day=day,
                       background='#1f538d', foreground='white',
                       headersbackground='#2a2d2e', headersforeground='white',
                       selectbackground='#28a745', selectforeground='white',
                       normalbackground='#343638', normalforeground='white',
                       weekendbackground='#343638', weekendforeground='white',
                       othermonthbackground='#2a2d2e', othermonthwebackground='#2a2d2e',
                       bordercolor='#343638', font=("Segoe UI", 12), date_pattern='y-mm-dd')
        cal.pack(pady=10, padx=10, fill="both", expand=True)
        
        def on_date_select(event):
            self.selected_date = cal.get_date()
            self.lbl_selected_date.configure(text=self.selected_date)
            self.update_advisor()
            popup.destroy()

        cal.bind("<<CalendarSelected>>", on_date_select)

    def set_budget(self):
        try:
            amount = float(self.entry_setting.get())
            self.data_manager.set_budget(amount)
            self.entry_setting.delete(0, 'end')
            self.refresh_ui()
            self.update_advisor()
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid numeric amount.")

    def set_goal(self):
        try:
            amount = float(self.entry_setting.get())
            self.data_manager.set_goal(amount)
            self.entry_setting.delete(0, 'end')
            self.refresh_ui()
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid numeric amount.")

    def update_advisor(self, event=None):
        raw_val = self.entry_amount.get()
        if not raw_val:
            self.lbl_advice_status.configure(text="Type amount to see AI advice", text_color="gray")
            self.lbl_advice_details.configure(text="")
            return

        try:
            amount = float(raw_val)
            category = self.combo_category.get()
            date_str = self.selected_date
            
            advice, color, alert = Advisor.evaluate_expense(amount, category, date_str, self.data_manager)
            
            parts = advice.split("-", 1)
            status = parts[0].strip()
            details = parts[1].strip() if len(parts) > 1 else ""

            self.lbl_advice_status.configure(text=status, text_color=color)
            self.lbl_advice_details.configure(text=details, text_color="white")
                
        except ValueError:
            self.lbl_advice_status.configure(text="Invalid amount entered", text_color="#dc3545")
            self.lbl_advice_details.configure(text="")

    def add_expense(self):
        try:
            amount = float(self.entry_amount.get())
            category = self.combo_category.get()
            date_str = self.selected_date
            
            if amount <= 0:
                raise ValueError("Amount must be positive.")
                
            _, color, alert = Advisor.evaluate_expense(amount, category, date_str, self.data_manager)
            if alert:
                if color == "#dc3545": 
                    if not messagebox.askyesno("Danger", alert + "\nDo you still want to proceed?"):
                        return
                else:
                    messagebox.showwarning("Notice", alert)

            self.data_manager.add_expense(amount, category, date_str)
            self.entry_amount.delete(0, 'end')
            self.refresh_ui()
            self.lbl_advice_status.configure(text="Expense Logged!", text_color="#28a745")
            self.lbl_advice_details.configure(text="Your dashboard has been updated.", text_color="gray")
            
        except ValueError:
            messagebox.showerror("Error", "Invalid amount.")

    def apply_filter(self, choice):
        if choice == "All":
            self.lbl_filtered_spent.configure(text="")
        else:
            spent = self.data_manager.get_total_spent(category_filter=choice)
            self.lbl_filtered_spent.configure(text=f"Spent on {choice}: {format_currency(spent)}")

    def refresh_ui(self):
        budget = self.data_manager.data["budget"]
        goal = self.data_manager.data["goal"]
        total_spent = self.data_manager.get_total_spent()
        remaining = budget - total_spent

        self.lbl_budget.configure(text=f"Total Budget: {format_currency(budget)}")
        self.lbl_goal.configure(text=f"Savings Goal: {format_currency(goal)}")
        
        rem_color = "white"
        if budget > 0:
            if remaining < 0:
                rem_color = "#dc3545" 
            elif remaining / budget < 0.3:
                rem_color = "#ffc107" 
        self.lbl_remaining.configure(text=f"Remaining: {format_currency(remaining)}", text_color=rem_color)

        self.lbl_total_spent.configure(text=f"Total Spent: {format_currency(total_spent)}")

        if budget > 0:
            ratio = min(max(total_spent / budget, 0.0), 1.0)
            self.progress_bar.set(ratio)
            if ratio > 0.9:
                self.progress_bar.configure(progress_color="#dc3545")
            elif ratio > 0.7:
                self.progress_bar.configure(progress_color="#ffc107")
            else:
                self.progress_bar.configure(progress_color="#28a745")
        else:
            self.progress_bar.set(0)
            self.progress_bar.configure(progress_color="#1f538d")

        breakdown = self.data_manager.get_category_breakdown()
        if breakdown:
            sorted_bd = sorted(breakdown.items(), key=lambda x: x[1], reverse=True)[:3]
            lines = [f"{k}: {format_currency(v)}" for k, v in sorted_bd]
            self.lbl_breakdown.configure(text="Top Categories:\n" + "\n".join(lines))
        else:
            self.lbl_breakdown.configure(text="Top Categories:\nNone")

        current_filter = self.combo_filter.get()
        self.apply_filter(current_filter)

if __name__ == "__main__":
    app = SmartExpenseManager()
    app.mainloop()
