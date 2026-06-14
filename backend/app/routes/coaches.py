from fastapi import APIRouter, HTTPException, status

from app.models import Coach, VacationStatus
from app.schemas import CoachCreate, CoachRead, VacationCancel, VacationCreate, VacationRead
from app.services.vacations import cancel_vacation, create_vacation, list_vacations
from app.store import coaches, next_id

router = APIRouter()


@router.get("", response_model=list[CoachRead])
def list_coaches(active: bool | None = None) -> list[Coach]:
    values = list(coaches.values())
    if active is not None:
        values = [coach for coach in values if coach.active == active]
    return values


@router.post("", response_model=CoachRead, status_code=201)
def create_coach(payload: CoachCreate) -> Coach:
    coach = Coach(id=next_id("coach"), **payload.model_dump())
    coaches[coach.id] = coach
    return coach


@router.patch("/{coach_id}/active", response_model=CoachRead)
def update_coach_active(coach_id: int, active: bool) -> Coach:
    coach = coaches.get(coach_id)
    if not coach:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Coach not found")
    coach.active = active
    coaches[coach.id] = coach
    return coach


@router.get("/vacations", response_model=list[VacationRead])
def get_vacations(coach_id: int | None = None, status: VacationStatus | None = None) -> list[VacationRead]:
    return list_vacations(coach_id, status)


@router.post("/vacations", response_model=VacationRead, status_code=201)
def submit_vacation(payload: VacationCreate) -> VacationRead:
    return create_vacation(payload)


@router.post("/vacations/{vacation_id}/cancel", response_model=VacationRead)
def cancel(vacation_id: int, payload: VacationCancel) -> VacationRead:
    return cancel_vacation(vacation_id, payload)
