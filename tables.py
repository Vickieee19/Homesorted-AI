from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Text

from database import Base

# =========================================
# REPAIR HISTORY
# =========================================

class RepairHistory(Base):

    __tablename__ = "repair_history"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    complaint = Column(String)

    repair_type = Column(String)

    actual_issue = Column(String)

    final_cost = Column(String)

# =========================================
# AI PREDICTIONS
# =========================================

class AIPrediction(Base):

    __tablename__ = "ai_predictions"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    complaint = Column(Text)

    ai_response = Column(Text)

    confidence = Column(String)

    predicted_issue = Column(String)

# =========================================
# IMAGE ANALYSIS
# =========================================

class ImageAnalysis(Base):

    __tablename__ = "image_analysis"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    image_url = Column(Text)

    visible_damage = Column(Text)

    repair_type = Column(String)

    estimated_cost = Column(String)

    confidence = Column(String)

# =========================================
# FINAL ANALYSIS
# =========================================

class FinalAnalysisHistory(Base):

    __tablename__ = "final_analysis_history"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    complaint = Column(Text)

    final_result = Column(Text)