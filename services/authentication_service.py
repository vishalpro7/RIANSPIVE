from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from auth.security import hash_password
from auth.security import (verify_password, create_access_token)
from fastapi.security import OAuth2PasswordRequestForm
from models.user_model import User


def admin_only(
        current_user
):
    if current_user.role != "Admin":
        raise HTTPException(
            status_code = 403, 
            detail = "You are not authorized to perform this operation"
        )



def register_new_user(
        db : Session, 
        user, 
        current_user
):

    admin_only(current_user)

    new_user = User(
        name = user.name, 
        email = user.email, 
        password = hash_password(user.password),
        role = user.role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)


def get_users(
        db : Session, 
        current_user
):

    admin_only(current_user)
    users = db.query(User).all()

    return users

def get_user_id(
        db : Session, 
        current_user, 
        user_id
):
    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code = 404, 
            detail = "No such user_id is present!"
        )

    return user

def login(
        db : Session, 
        form_data, 
        current_user
):
    admin_only(current_user)

    user = (
        db.query(User)
        .filter(User.email == form_data.username)
        .first()
    )

    verify_password(
        form_data.password, 
        User.password
    )

    if not verify_password(
        form_data.password, 
        User.password
    ):
        raise HTTPException(
            status_code = 401, 
            detail = "Invalid Credentials"
        )

    token = create_access_token(
        {
            "sub" : user.email
        }
    )

    return {
        "access_token" : token, 
        "token_type" : "bearer"
    }

def get_me(
        db : Session, 
        current_user
):
    return current_user




