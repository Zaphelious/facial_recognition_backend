from fastapi import APIRouter, status, UploadFile, File, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.employee.schemas import UserCreate, DepartmentCreate
from src.core.database import get_db
from typing import Annotated
from src.models.models import Employee, Department, Embeddings
from src.core.dependencies import get_employee_service
from src.employee.services import EmployeeService

router = APIRouter(
    prefix="/employee",
    tags=["employee"]
)

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(request: Annotated[UserCreate, Depends(UserCreate.as_form)], service: Annotated[EmployeeService, Depends(get_employee_service)], file: Annotated[UploadFile, File()]):

    image_bytes = await file.read()

    await service.register_employee(request.first_name, request.last_name, request.department_id, image_bytes)

    return {"message": f"successfully registered!"}


@router.delete("/employee/{employee_id}", status_code=status.HTTP_200_OK)
async def remove_employee(employee_id: int, service: Annotated[EmployeeService, Depends(get_employee_service)]):

    await  service.remove_employee(employee_id)

    return {"message": f"successfully deleted!"}

@router.post("/department", status_code=status.HTTP_201_CREATED)
async def add_department(request: Annotated[DepartmentCreate, Depends()], service: Annotated[EmployeeService, Depends(get_employee_service)]):

    await service.add_department(request.name)

    return {"message": f"Department successfully added!"}