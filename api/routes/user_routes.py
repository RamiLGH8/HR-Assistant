import sys, os
# Ensure the project root is on sys.path so absolute imports work
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from db.db_connection import get_db
from crud.users import get_user_by_email, get_user_by_id, create_user
from auth.auth import hash_password, verify_password, create_access_token, verify_token
from schemas.auth_schema import UserCreate, UserLogin, Token

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


# DB Dependency
get_db = get_db


# -------------------------
# REGISTER
# -------------------------
@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    print(f"Registering user: {user.email}")
    hashed_pw = hash_password(user.password)

    new_user = create_user(db, user.email, hashed_pw)
    access_token = create_access_token(
        data={"sub": str(new_user.id)}
    )

    return {"message": "User created", "user_id": str(new_user.id), "access_token": access_token}


# -------------------------
# LOGIN
# -------------------------
@router.post("/login", response_model=Token)
def login(user: UserLogin, db: Session = Depends(get_db)):

    db_user = get_user_by_email(db, user.email)

    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token(
        data={"sub": str(db_user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# -------------------------
# GET CURRENT USER
# -------------------------
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    user_id = verify_token(token)

    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user


@router.get("/me")
def read_me(current_user=Depends(get_current_user)):
    return {"user_id": str(current_user.id)}
