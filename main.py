"""SpendWise AI desktop app. Run: python main.py"""
import math
import queue
import threading
import tkinter as tk
from datetime import date, datetime
from tkinter import ttk, messagebox

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from database import add_expense, get_expenses, get_budget, save_budget
from ai_suggestions import get_ai_suggestions

BG = '#f3f6fd'
NAVY = '#16213b'
MUTED = '#64748b'
BLUE = '#2563eb'
PURPLE = '#7048e8'
PALE_PURPLE = '#f0ecff'
GREEN = '#059669'
RED = '#dc3545'
WHITE = '#ffffff'
BORDER = '#dce4f1'

root = tk.Tk()
root.title('SpendWise AI | Monthly Expense Dashboard')
root.geometry('1190x890')
root.minsize(990, 760)
root.configure(bg=BG)

style = ttk.Style(root)
style.theme_use('clam')
style.configure('Expense.Treeview', background=WHITE, fieldbackground=WHITE,
                foreground=NAVY, rowheight=28, font=('Segoe UI', 10), borderwidth=0)
style.configure('Expense.Treeview.Heading', background='#eaf0fc', foreground=NAVY,
                font=('Segoe UI', 10, 'bold'), relief='flat', padding=7)
style.map('Expense.Treeview', background=[('selected', '#dbeafe')])


def txt(parent, text, size=11, bold=False, color=NAVY, bg=WHITE):
    return tk.Label(parent, text=text, font=('Segoe UI', size, 'bold' if bold else 'normal'),
                    fg=color, bg=bg, anchor='w')


def btn(parent, text, command, color=BLUE):
    return tk.Button(parent, text=text, command=command, bg=color, fg=WHITE,
                     activebackground=color, activeforeground=WHITE, borderwidth=0,
                     cursor='hand2', font=('Segoe UI', 10, 'bold'), padx=16, pady=9)


def card(parent):
    return tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)


# Header
header = tk.Frame(root, bg=BG)
header.pack(fill='x', padx=24, pady=(15, 7))
txt(header, 'SpendWise AI', 25, True, NAVY, BG).pack(anchor='w')
txt(header, 'Monthly expense dashboard  |  Track • Visualize • Plan',
    10, False, MUTED, BG).pack(anchor='w')

# Month selection
filter_row = tk.Frame(root, bg=BG)
filter_row.pack(fill='x', padx=24, pady=(0, 9))
txt(filter_row, 'Selected month (YYYY-MM):', 10, True, NAVY, BG).pack(side='left', padx=(0, 8))
month_entry = ttk.Entry(filter_row, width=11, font=('Segoe UI', 11))
month_entry.insert(0, date.today().strftime('%Y-%m'))
month_entry.pack(side='left', padx=(0, 8))
selected_month = date.today().strftime('%Y-%m')

# Three summary cards
summary = tk.Frame(root, bg=BG)
summary.pack(fill='x', padx=24, pady=(0, 10))
for i in range(3):
    summary.grid_columnconfigure(i, weight=1, uniform='cards')


def summary_card(col, name, text, color):
    box = card(summary)
    box.grid(row=0, column=col, sticky='ew', padx=(0, 10) if col < 2 else 0)
    txt(box, name, 10, True, MUTED).pack(anchor='w', padx=18, pady=(12, 1))
    value = txt(box, text, 19, True, color)
    value.pack(anchor='w', padx=18, pady=(0, 12))
    return value

spent_label = summary_card(0, 'SPENT THIS MONTH', '₹0.00', NAVY)
budget_label = summary_card(1, 'MONTHLY BUDGET', 'Not set', BLUE)
left_label = summary_card(2, 'REMAINING THIS MONTH', 'Not set', GREEN)

# Form and chart
middle = tk.Frame(root, bg=BG)
middle.pack(fill='x', padx=24, pady=(0, 10))
middle.grid_columnconfigure(0, weight=2, uniform='mid')
middle.grid_columnconfigure(1, weight=3, uniform='mid')

form = card(middle)
form.grid(row=0, column=0, sticky='nsew', padx=(0, 10))
form.grid_columnconfigure(1, weight=1)
txt(form, '➕ Add expense', 14, True).grid(row=0, column=0, columnspan=2,
                                           sticky='w', padx=16, pady=(14, 9))
txt(form, 'Category').grid(row=1, column=0, sticky='w', padx=(16, 8), pady=5)
category_box = ttk.Combobox(form, state='readonly', values=[
    'Food','Transport','Shopping','Entertainment','Education','Bills','Other'])
category_box.current(0)
category_box.grid(row=1, column=1, sticky='ew', padx=(0, 16), pady=5)
txt(form, 'Amount (₹)').grid(row=2, column=0, sticky='w', padx=(16, 8), pady=5)
amount_entry = ttk.Entry(form, font=('Segoe UI', 11))
amount_entry.grid(row=2, column=1, sticky='ew', padx=(0, 16), pady=5)
txt(form, 'Description').grid(row=3, column=0, sticky='w', padx=(16, 8), pady=5)
description_entry = ttk.Entry(form, font=('Segoe UI', 11))
description_entry.grid(row=3, column=1, sticky='ew', padx=(0, 16), pady=5)
form_footer = tk.Frame(form, bg=WHITE)
form_footer.grid(row=4, column=0, columnspan=2, sticky='w', padx=16, pady=(11, 14))

chart_box = card(middle)
chart_box.grid(row=0, column=1, sticky='nsew')
chart_header = tk.Frame(chart_box, bg=WHITE)
chart_header.pack(fill='x', padx=16, pady=(11, 0))
txt(chart_header, '📊 Expense breakdown', 14, True).pack(side='left')
fig = Figure(figsize=(5.3, 2.25), dpi=100, facecolor=WHITE)
ax = fig.add_subplot(111)
chart_canvas = FigureCanvasTkAgg(fig, master=chart_box)
chart_canvas.get_tk_widget().configure(bg=WHITE, highlightthickness=0)
chart_canvas.get_tk_widget().pack(fill='both', expand=True, padx=12, pady=(0, 6))

# Transactions table
transactions = card(root)
transactions.pack(fill='both', expand=True, padx=24, pady=(0, 10))
txt(transactions, 'Recent transactions for selected month', 14, True).pack(
    anchor='w', padx=14, pady=(10, 7))
table_outer = tk.Frame(transactions, bg=WHITE)
table_outer.pack(fill='both', expand=True, padx=12, pady=(0, 9))
cols = ('ID','Category','Amount','Description','Date')
table = ttk.Treeview(table_outer, columns=cols, show='headings',
                     style='Expense.Treeview', height=5)
widths = (65, 145, 140, 325, 130)
for col, width in zip(cols, widths):
    table.heading(col, text=col)
    table.column(col, width=width, minwidth=55, anchor='w')
table.pack(side='left', fill='both', expand=True)
table_scroll = ttk.Scrollbar(table_outer, orient='vertical', command=table.yview)
table_scroll.pack(side='right', fill='y')
table.configure(yscrollcommand=table_scroll.set)

# Place the monthly budget and AI controls BEFORE the expanding table.
# This ensures they remain visible on laptop screens.
ai_box = tk.Frame(root, bg=PALE_PURPLE, highlightbackground='#d8ccff', highlightthickness=1)
ai_box.pack(fill='x', padx=24, pady=(0, 10), before=transactions)
ai_header = tk.Frame(ai_box, bg=PALE_PURPLE)
ai_header.pack(fill='x', padx=16, pady=(10, 2))
txt(ai_header, '✦ AI Savings Studio', 17, True, PURPLE, PALE_PURPLE).pack(side='left')
txt(ai_box, 'Set a budget, discover cheaper options and build a monthly plan.',
    10, False, MUTED, PALE_PURPLE).pack(anchor='w', padx=16)
controls = tk.Frame(ai_box, bg=PALE_PURPLE)
controls.pack(fill='x', padx=16, pady=(8, 7))
txt(controls, 'Budget ₹', 10, True, NAVY, PALE_PURPLE).pack(side='left', padx=(0, 6))
budget_entry = ttk.Entry(controls, width=13, font=('Segoe UI', 11))
budget_entry.pack(side='left', padx=(0, 7))
status = txt(ai_box, 'Choose a month and save its budget.', 10, False, MUTED, PALE_PURPLE)
status.pack(anchor='w', padx=16)
result_container = tk.Frame(ai_box, bg=WHITE)
result_container.pack(fill='x', padx=16, pady=(7, 11))
result = tk.Text(result_container, bg=WHITE, fg=NAVY, height=3,
                 font=('Segoe UI', 10), wrap='word', relief='flat', padx=12, pady=9)
result_scroll = ttk.Scrollbar(result_container, command=result.yview)
result_scroll.pack(side='right', fill='y')
result.configure(yscrollcommand=result_scroll.set)
result.pack(side='left', fill='both', expand=True)


def set_result(message):
    result.configure(state='normal')
    result.delete('1.0', 'end')
    result.insert('1.0', message)
    result.configure(state='disabled')


set_result('Your suggested alternative spending plan appears here.\n'
           'Offline suggestions remain available if AI API credits run out.')


def valid_month(text):
    try:
        return datetime.strptime(text + '-01', '%Y-%m-%d').strftime('%Y-%m') == text
    except ValueError:
        return False


def budget_value():
    try:
        val = float(budget_entry.get().strip())
        if not math.isfinite(val) or val <= 0 or val > 100000000:
            raise ValueError
        return val
    except ValueError:
        return None


def redraw_chart(rows):
    totals = {}
    for row in rows:
        totals[row[1]] = totals.get(row[1], 0) + float(row[2])
    ax.clear()
    if totals:
        pairs = sorted(totals.items(), key=lambda item:item[1])
        ax.barh([k for k, v in pairs], [v for k, v in pairs],
                color=['#8b5cf6','#3b82f6','#16a34a','#f59e0b','#ec4899','#0ea5e9','#6366f1'][:len(pairs)])
        ax.set_xlabel('Amount (₹)', fontsize=9)
        ax.tick_params(labelsize=9, length=0)
        ax.grid(axis='x', alpha=.15)
        ax.set_axisbelow(True)
    else:
        ax.text(.5, .5, 'No expenses for this month', ha='center', va='center',
                transform=ax.transAxes, color=MUTED)
        ax.set_xticks([])
        ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.tight_layout(pad=1.5)
    chart_canvas.draw_idle()


def refresh():
    rows = get_expenses(selected_month)
    for item in table.get_children():
        table.delete(item)
    for row in rows:
        table.insert('', 'end', values=(row[0],row[1],f'₹{row[2]:,.2f}',row[3],row[4]))
    total = sum(float(e[2]) for e in rows)
    spent_label.config(text=f'₹{total:,.2f}')
    budget = get_budget(selected_month)
    if budget is None:
        budget_label.config(text='Not set')
        left_label.config(text='Not set', fg=MUTED)
    else:
        budget_label.config(text=f'₹{budget:,.2f}')
        remaining = budget-total
        left_label.config(text=f'₹{remaining:,.2f}', fg=GREEN if remaining >= 0 else RED)
    redraw_chart(rows)


def change_month():
    global selected_month
    value = month_entry.get().strip()
    if not valid_month(value):
        messagebox.showwarning('Invalid month', 'Use YYYY-MM, for example 2026-12.')
        return
    selected_month = value
    stored = get_budget(selected_month)
    budget_entry.delete(0,'end')
    if stored is not None:
        budget_entry.insert(0, f'{stored:g}')
    refresh()
    status.config(text=f'Showing figures for {selected_month}.')
    set_result('Press the purple button to generate a plan for this month.')


def save_month_budget():
    amount = budget_value()
    if amount is None:
        messagebox.showwarning('Invalid budget', 'Enter a positive budget amount.')
        return
    save_budget(selected_month, round(amount,2))
    refresh()
    status.config(text=f'Budget saved for {selected_month}.')


def save_new_expense():
    try:
        amount = float(amount_entry.get().strip())
        if not math.isfinite(amount) or not 0 < amount <= 10000000:
            raise ValueError
    except ValueError:
        messagebox.showerror('Invalid amount', 'Enter a positive amount up to ₹1 crore.')
        return
    # The entered record is dated today. Month filter can be switched above.
    add_expense(category_box.get(), round(amount,2), description_entry.get().strip(),
                date.today().isoformat())
    amount_entry.delete(0,'end')
    description_entry.delete(0,'end')
    refresh()
    if date.today().strftime('%Y-%m') != selected_month:
        status.config(text='Saved with today’s date. Select the current month to view it.')
    else:
        status.config(text='Expense saved successfully.')


answers = queue.Queue()
request_counter = 0

def start_ai():
    global request_counter
    budget = get_budget(selected_month)
    if budget is None:
        messagebox.showwarning('Set budget', 'Enter a monthly budget and click Save Budget first.')
        return
    rows = get_expenses(selected_month)
    if not rows:
        set_result('No expenses for this month yet. Add an expense first.')
        return
    request_counter += 1
    token = request_counter
    request_month = selected_month
    ai_btn.configure(state='disabled', text='Creating plan…')
    status.configure(text='Analyzing this month’s expense categories…')
    def work():
        try:
            response = get_ai_suggestions(rows, budget)
        except Exception as exc:
            response = f'Unable to generate plan: {type(exc).__name__}: {exc}'
        answers.put((token, request_month, str(response)))
    threading.Thread(target=work, daemon=True).start()


def poll_answers():
    try:
        while True:
            token, month, text = answers.get_nowait()
            if token == request_counter:
                ai_btn.configure(state='normal', text='✦ Generate AI Alternative Plan')
                if month == selected_month:
                    set_result(text)
                    status.configure(text='Plan ready. Savings amounts are estimates, not guarantees.')
                else:
                    status.configure(text='Month changed. Generate a new plan for this month.')
    except queue.Empty:
        pass
    root.after(150, poll_answers)

btn(filter_row, 'View month', change_month, BLUE).pack(side='left', padx=5)
btn(form_footer, '＋ Add Expense', save_new_expense, GREEN).pack(side='left')
btn(controls, 'Save Monthly Budget', save_month_budget, BLUE).pack(side='left', padx=(0, 10))
ai_btn = btn(controls, '✦ Generate AI Alternative Plan', start_ai, PURPLE)
ai_btn.pack(side='left')
month_entry.bind('<Return>', lambda event: change_month())
change_month()
poll_answers()
root.mainloop()
