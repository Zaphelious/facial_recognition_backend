from fastapi import APIRouter, status, UploadFile, File, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.employee.schemas import UserCreate, DepartmentCreate
from src.database import get_db
from typing import Annotated
from src.employee.services import validate_embedding, delete_employee, get_registration_embedding
from src.employee.models import Employee, Department, Embeddings
import asyncio

router = APIRouter(
    prefix="/employee",
    tags=["employee"]
)

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(request: Annotated[UserCreate, Depends(UserCreate.as_form)], file: Annotated[UploadFile, File()], db: Annotated[AsyncSession, Depends(get_db)]):

    image_bytes = await file.read()

    try:
        new_face_embeddings = await asyncio.to_thread(get_registration_embedding, image_bytes)

    except ValueError as e:

        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    existing_user_face, distance = await validate_embedding(db, new_face_embeddings)

    if existing_user_face:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Registration failed: This face is already registered to {existing_user_face.first_name} {existing_user_face.last_name}.")

    new_employee = Employee(
        first_name=request.first_name,
        last_name=request.last_name,
        department_id=request.department_id,
    )

    db.add(new_employee)

    await db.flush()

    new_embedding = Embeddings(
        employee_id=new_employee.id,
        embedding=new_face_embeddings,
    )

    db.add(new_embedding)

    await db.commit()

    return {"message": f"successfully registered!"}


@router.delete("/employee/{employee_id}", status_code=status.HTTP_200_OK)
async def remove_employee(employee_id: int, db: Annotated[AsyncSession, Depends(get_db)]):

    result = await delete_employee(db, employee_id)

    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    return {"message": f"successfully deleted!"}

@router.post("/department", status_code=status.HTTP_201_CREATED)
async def add_department(request: Annotated[DepartmentCreate, Depends()], db: Annotated[AsyncSession, Depends(get_db)]):

    result = await db.execute(
        select(Department).where(Department.name == request.name)
    )

    department = result.scalar_one_or_none()

    if department:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Department already exists")

    new_department = Department(
        name=request.name,
    )

    db.add(new_department)
    await db.commit()

    return {"message": f"Department successfully added!"}