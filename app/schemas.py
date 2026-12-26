
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    is_active: bool

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int



from pydantic import BaseModel, Field


class RiderCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=10, max_length=15)
    vehicle_number: str | None = Field(default=None, max_length=20)


class RiderResponse(BaseModel):
    id: int
    name: str
    phone: str
    vehicle_number: str | None
    is_available: bool

    class Config:
        from_attributes = True


class RiderAvailabilityUpdate(BaseModel):
    is_available: bool



class OrderCreate(BaseModel):
    pickup_address: str = Field(min_length=5, max_length=255)
    delivery_address: str = Field(min_length=5, max_length=255)
    total_amount: int = Field(gt=0)


class OrderResponse(BaseModel):
    id: int
    user_id: int
    rider_id: int | None
    pickup_address: str
    delivery_address: str
    status: str
    total_amount: int

    class Config:
        from_attributes = True


class OrderStatusUpdate(BaseModel):
    status: str = Field(
        pattern="^(pending|confirmed|picked_up|in_transit|delivered|cancelled)$"
    )
