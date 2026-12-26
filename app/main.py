
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from jose import jwt, JWTError

from app.database import get_db
from app.models import User
from app.schemas import (
    UserCreate,
    UserResponse,
    UserLogin,
    TokenResponse
)

from app.models import Rider
from app.schemas import RiderCreate, RiderResponse, RiderAvailabilityUpdate


from app.schemas import OrderCreate,OrderResponse
from app.models import Order

from app.schemas import OrderStatusUpdate


from app.auth import (
    SECRET_KEY,
    ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    hash_password,
    verify_password,
    create_access_token
)


app = FastAPI(
    title="Tomato Live",
    description="Order Dispatch and Live Tracking Backend",
    version="1.0.0"
)

security = HTTPBearer()


# --------------------------------
# JWT AUTHENTICATION
# --------------------------------

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token"
            )

        user_id = int(user_id)

    except (JWTError, ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="User not found or inactive"
        )

    return user


# --------------------------------
# HOME API
# --------------------------------

@app.get("/")
def home():
    return {
        "message": "Tomato Live API is running"
    }


# --------------------------------
# HEALTH CHECK API
# --------------------------------

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# --------------------------------
# USER REGISTRATION API
# --------------------------------

@app.post(
    "/auth/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):

    existing_user = db.query(User).filter(
        User.email == str(user_data.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    new_user = User(
        name=user_data.name,
        email=str(user_data.email),
        hashed_password=hash_password(user_data.password)
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not register user"
        )


# --------------------------------
# USER LOGIN API
# --------------------------------

@app.post(
    "/auth/login",
    response_model=TokenResponse
)
def login_user(
    login_data: UserLogin,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.email == str(login_data.email)
    ).first()

    if not user or not verify_password(
        login_data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is inactive"
        )

    token = create_access_token(user.id)

    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }


# --------------------------------
# CURRENT USER PROFILE API
# --------------------------------

@app.get(
    "/auth/me",
    response_model=UserResponse
)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user


# --------------------------------
# RIDER REGISTRATION API
# --------------------------------

@app.post(
    "/riders",
    response_model=RiderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_rider(
    rider_data: RiderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    existing_rider = db.query(Rider).filter(
        Rider.phone == rider_data.phone
    ).first()

    if existing_rider:
        raise HTTPException(
            status_code=409,
            detail="Rider phone number already registered"
        )

    new_rider = Rider(
        name=rider_data.name,
        phone=rider_data.phone,
        vehicle_number=rider_data.vehicle_number
    )

    try:
        db.add(new_rider)
        db.commit()
        db.refresh(new_rider)
        return new_rider

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not register rider"
        )


# --------------------------------
# GET ALL RIDERS API
# --------------------------------

@app.get("/riders", response_model=list[RiderResponse])
def get_all_riders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    riders = db.query(Rider).all()
    return riders


# --------------------------------
# GET RIDER BY ID API
# --------------------------------

@app.get("/riders/{rider_id}", response_model=RiderResponse)
def get_rider_by_id(
    rider_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    rider = db.query(Rider).filter(
        Rider.id == rider_id
    ).first()

    if not rider:
        raise HTTPException(
            status_code=404,
            detail="Rider not found"
        )

    return rider


# --------------------------------
# UPDATE RIDER AVAILABILITY API
# --------------------------------

@app.patch(
    "/riders/{rider_id}/availability",
    response_model=RiderResponse
)
def update_rider_availability(
    rider_id: int,
    availability_data: RiderAvailabilityUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    rider = db.query(Rider).filter(
        Rider.id == rider_id
    ).first()

    if not rider:
        raise HTTPException(
            status_code=404,
            detail="Rider not found"
        )

    rider.is_available = availability_data.is_available

    try:
        db.commit()
        db.refresh(rider)
        return rider

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not update rider availability"
        )


# --------------------------------
# CREATE ORDER API
# --------------------------------

@app.post(
    "/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_order = Order(
        user_id=current_user.id,
        pickup_address=order_data.pickup_address,
        delivery_address=order_data.delivery_address,
        total_amount=order_data.total_amount,
        status="pending"
    )

    try:
        db.add(new_order)
        db.commit()
        db.refresh(new_order)

        return new_order

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create order"
        )


# --------------------------------
# GET ALL ORDERS API
# --------------------------------

@app.get("/orders", response_model=list[OrderResponse])
def get_all_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    orders = db.query(Order).filter(
        Order.user_id == current_user.id
    ).all()

    return orders



# --------------------------------
# GET ORDER BY ID API
# --------------------------------

@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order_by_id(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


# --------------------------------
# UPDATE ORDER STATUS API
# --------------------------------

@app.patch(
    "/orders/{order_id}/status",
    response_model=OrderResponse
)
def update_order_status(
    order_id: int,
    status_data: OrderStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status in ["delivered", "cancelled"]:
        raise HTTPException(
            status_code=400,
            detail="This order can no longer be updated"
        )

    order.status = status_data.status

    try:
        db.commit()
        db.refresh(order)
        return order

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not update order status"
        )


# --------------------------------
# CANCEL ORDER API
# --------------------------------

@app.delete("/orders/{order_id}")
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status in ["delivered", "cancelled"]:
        raise HTTPException(
            status_code=400,
            detail="Order cannot be cancelled"
        )

    order.status = "cancelled"

    try:
        db.commit()

        return {
            "message": "Order cancelled successfully",
            "order_id": order.id,
            "status": order.status
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not cancel order"
        )
