from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from src.models.models import Log, Employee, Embeddings
from decimal import Decimal
from fastapi import HTTPException, status

class ScanRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_latest_status(self, employee_id: int) -> str | None:
        result = await self.db.execute(
            select(Log.status)
            .where(Log.employee_id == employee_id)
            .order_by(Log.id.desc())
            .limit(1)
        )
        value = result.scalar_one_or_none()
        print(f"DB returned status: {value} for employee_id: {employee_id}")
        return value

    async def get_by_embeddings(self, vector: list[float]):

        distance = Embeddings.embedding.cosine_distance(vector)

        result = await self.db.execute(
            select(Employee, distance.label("distance"))
            .join(Embeddings, Employee.id == Embeddings.employee_id)
            .where(distance < 0.4)
            .order_by(distance)
            .limit(1)
        )

        return result.first()

    async def create_log(self, employee_id: int, stat: str, confidence: Decimal):
        log = Log(employee_id=employee_id, status=stat, confidence=confidence)
        self.db.add(log)
        await self.db.commit()
        await self.db.refresh(log)

        return log


    async def get_log(self, employee_id: int):

        result = await self.db.execute(
            select(Log.id).where(Log.employee_id == employee_id)
        )

        return result.scalar_one_or_none()

    async def refresh(self, instance):
        await self.db.refresh(instance)