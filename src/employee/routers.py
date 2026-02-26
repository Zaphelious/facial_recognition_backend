from fastapi import APIRouter, status, UploadFile, File, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from schemas import UserCreate
from src.database import get_db
from typing import Annotated
from services import get_registration_embedding
from services import validate_embedding, delete_employee
from models import Employee
import asyncio

router = APIRouter(
    prefix="/employee",
    tags=["scan"]
)

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(data: Annotated[UserCreate, Depends(UserCreate.as_form())], file: Annotated[UploadFile, File()], db: Annotated[AsyncSession, Depends(get_db())]):

    image_bytes = await file.read()

    try:
        new_face_embeddings = asyncio.to_thread(get_registration_embedding, image_bytes)

    except ValueError as e:

        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    existing_user_face, distance = validate_embedding(db, new_face_embeddings)

    if existing_user_face:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Registration failed: This face is already registered to {existing_user_face.first_name} {existing_user_face.last_name}.")

    new_employee = Employee(
        first_name=data.first_name,
        last_name=data.last_name,
    )

    db.add(new_employee)

    await db.commit()

    return {"message": f"successfully registered!}"}

@router.delete("/employee/{employee_id}", status_code=status.HTTP_200_OK)
async def delete_employee(employee_id: int, db: Annotated[AsyncSession, Depends(get_db)]):

    result = delete_employee(db, employee_id)

    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    return {"message": f"successfully deleted!"}