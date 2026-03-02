from src.employee.repository import EmployeeRepository
from src.scan.repository import ScanRepository
from src.models.models import Employee, Department
from src.helpers.helpers import get_faces_tensor_single, get_registration_embedding
from fastapi import HTTPException, status
import asyncio

class EmployeeService:
    def __init__(self, emp_repo: EmployeeRepository, scan_repo: ScanRepository):
        self.emp_repo = emp_repo
        self.scan_repo = scan_repo

    async def register_employee(self, first_name: str, last_name: str, department_id: int, image: bytes) -> Employee:

        tensor =  await asyncio.to_thread(get_faces_tensor_single, image)
        embedding = await asyncio.to_thread(get_registration_embedding, tensor)

        match_result = await self.scan_repo.get_by_embeddings(embedding)

        if match_result:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Employee already exists")

        return await self.emp_repo.create_employee(firstname=first_name, lastname=last_name, department_id=department_id, embeddings=embedding)


    async def remove_employee(self, employee_id: int) -> dict[str, str]:

        result = await self.emp_repo.delete_employee(employee_id)

        if not result:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

        return {"message": "Employee successfully removed!"}

    async def add_department(self, department_name: str):

        department = await self.emp_repo.create_department(department_name)

        if department:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Department already exists")

        return department