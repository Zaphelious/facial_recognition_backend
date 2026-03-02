from pydantic import BaseModel, ConfigDict
from datetime import datetime

class ScanResponse(BaseModel):
    first_name: str
    last_name: str
    status: str
    confidence: float
    log_time: datetime

    model_config = ConfigDict(from_attributes=True)