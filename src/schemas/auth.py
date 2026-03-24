from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from typing import Annotated

# What we expect when someone registers
class UserCreate(BaseModel):
    username: Annotated[str, Field(..., min_length=3, max_length=50)]
    email: Annotated[EmailStr, Field(..., max_length=100)]
    password: Annotated[str, Field(..., min_length=6, max_length=50)]

    @field_validator("email")
    @classmethod
    def email_validator(cls, email: str) -> str:
        if "@" not in email:
            raise ValueError("Email must contain @")
        return email
    
    @field_validator("password")
    @classmethod
    def password_validator(cls, password: str) -> str:
        if len(password.strip()) < 6:
            raise ValueError("Password must be at least 6 characters long")
        return password

# What we send back — notice: NO password field!
class UserResponse(BaseModel):
    id: int
    username: Annotated[str, Field(..., min_length=3, max_length=50)]
    email: Annotated[EmailStr, Field(..., max_length=100)]

    model_config = {"from_attributes": True}

# Used internally when logging in
class UserLogin(BaseModel):
    email: Annotated[EmailStr, Field(..., max_length=100)]
    password: Annotated[str, Field(..., min_length=6, max_length=50)]

    @field_validator("email")
    @classmethod
    def email_validator(cls, email: str) -> str:
        if "@" not in email:
            raise ValueError("Email must contain @")
        return email
    
    @field_validator("password")
    @classmethod
    def password_validator(cls, password: str) -> str:
        if len(password.strip()) < 6:
            raise ValueError("Password must be at least 6 characters long")
        return password

