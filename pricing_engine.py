from database import SessionLocal
from tables import RepairHistory

def calculate_dynamic_price(issue):

    db = SessionLocal()

    try:

        repairs = db.query(
            RepairHistory
        ).filter(

            RepairHistory.actual_issue.ilike(
                f"%{issue}%"
            )

        ).all()

        prices = []

        for repair in repairs:

            cost = repair.final_cost

            # remove ₹
            cost = cost.replace("₹", "")

            try:

                cost = int(cost)

                prices.append(cost)

            except:
                pass

        if len(prices) == 0:

            return "₹1000 - ₹3000"

        min_price = min(prices)

        max_price = max(prices)

        return f"₹{min_price} - ₹{max_price}"

    finally:

        db.close()