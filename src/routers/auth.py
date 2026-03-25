from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from src.database import get_db
from src.schemas.auth import UserCreate, UserResponse, UserLogin
from src.schemas.token import TokenResponse
from src.services.auth_service import create_user,get_user_by_username, get_user_by_email, verify_password
from src.utils import create_access_token
from src.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=201)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    user, error = await create_user(db, user_data)
    if error:
        raise HTTPException(status_code=400, detail=error)
    return user

@router.post("/login", response_model=TokenResponse)
async def login(credentials: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    user = await get_user_by_username(db, credentials.username)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    is_password_valid = verify_password(credentials.password, user.hashed_password)
    if not is_password_valid:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(data={"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
async def get_me(current_user=Depends(get_current_user)):
    return current_user