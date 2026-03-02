from fastapi import APIRouter, status, UploadFile, File, Depends, HTTPException
from src.scan.schemas import ScanResponse
from src.scan.services import ScanServices
from src.core.dependencies import get_scan_services
from typing import Annotated

router = APIRouter(
    prefix="/scan",
    tags=["scan"]
)

@router.post("/", response_model=list[ScanResponse] ,status_code=status.HTTP_200_OK)
async def scan(file: Annotated[UploadFile, File()], service: Annotated[ScanServices, Depends(get_scan_services)]):

    image_bytes = await file.read()

    return await service.scan_and_log(image_bytes)

