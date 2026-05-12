from collections import Counter

from database import SessionLocal

from crud import get_repairs_by_complaint

def calculate_probabilities(

    complaint
):

    db = SessionLocal()

    try:

        repairs = get_repairs_by_complaint(

            db,

            complaint
        )

        issues = []

        for repair in repairs:

            issues.append(
                repair.actual_issue
            )

        total = len(issues)

        if total == 0:

            return {}

        counter = Counter(issues)

        probabilities = {}

        for issue, count in counter.items():

            probability = round(

                (count / total) * 100,

                2
            )

            probabilities[issue] = (
                f"{probability}%"
            )

        return probabilities

    finally:

        db.close()