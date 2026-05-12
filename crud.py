from sqlalchemy.orm import Session

import json

from tables import (

    RepairHistory,

    AIPrediction,

    ImageAnalysis,

    FinalAnalysisHistory
)

# =========================================
# CREATE REPAIR
# =========================================

def create_repair(

    db: Session,

    complaint,

    repair_type,

    actual_issue,

    final_cost
):

    repair = RepairHistory(

        complaint=complaint,

        repair_type=repair_type,

        actual_issue=actual_issue,

        final_cost=final_cost
    )

    db.add(repair)

    db.commit()

    db.refresh(repair)

    return repair

# =========================================
# GET REPAIRS BY COMPLAINT
# =========================================

def get_repairs_by_complaint(

    db: Session,

    complaint
):

    repairs = db.query(

        RepairHistory

    ).filter(

        RepairHistory.complaint.ilike(
            f"%{complaint}%"
        )

    ).all()

    return repairs

# =========================================
# SAVE AI PREDICTION
# =========================================

def save_ai_prediction(

    db,

    complaint,

    ai_response,

    confidence,

    predicted_issue
):

    prediction = AIPrediction(

        complaint=complaint,

        ai_response=json.dumps(ai_response),

        confidence=confidence,

        predicted_issue=predicted_issue
    )

    db.add(prediction)

    db.commit()

    db.refresh(prediction)

    return prediction

# =========================================
# SAVE IMAGE ANALYSIS
# =========================================

def save_image_analysis(

    db,

    image_url,

    visible_damage,

    repair_type,

    estimated_cost,

    confidence
):

    image = ImageAnalysis(

        image_url=image_url,

        visible_damage=visible_damage,

        repair_type=repair_type,

        estimated_cost=estimated_cost,

        confidence=confidence
    )

    db.add(image)

    db.commit()

    db.refresh(image)

    return image

# =========================================
# SAVE FINAL ANALYSIS
# =========================================

def save_final_analysis(

    db,

    complaint,

    final_result
):

    analysis = FinalAnalysisHistory(

        complaint=complaint,

        final_result=json.dumps(final_result)
    )

    db.add(analysis)

    db.commit()

    db.refresh(analysis)

    return analysis