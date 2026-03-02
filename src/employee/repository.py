from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.models.models import Employee, Embeddings, Department

class EmployeeRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_employee_by_id(self, employee_id: int):
        result = await self.db.execute(
            select(Employee).where(Employee.id == employee_id)
        )

        return result.scalar_one_or_none()


    async def create_employee(self, firstname: str, lastname: str, department_id: int, embeddings: list[float]):

        employee = Employee(first_name=firstname, last_name=lastname, department_id=department_id)
        self.db.add(employee)
        await self.db.flush()

        emb = Embeddings(employee_id=employee.id, embedding=embeddings)
        self.db.add(emb)
        await self.db.commit()
        await self.db.refresh(employee)

        return employee


    async def delete_employee(self, employee_id: int):
        result = await self.db.execute(
            select(Employee).where(Employee.id == employee_id)
        )

        employee = result.scalar_one_or_none()

        if not employee:
            return False

        await self.db.delete(employee)
        await self.db.commit()
        return True

    async def create_department(self, name: str) -> Department:

        department = Department(name=name)
        self.db.add(department)
        await self.db.commit()

        return department