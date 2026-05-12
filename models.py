from pydantic import BaseModel

class AnalyzeRequest(BaseModel):
    category: str
    complaint: str

class ImageAnalyzeRequest(BaseModel):
    category: str
    complaint: str
    image_url: str

class FinalAnalysisRequest(BaseModel):
    category: str
    complaint: str
    text_analysis: dict
    image_analysis: dict