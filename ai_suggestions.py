"""Optional AI with transparent, no-cost rule-based fallback."""
import os

ALTERNATIVES = {
    'Food': 'Try packed lunches, simple home cooking and a weekly food limit.',
    'Transport': 'Compare public transport, route passes and safe shared rides.',
    'Shopping': 'Pause non-essential purchases for 48 hours and compare prices.',
    'Entertainment': 'Review subscriptions and choose free or low-cost activities.',
    'Education': 'Use library resources and free educational materials when suitable.',
    'Bills': 'Review recurring charges and reduce avoidable consumption.',
    'Other': 'Review the items and set a small target for non-essential spending.'
}


def basic_suggestions(expenses, budget):
    totals = {}
    for e in expenses:
        totals[e[1]] = totals.get(e[1], 0) + float(e[2])
    total = sum(totals.values())
    lines = ['OFFLINE SAVINGS PLAN (rule-based, not generative AI)',
             f'Current spending: ₹{total:,.2f}',
             f'Monthly budget: ₹{budget:,.2f}',
             f'Budget difference: ₹{budget-total:,.2f}', '']
    if total > budget:
        lines.append(f'You are ₹{total-budget:,.2f} above your monthly budget.')
    else:
        lines.append(f'You have ₹{budget-total:,.2f} remaining in this budget.')
    lines.append('')
    potential = 0
    for cat, amount in sorted(totals.items(), key=lambda x: x[1], reverse=True):
        goal = amount * 0.15
        potential += goal
        lines += [f'• {cat}: ₹{amount:,.2f}',
                  f'  Alternative: {ALTERNATIVES.get(cat, ALTERNATIVES["Other"])}',
                  f'  Illustrative 15% reduction: ₹{goal:,.2f}', '']
    lines.append(f'Illustrative total savings target: ₹{potential:,.2f}')
    lines.append('This target is hypothetical and is not a guarantee of actual savings.')
    return '\n'.join(lines)


def get_ai_suggestions(expenses, budget):
    if not expenses:
        return 'No expenses for this month yet.'
    key = os.getenv('OPENAI_API_KEY', '').strip()
    if not key:
        return basic_suggestions(expenses, budget)
    totals = {}
    for e in expenses:
        totals[e[1]] = totals.get(e[1], 0) + float(e[2])
    try:
        from openai import OpenAI
        response = OpenAI(api_key=key).responses.create(
            model=os.getenv('OPENAI_MODEL', 'gpt-4o-mini'),
            instructions=('Act as a spending coach, not an investment adviser. '
                          'Use only the totals provided. Give 3-5 practical cheaper '
                          'alternatives, an optional category budget plan, and label '
                          'all savings estimates as assumptions. Prioritize basic needs.'),
            input=f'Monthly category spending in INR: {totals}. Monthly budget INR: {budget}.',
            store=False)
        return 'GENERATIVE AI SAVINGS PLAN\n\n' + response.output_text
    except Exception:
        return ('Generative AI is unavailable (for example, API credits or network).\n'
                'Here is an offline alternative:\n\n' + basic_suggestions(expenses, budget))
