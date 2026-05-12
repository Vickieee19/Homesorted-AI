from fastapi import FastAPI

from models import *
from prompts import *
from ai_services import *
from utils import *

from probability_db import issue_probability_db

from rag import (
    search_similar_repairs,
    add_repair_data
)

from database import SessionLocal

from crud import (

    create_repair,

    save_ai_prediction,

    save_image_analysis,

    save_final_analysis
)

from analytics import (
    calculate_probabilities
)

from tables import RepairHistory

app = FastAPI()

# =========================================
# ROOT
# =========================================

@app.get("/")
async def root():

    return {
        "message": "Production Repair AI Running"
    }

# =========================================
# TEXT ANALYSIS
# =========================================

@app.post("/analyze")
async def analyze(data: AnalyzeRequest):

    db = SessionLocal()

    try:

        # -----------------------------------
        # VALIDATION
        # -----------------------------------

        if not data.complaint.strip():

            return {
                "error": "Complaint cannot be empty"
            }

        # -----------------------------------
        # RAG SEARCH
        # -----------------------------------

        similar_repairs = search_similar_repairs(
            data.complaint
        )

        # -----------------------------------
        # PROMPT
        # -----------------------------------

        prompt = f"""
        Analyze this repair complaint for Indian local service market.

        Category:
        {data.category}

        Complaint:
        {data.complaint}

        Similar Past Repairs:
        {similar_repairs}

        IMPORTANT RULES:
        - Use Indian rupees only (₹)
        - Never use dollars ($)
        - Use realistic Indian repair pricing
        - Use past repair history for reasoning
        - Severity:
          Low / Medium / High / Severe
        - Urgency:
          Low / Medium / High
        - Confidence must include %
        - technician_required:
          Yes or No
        - Return ONLY valid JSON
        - No markdown

        Return format:

        {{
          "category":"",
          "possible_issue":"",
          "severity":"",
          "urgency":"",
          "estimated_cost":"",
          "confidence":"",
          "technician_required":""
        }}
        """

        # -----------------------------------
        # RUN TEXT AI
        # -----------------------------------

        result = run_text_ai(prompt)

        # -----------------------------------
        # DYNAMIC DATABASE PRICING
        # -----------------------------------

        possible_issue = (
            result.get(
                "possible_issue",
                ""
            )
            .lower()
            .strip()
        )

        estimated_price = (
            result.get(
                "estimated_cost",
                "₹1000 - ₹3000"
            )
        )

        db_repairs = db.query(
            RepairHistory
        ).filter(

            RepairHistory.actual_issue.ilike(
                f"%{possible_issue}%"
            )

        ).all()

        prices = []

        for repair in db_repairs:

            try:

                price = (
                    repair.final_cost
                    .replace("₹", "")
                    .strip()
                )

                price = int(price)

                prices.append(price)

            except:
                pass

        if len(prices) > 0:

            min_price = min(prices)

            max_price = max(prices)

            estimated_price = (
                f"₹{min_price} - ₹{max_price}"
            )

        result["estimated_cost"] = (
            estimated_price
        )

        # -----------------------------------
        # INSPECTION FEE
        # -----------------------------------

        result["inspection_fee"] = (
            "₹100 - ₹200"
        )

        # -----------------------------------
        # MANUAL PROBABILITY RULES
        # -----------------------------------

        complaint = data.complaint.lower()

        for key in issue_probability_db:

            if key in complaint:

                probability_data = (
                    issue_probability_db[key]
                )

                result["primary_issue"] = (
                    probability_data["primary_issue"]
                )

                result["secondary_issue"] = (
                    probability_data["secondary_issue"]
                )

                break

        # -----------------------------------
        # DATABASE LEARNED PROBABILITIES
        # -----------------------------------

        learned_probabilities = (
            calculate_probabilities(
                data.complaint
            )
        )

        result["issue_probabilities"] = (
            learned_probabilities
        )

        # -----------------------------------
        # SAVE AI PREDICTION
        # -----------------------------------

        save_ai_prediction(

            db,

            data.complaint,

            result,

            result.get("confidence"),

            result.get("possible_issue")
        )

        return result

    except Exception as e:

        return {
            "error": str(e)
        }

    finally:

        db.close()

# =========================================
# IMAGE ANALYSIS
# =========================================

@app.post("/analyze-image")
async def analyze_image(data: ImageAnalyzeRequest):

    db = SessionLocal()

    try:

        # -----------------------------------
        # IMAGE VALIDATION
        # -----------------------------------

        if not validate_image(data.image_url):

            return {
                "error":
                "Low quality or invalid image"
            }

        # -----------------------------------
        # IMAGE PROMPT
        # -----------------------------------

        prompt = build_image_prompt(
            data.category,
            data.complaint
        )

        # -----------------------------------
        # RUN VISION AI
        # -----------------------------------

        result = run_vision_ai(
            prompt,
            data.image_url
        )

        # -----------------------------------
        # LOW CONFIDENCE CHECK
        # -----------------------------------

        if low_confidence(
            result["confidence"]
        ):

            result[
                "manual_inspection_required"
            ] = "Yes"

        # -----------------------------------
        # SAVE IMAGE ANALYSIS
        # -----------------------------------

        save_image_analysis(

            db,

            data.image_url,

            result.get("visible_damage"),

            result.get("repair_type"),

            result.get("estimated_cost"),

            result.get("confidence")
        )

        return result

    except Exception as e:

        return {
            "error": str(e)
        }

    finally:

        db.close()

# =========================================
# FINAL COMBINED ANALYSIS
# =========================================

@app.post("/final-analysis")
async def final_analysis(
    data: FinalAnalysisRequest
):

    db = SessionLocal()

    try:

        final_result = {

            "category":
            data.category,

            "customer_issue":
            data.text_analysis.get(
                "possible_issue"
            ),

            "visible_damage":
            data.image_analysis.get(
                "visible_damage"
            ),

            "severity":
            data.image_analysis.get(
                "severity"
            ),

            "estimated_cost":
            data.image_analysis.get(
                "estimated_cost"
            ),

            "repair_type":
            data.image_analysis.get(
                "repair_type"
            ),

            "confidence":
            data.image_analysis.get(
                "confidence"
            ),

            "inspection_fee":
            data.text_analysis.get(
                "inspection_fee"
            ),

            "primary_issue":
            data.text_analysis.get(
                "primary_issue"
            ),

            "secondary_issue":
            data.text_analysis.get(
                "secondary_issue"
            ),

            "issue_probabilities":
            data.text_analysis.get(
                "issue_probabilities"
            )
        }

        # -----------------------------------
        # SAVE FINAL ANALYSIS
        # -----------------------------------

        save_final_analysis(

            db,

            data.complaint,

            final_result
        )

        return final_result

    except Exception as e:

        return {
            "error": str(e)
        }

    finally:

        db.close()

# =========================================
# SAVE COMPLETED REPAIR
# =========================================

@app.post("/save-repair")
async def save_repair(data: dict):

    db = SessionLocal()

    try:

        # -----------------------------------
        # NORMALIZE DATA
        # -----------------------------------

        complaint = (
            data["complaint"]
            .lower()
            .strip()
        )

        repair_type = (
            data["repair_type"]
            .lower()
            .strip()
        )

        actual_issue = (
            data["actual_issue"]
            .lower()
            .strip()
        )

        final_cost = (
            data["final_cost"]
            .strip()
        )

        # -----------------------------------
        # SAVE TO DATABASE
        # -----------------------------------

        repair = create_repair(

            db,

            complaint,

            repair_type,

            actual_issue,

            final_cost
        )

        # -----------------------------------
        # SAVE TO RAG MEMORY
        # -----------------------------------

        add_repair_data(

            complaint,

            repair_type,

            actual_issue,

            final_cost
        )

        return {

            "message":
            "Repair saved successfully",

            "repair_id":
            repair.id,

            "stored_data": {

                "complaint":
                complaint,

                "repair_type":
                repair_type,

                "actual_issue":
                actual_issue,

                "final_cost":
                final_cost
            }
        }

    except Exception as e:

        return {
            "error": str(e)
        }

    finally:

        db.close()