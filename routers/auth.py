
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm

from database.db import SessionLocal
from models.user_model import User
from schemas.user_schema import (
    UserCreate,
    UserResponse,
    TokenResponse
)

from services.auth_service import get_current_user
from dependencies.roles import require_role

from services.authentication_service import (
    register_new_user,
    get_users as get_users_service,
    get_user_id,
    login,
    admin_check_route
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/register", response_model=UserResponse)
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return register_new_user(
        db=db,
        user=user,
        current_user=current_user
    )


@router.get("/users", response_model=list[UserResponse])
def get_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_users_service(
        db=db,
        current_user=current_user
    )


@router.get("/users/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_user_id(
        db=db,
        current_user=current_user,
        user_id=user_id
    )


@router.post("/login", response_model=TokenResponse)
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    return login(
        db=db,
        form_data=form_data
    )


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user)
):
    return current_user


@router.get("/admin")
def admin_only_route(
    current_user: User = Depends(require_role("Admin"))
):
    return admin_check_route(current_user)