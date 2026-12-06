from collections import defaultdict
from decimal import ROUND_DOWN, Decimal

CENT = Decimal("0.01")


def split_amount(amount: Decimal, people: int) -> list[Decimal]:
    base = (amount / people).quantize(CENT, rounding=ROUND_DOWN)
    shares = [base] * people
    leftover_cents = int((amount - base * people) / CENT)
    for i in range(leftover_cents):
        shares[i] += CENT
    return shares


def calculate_balances(expenses) -> dict[int, Decimal]:
    balances = defaultdict(lambda: Decimal("0.00"))
    for expense in expenses:
        participants = sorted(user.id for user in expense.participants.all())
        if not participants:
            continue
        balances[expense.paid_by_id] += expense.amount
        shares = split_amount(expense.amount, len(participants))
        for user_id, share in zip(participants, shares, strict=True):
            balances[user_id] -= share
    return dict(balances)


def suggest_settlements(balances: dict[int, Decimal]) -> list[tuple[int, int, Decimal]]:
    debtors = sorted(
        ((-amount, uid) for uid, amount in balances.items() if amount < 0), reverse=True
    )
    creditors = sorted(
        ((amount, uid) for uid, amount in balances.items() if amount > 0), reverse=True
    )
    debtors = [[amount, uid] for amount, uid in debtors]
    creditors = [[amount, uid] for amount, uid in creditors]

    settlements = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        pay = min(debtors[i][0], creditors[j][0])
        settlements.append((debtors[i][1], creditors[j][1], pay))
        debtors[i][0] -= pay
        creditors[j][0] -= pay
        if debtors[i][0] == 0:
            i += 1
        if creditors[j][0] == 0:
            j += 1
    return settlements
