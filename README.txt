SpendWise AI - Tkinter + SQLite + Matplotlib + optional generative AI

1. Back up your existing project folder, especially expenses.db.
2. Copy main.py, database.py, ai_suggestions.py into your EXISTING project folder.
   Do not delete your existing expenses.db. The database table is compatible.
3. From that project folder in VS Code PowerShell:
   python -m pip install matplotlib openai
   python main.py
4. Select a month (YYYY-MM), click View month.
5. Enter a budget and click Save Monthly Budget. Budgets persist in SQLite.
6. Add an expense (record date is today). It appears in its calendar month.
7. Click Generate AI Alternative Plan after that month has expenses.

No API credits? Offline rule-based alternative plans still work.
If you want real generative outputs, configure OPENAI_API_KEY with valid account credits.
All totals are per selected month. No account login, intended for local personal use.
