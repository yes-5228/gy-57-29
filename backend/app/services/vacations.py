from datetime import datetime

from fastapi import HTTPException, status

from app.models import Vacation, VacationStatus
from app.schemas import VacationCancel, VacationCreate, VacationRead
from app.store import coaches, next_id, vacations


def vacation_to_read(vacation: Vacation) -> VacationRead:
    coach = coaches[vacation.coach_id]
    return VacationRead(
        id=vacation.id,
        coach_id=coach.id,
        coach_name=coach.name,
        start_time=vacation.start_time,
        end_time=vacation.end_time,
        reason=vacation.reason,
        status=vacation.status,
        created_at=vacation.created_at,
        cancelled_at=vacation.cancelled_at,
    )


def list_vacations(coach_id: int | None = None, status_filter: VacationStatus | None = None) -> list[VacationRead]:
    values = sorted(vacations.values(), key=lambda item: item.start_time)
    if coach_id is not None:
        values = [item for item in values if item.coach_id == coach_id]
    if status_filter is not None:
        values = [item for item in values if item.status == status_filter]
    return [vacation_to_read(item) for item in values]


def _as_naive(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value
    return value.astimezone().replace(tzinfo=None)


def _has_vacation_conflict(coach_id: int, start_time: datetime, end_time: datetime, exclude_id: int | None = None) -> bool:
    return any(
        item.status == VacationStatus.active
        and item.coach_id == coach_id
        and (exclude_id is None or item.id != exclude_id)
        and start_time < item.end_time
        and end_time > item.start_time
        for item in vacations.values()
    )


def create_vacation(payload: VacationCreate) -> VacationRead:
    if payload.coach_id not in coaches or not coaches[payload.coach_id].active:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Active coach not found")

    start_time = _as_naive(payload.start_time)
    end_time = _as_naive(payload.end_time)

    if end_time <= datetime.now():
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Vacation end time must be in the future")

    if _has_vacation_conflict(payload.coach_id, start_time, end_time):
        raise HTTPException(status.HTTP_409_CONFLICT, "Coach already has a vacation in this time slot")

    vacation = Vacation(
        id=next_id("vacation"),
        coach_id=payload.coach_id,
        start_time=start_time,
        end_time=end_time,
        reason=payload.reason,
        created_at=datetime.now(),
    )
    vacations[vacation.id] = vacation
    return vacation_to_read(vacation)


def cancel_vacation(vacation_id: int, payload: VacationCancel) -> VacationRead:
    vacation = vacations.get(vacation_id)
    if not vacation:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Vacation not found")
    if vacation.status == VacationStatus.cancelled:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Vacation already cancelled")

    vacation.status = VacationStatus.cancelled
    vacation.cancelled_at = datetime.now()
    vacations[vacation.id] = vacation
    return vacation_to_read(vacation)


def is_coach_on_vacation(coach_id: int, start_time: datetime, end_time: datetime) -> bool:
    naive_start = _as_naive(start_time)
    naive_end = _as_naive(end_time)
    return _has_vacation_conflict(coach_id, naive_start, naive_end)
