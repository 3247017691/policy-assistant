"""Request/Response DTO -- Fieldname andfrontend,policyhub-insurance-app REST Interfaces areconsistent (direct re-useresolution))."""
import datetime
from typing import List, Optional

from pydantic import BaseModel, Field



class DiseaseItem(BaseModel):
    """Singlediseases."""
    name: str = Field("", description="Name ofdisease")
    duration: Optional[str] = Field(None, description="Longperiod ofillness,suchas3Year,6Month")
    status: Optional[str] = Field(None, description="Currentstatusactive/controlled/cured")


class DiseaseInfo(BaseModel):
    """Diseaseinformation (httpx Tranquility policyhub-insurance-app Request)."""
    diseases: List[DiseaseItem] = Field(default_factory=list, description="DiseaseList")
    severity: Optional[str] = Field(None, description="Overallseveritymild/moderate/severe")
    hasHistory: Optional[bool] = Field(None, description="Is there ahistory ofpastillness?")
    onMedication: Optional[bool] = Field(None, description="Are youtakingdrugs?")
    highRisk: Optional[bool] = Field(None, description="Highrisk (cancer,heartdisease,etc.))")
    remark: Optional[str] = Field(None, description="Remarks")


class ApplicantInfo(BaseModel):
    """Information on theinsuredperson."""
    name: Optional[str] = Field(None, description="Name")
    age: Optional[int] = Field(None, description="Age")
    gender: Optional[str] = Field(None, description="GenderM(Male)/F(Female)")
    income: Optional[float] = Field(None, description="Annualincome ())")
    city: Optional[str] = Field(None, description="City")
    healthDeclaration: Optional[str] = Field(None, description="Healthmessagetext (naturallanguagedescription))")


class AiChatMessage(BaseModel):
    """Sessionmessage."""
    role: str = Field(..., description="user / assistant")
    content: str = Field("", description="MessageContents")
    timestamp: Optional[str] = Field(None, description="Time yyyy-MM-dd HH:mm:ss")


class AdvisorSessionSummary(BaseModel):
    """Summary ofsessions."""
    sessionId: str = Field(..., description="SessionID")
    title: str = Field("NewDialogue", description="SessionTitle (Firstround ofquestionsgeneration))")
    createdAt: Optional[str] = None
    updatedAt: Optional[str] = None
    messageCount: int = Field(0, description="Number ofmessages (questions andanswersperround) +2)")


__all__ = [
    "DiseaseItem", "DiseaseInfo", "ApplicantInfo",
    "AiChatMessage", "AdvisorSessionSummary",
]
