
from fastapi import HTTPException
from sqlalchemy.orm import Session

from auth.security import (
    hash_password,
    verify_password,
    create_access_token
)

from models.user_model import User


def admin_only(current_user):
    if current_user.role != "Admin":
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to perform this operation"
        )


def register_new_user(
    db: Session,
    user,
    current_user
):
    admin_only(current_user)

    new_user = User(
        name=user.name,
        email=user.email,
        password=hash_password(user.password),
        role=user.role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


def get_users(
    db: Session,
    current_user
):
    admin_only(current_user)

    users = db.query(User).all()

    return users


def get_user_id(
    db: Session,
    current_user,
    user_id: int
):
    admin_only(current_user)

    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="No such user_id is present!"
        )

    return user


def login(
    db: Session,
    form_data
):
    user = (
        db.query(User)
        .filter(User.email == form_data.username)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid Credentials"
        )

    if not verify_password(
        form_data.password,
        user.password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid Credentials"
        )

    token = create_access_token(
        {
            "sub": user.email
        }
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


def admin_check_route(
        current_user
):
    return {
        "message" : "Welcome Admin!",
        "user" : current_user.name
    }