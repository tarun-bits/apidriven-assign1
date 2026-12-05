from pydantic import BaseModel, ConfigDict, Field


class PatientInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    age: int = Field(ge=1, le=120)
    sex: int = Field(ge=0, le=1, description="0=female, 1=male")
    cp: int = Field(ge=0, le=3, description="Chest pain type")
    trestbps: int = Field(ge=50, le=250, description="Resting blood pressure")
    chol: int = Field(ge=50, le=600, description="Serum cholesterol")
    fbs: int = Field(ge=0, le=1, description="Fasting blood sugar > 120 mg/dl")
    restecg: int = Field(ge=0, le=2, description="Resting ECG result")
    thalach: int = Field(ge=50, le=250, description="Max heart rate achieved")
    exang: int = Field(ge=0, le=1, description="Exercise induced angina")
    oldpeak: float = Field(ge=0, le=10, description="ST depression")
    slope: int = Field(ge=0, le=2, description="Slope of peak exercise ST")
    ca: int = Field(ge=0, le=4, description="Number of major vessels")
    thal: int = Field(ge=0, le=3, description="Thalassemia code")


class PredictResponse(BaseModel):
    prediction: int
    label: str
    probabilities: dict[str, float]
    educational_use_only: bool


class HealthResponse(BaseModel):
    status: str
    group_id: str
    roll_number: str
    business_problem: str
