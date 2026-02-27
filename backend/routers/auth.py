from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta

from .auth_utils import create_access_token, get_current_user_token, ACCESS_TOKEN_EXPIRE_MINUTES, verify_password, get_password_hash
from models import UserCreate, UserResponse, UserInDB, Token, Role
from database import db

router = APIRouter(tags=["auth"])

async def get_user_from_db(username: str):
    user_doc = await db.users.find_one({"username": username})
    if user_doc:
        return UserInDB(**user_doc)
    return None

async def get_current_user(token: str = Depends(get_current_user_token)):
    user = await get_user_from_db(token) # The token logic actually returns username as 'sub', get_current_user_token decodes it and returns username
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

async def get_current_active_user(current_user: UserInDB = Depends(get_current_user)):
    return current_user

async def require_admin(current_user: UserInDB = Depends(get_current_active_user)):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return current_user

async def require_medical_staff(current_user: UserInDB = Depends(get_current_active_user)):
    if current_user.role not in [Role.ADMIN, Role.DOCTOR, Role.NURSE]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Medical staff access required")
    return current_user

@router.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = await get_user_from_db(form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/register", response_model=UserResponse)
async def register_user(user_in: UserCreate):
    # Check if user already exists
    existing_user = await get_user_from_db(user_in.username)
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="The user with this username already exists in the system.",
        )
    
    hashed_password = get_password_hash(user_in.password)
    user_db = UserInDB(
        **user_in.model_dump(exclude={"password"}),
        hashed_password=hashed_password
    )
    
    await db.users.insert_one(user_db.model_dump())
    
    return UserResponse(
        id=user_db.username,
        username=user_db.username,
        email=user_db.email,
        full_name=user_db.full_name,
        role=user_db.role
    )

@router.get("/users/me", response_model=UserResponse)
async def read_users_me(current_user: UserInDB = Depends(get_current_active_user)):
    user_resp = UserResponse(
        id=current_user.username,
        username=current_user.username,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role
    )
    return user_resp
