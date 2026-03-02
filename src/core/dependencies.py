from fastapi import Depends
from typing import Annotated
from src.core.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from src.employee.repository import EmployeeRepository
from src.employee.services import EmployeeService
from src.scan.repository import ScanRepository
from src.scan.services import ScanServices

def get_employee_repo(db: Annotated[AsyncSession, Depends(get_db)]) -> EmployeeRepository:
    return EmployeeRepository(db)

def get_scan_repo(db: Annotated[AsyncSession, Depends(get_db)]) -> ScanRepository:
    return ScanRepository(db)

def get_employee_service(emp_repo: Annotated[EmployeeRepository, Depends(get_employee_repo)], scan_repo: Annotated[ScanRepository, Depends(get_scan_repo)]) -> EmployeeService:
    return EmployeeService(emp_repo, scan_repo)

def get_scan_services(repo: Annotated[ScanRepository, Depends(get_scan_repo)]) -> ScanServices:
    return ScanServices(repo)