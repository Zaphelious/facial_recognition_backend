from fastapi import HTTPException, status
from src.helpers.helpers import get_faces_tensor_multi, get_multiple_embeddings
from src.scan.repository import ScanRepository
from decimal import Decimal
import asyncio

class ScanServices:

    def __init__(self, scan_repo: ScanRepository):
        self.scan_repo = scan_repo

    async def log_attendance(self, employee_id: int, confidence: Decimal):
        result_status = await self.scan_repo.get_latest_status(employee_id)

        next_status = "IN" if result_status is None or result_status == "OUT" else "OUT"

        new_log = await self.scan_repo.create_log(employee_id, next_status, confidence)

        return new_log


    async def scan_and_identify(self, img: bytes | str):

      tensors = await asyncio.to_thread(get_faces_tensor_multi, img)
      embeddings = await asyncio.to_thread(get_multiple_embeddings, tensors)

      recognized_faces = []

      for embedding in embeddings:
          matched_result = await self.scan_repo.get_by_embeddings(embedding)

          if matched_result:
              matched_employee, confidence = matched_result
              recognized_faces.append({"employee": matched_employee, "confidence": confidence})

      return recognized_faces


    async def scan_and_log(self, img: bytes | str):
        matches = await self.scan_and_identify(img)

        log_list = []

        if not matches:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No employee found")

        for match in matches:

            employee = match['employee']
            confidence = match['confidence']

            confidence_percent = round((1 - confidence) * 100, 2)

            await self.scan_repo.refresh(employee)

            log = await self.log_attendance(employee.id, confidence)
            log_list.append({
                "first_name": employee.first_name,
                "last_name": employee.last_name,
                "status": log.status,
                "confidence": log.confidence,
                "log_time": log.log_time
            })

        return log_list