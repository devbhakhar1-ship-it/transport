from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Security
SECRET_KEY = os.getenv("SECRET_KEY", "transport_secret_key_change_in_production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 43200  # 30 days

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# ===== MODELS =====

class User(BaseModel):
    id: Optional[str] = None
    mobile: str
    name: str
    role: str  # admin or user
    password: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class UserCreate(BaseModel):
    mobile: str
    name: str
    password: str
    role: str = "user"

class LoginRequest(BaseModel):
    mobile: str
    password: str

class LoginResponse(BaseModel):
    token: str
    user: User

class Party(BaseModel):
    id: Optional[str] = None
    name: str
    mobile: str
    address: str
    gst_no: str
    opening_balance: float = 0.0
    status: str = "active"
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PartyCreate(BaseModel):
    name: str
    mobile: str
    address: str
    gst_no: str
    opening_balance: float = 0.0
    status: str = "active"

class Vehicle(BaseModel):
    id: Optional[str] = None
    vehicle_number: str
    owner_name: str
    driver_id: Optional[str] = None
    driver_name: Optional[str] = None
    vehicle_type: str
    opening_km: float = 0.0
    status: str = "active"
    created_at: datetime = Field(default_factory=datetime.utcnow)

class VehicleCreate(BaseModel):
    vehicle_number: str
    owner_name: str
    driver_id: Optional[str] = None
    vehicle_type: str
    opening_km: float = 0.0
    status: str = "active"

class Driver(BaseModel):
    id: Optional[str] = None
    name: str
    mobile: str
    license_number: str
    opening_balance: float = 0.0
    status: str = "active"
    created_at: datetime = Field(default_factory=datetime.utcnow)

class DriverCreate(BaseModel):
    name: str
    mobile: str
    license_number: str
    opening_balance: float = 0.0
    status: str = "active"

class Tour(BaseModel):
    id: Optional[str] = None
    tour_number: str
    date: datetime
    party_id: str
    party_name: Optional[str] = None
    vehicle_id: str
    vehicle_number: Optional[str] = None
    driver_id: str
    driver_name: Optional[str] = None
    from_place: str
    to_place: str
    quantity: float = 0.0
    rate: float = 0.0
    full_rent: float = 0.0
    total_rent: float = 0.0
    remarks: str = ""
    status: str = "running"  # running, completed
    created_at: datetime = Field(default_factory=datetime.utcnow)

class TourCreate(BaseModel):
    date: datetime
    party_id: str
    vehicle_id: str
    driver_id: str
    from_place: str
    to_place: str
    quantity: float = 0.0
    rate: float = 0.0
    full_rent: float = 0.0
    remarks: str = ""

class Expense(BaseModel):
    id: Optional[str] = None
    tour_id: str
    expense_head: str  # Diesel, Toll, Driver Advance, Repair, Food, Parking, Other
    amount: float
    remarks: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ExpenseCreate(BaseModel):
    tour_id: str
    expense_head: str
    amount: float
    remarks: str = ""

class Ledger(BaseModel):
    id: Optional[str] = None
    entity_type: str  # party, driver, vehicle, cash
    entity_id: str
    entity_name: Optional[str] = None
    transaction_type: str  # tour, expense, payment
    debit: float = 0.0
    credit: float = 0.0
    balance: float = 0.0
    tour_id: Optional[str] = None
    date: datetime
    remarks: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)

class DashboardStats(BaseModel):
    total_tours: int
    running_tours: int
    completed_tours: int
    pending_payments: float
    today_expenses: float
    cash_balance: float


# ===== HELPER FUNCTIONS =====

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        mobile: str = payload.get("sub")
        if mobile is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        
        user_doc = await db.users.find_one({"mobile": mobile})
        if user_doc is None:
            raise HTTPException(status_code=401, detail="User not found")
        
        user_doc["id"] = str(user_doc["_id"])
        return User(**user_doc)
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

async def get_next_tour_number():
    last_tour = await db.tours.find_one(sort=[("created_at", -1)])
    if last_tour and "tour_number" in last_tour:
        try:
            last_num = int(last_tour["tour_number"].replace("TOUR", ""))
            return f"TOUR{last_num + 1:05d}"
        except:
            pass
    return "TOUR00001"


# ===== AUTHENTICATION ROUTES =====

@api_router.post("/auth/login", response_model=LoginResponse)
async def login(login_data: LoginRequest):
    user_doc = await db.users.find_one({"mobile": login_data.mobile})
    if not user_doc:
        raise HTTPException(status_code=401, detail="Invalid mobile or password")
    
    if not verify_password(login_data.password, user_doc["password"]):
        raise HTTPException(status_code=401, detail="Invalid mobile or password")
    
    access_token = create_access_token(data={"sub": user_doc["mobile"]})
    user_doc["id"] = str(user_doc["_id"])
    user_doc.pop("password")
    
    return LoginResponse(token=access_token, user=User(**user_doc))

@api_router.post("/auth/create-user", response_model=User)
async def create_user(user_data: UserCreate, current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admin can create users")
    
    existing = await db.users.find_one({"mobile": user_data.mobile})
    if existing:
        raise HTTPException(status_code=400, detail="User with this mobile already exists")
    
    hashed_password = get_password_hash(user_data.password)
    user_dict = user_data.dict()
    user_dict["password"] = hashed_password
    user_dict["created_at"] = datetime.utcnow()
    
    result = await db.users.insert_one(user_dict)
    user_dict["id"] = str(result.inserted_id)
    user_dict.pop("password")
    
    return User(**user_dict)

@api_router.get("/auth/me", response_model=User)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


# ===== DASHBOARD ROUTES =====

@api_router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(current_user: User = Depends(get_current_user)):
    total_tours = await db.tours.count_documents({})
    running_tours = await db.tours.count_documents({"status": "running"})
    completed_tours = await db.tours.count_documents({"status": "completed"})
    
    # Calculate pending payments from party ledger
    party_ledgers = await db.ledgers.find({"entity_type": "party"}).to_list(10000)
    pending_payments = sum(ledger.get("balance", 0) for ledger in party_ledgers)
    
    # Today's expenses
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_expenses_list = await db.expenses.find({"created_at": {"$gte": today_start}}).to_list(10000)
    today_expenses = sum(exp.get("amount", 0) for exp in today_expenses_list)
    
    # Cash balance from cash ledger
    cash_ledgers = await db.ledgers.find({"entity_type": "cash"}).to_list(10000)
    cash_balance = sum(ledger.get("balance", 0) for ledger in cash_ledgers)
    
    return DashboardStats(
        total_tours=total_tours,
        running_tours=running_tours,
        completed_tours=completed_tours,
        pending_payments=pending_payments,
        today_expenses=today_expenses,
        cash_balance=cash_balance
    )


# ===== PARTY ROUTES =====

@api_router.post("/parties", response_model=Party)
async def create_party(party_data: PartyCreate, current_user: User = Depends(get_current_user)):
    party_dict = party_data.dict()
    party_dict["created_at"] = datetime.utcnow()
    result = await db.parties.insert_one(party_dict)
    party_dict["id"] = str(result.inserted_id)
    return Party(**party_dict)

@api_router.get("/parties", response_model=List[Party])
async def get_parties(current_user: User = Depends(get_current_user)):
    parties = await db.parties.find().to_list(10000)
    for party in parties:
        party["id"] = str(party["_id"])
    return [Party(**party) for party in parties]

@api_router.get("/parties/{party_id}", response_model=Party)
async def get_party(party_id: str, current_user: User = Depends(get_current_user)):
    party = await db.parties.find_one({"_id": ObjectId(party_id)})
    if not party:
        raise HTTPException(status_code=404, detail="Party not found")
    party["id"] = str(party["_id"])
    return Party(**party)

@api_router.put("/parties/{party_id}", response_model=Party)
async def update_party(party_id: str, party_data: PartyCreate, current_user: User = Depends(get_current_user)):
    result = await db.parties.update_one(
        {"_id": ObjectId(party_id)},
        {"$set": party_data.dict()}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Party not found")
    
    party = await db.parties.find_one({"_id": ObjectId(party_id)})
    party["id"] = str(party["_id"])
    return Party(**party)

@api_router.delete("/parties/{party_id}")
async def delete_party(party_id: str, current_user: User = Depends(get_current_user)):
    result = await db.parties.delete_one({"_id": ObjectId(party_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Party not found")
    return {"message": "Party deleted successfully"}


# ===== VEHICLE ROUTES =====

@api_router.post("/vehicles", response_model=Vehicle)
async def create_vehicle(vehicle_data: VehicleCreate, current_user: User = Depends(get_current_user)):
    vehicle_dict = vehicle_data.dict()
    vehicle_dict["created_at"] = datetime.utcnow()
    
    if vehicle_dict.get("driver_id"):
        driver = await db.drivers.find_one({"_id": ObjectId(vehicle_dict["driver_id"])})
        if driver:
            vehicle_dict["driver_name"] = driver.get("name")
    
    result = await db.vehicles.insert_one(vehicle_dict)
    vehicle_dict["id"] = str(result.inserted_id)
    return Vehicle(**vehicle_dict)

@api_router.get("/vehicles", response_model=List[Vehicle])
async def get_vehicles(current_user: User = Depends(get_current_user)):
    vehicles = await db.vehicles.find().to_list(10000)
    for vehicle in vehicles:
        vehicle["id"] = str(vehicle["_id"])
    return [Vehicle(**vehicle) for vehicle in vehicles]

@api_router.get("/vehicles/{vehicle_id}", response_model=Vehicle)
async def get_vehicle(vehicle_id: str, current_user: User = Depends(get_current_user)):
    vehicle = await db.vehicles.find_one({"_id": ObjectId(vehicle_id)})
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    vehicle["id"] = str(vehicle["_id"])
    return Vehicle(**vehicle)

@api_router.put("/vehicles/{vehicle_id}", response_model=Vehicle)
async def update_vehicle(vehicle_id: str, vehicle_data: VehicleCreate, current_user: User = Depends(get_current_user)):
    vehicle_dict = vehicle_data.dict()
    
    if vehicle_dict.get("driver_id"):
        driver = await db.drivers.find_one({"_id": ObjectId(vehicle_dict["driver_id"])})
        if driver:
            vehicle_dict["driver_name"] = driver.get("name")
    
    result = await db.vehicles.update_one(
        {"_id": ObjectId(vehicle_id)},
        {"$set": vehicle_dict}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
    vehicle = await db.vehicles.find_one({"_id": ObjectId(vehicle_id)})
    vehicle["id"] = str(vehicle["_id"])
    return Vehicle(**vehicle)

@api_router.delete("/vehicles/{vehicle_id}")
async def delete_vehicle(vehicle_id: str, current_user: User = Depends(get_current_user)):
    result = await db.vehicles.delete_one({"_id": ObjectId(vehicle_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return {"message": "Vehicle deleted successfully"}


# ===== DRIVER ROUTES =====

@api_router.post("/drivers", response_model=Driver)
async def create_driver(driver_data: DriverCreate, current_user: User = Depends(get_current_user)):
    driver_dict = driver_data.dict()
    driver_dict["created_at"] = datetime.utcnow()
    result = await db.drivers.insert_one(driver_dict)
    driver_dict["id"] = str(result.inserted_id)
    return Driver(**driver_dict)

@api_router.get("/drivers", response_model=List[Driver])
async def get_drivers(current_user: User = Depends(get_current_user)):
    drivers = await db.drivers.find().to_list(10000)
    for driver in drivers:
        driver["id"] = str(driver["_id"])
    return [Driver(**driver) for driver in drivers]

@api_router.get("/drivers/{driver_id}", response_model=Driver)
async def get_driver(driver_id: str, current_user: User = Depends(get_current_user)):
    driver = await db.drivers.find_one({"_id": ObjectId(driver_id)})
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    driver["id"] = str(driver["_id"])
    return Driver(**driver)

@api_router.put("/drivers/{driver_id}", response_model=Driver)
async def update_driver(driver_id: str, driver_data: DriverCreate, current_user: User = Depends(get_current_user)):
    result = await db.drivers.update_one(
        {"_id": ObjectId(driver_id)},
        {"$set": driver_data.dict()}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    driver = await db.drivers.find_one({"_id": ObjectId(driver_id)})
    driver["id"] = str(driver["_id"])
    return Driver(**driver)

@api_router.delete("/drivers/{driver_id}")
async def delete_driver(driver_id: str, current_user: User = Depends(get_current_user)):
    result = await db.drivers.delete_one({"_id": ObjectId(driver_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Driver not found")
    return {"message": "Driver deleted successfully"}


# ===== TOUR ROUTES =====

@api_router.post("/tours", response_model=Tour)
async def create_tour(tour_data: TourCreate, current_user: User = Depends(get_current_user)):
    tour_dict = tour_data.dict()
    tour_dict["tour_number"] = await get_next_tour_number()
    tour_dict["status"] = "running"
    tour_dict["created_at"] = datetime.utcnow()
    
    # Calculate total rent
    if tour_dict["full_rent"] > 0:
        tour_dict["total_rent"] = tour_dict["full_rent"]
    else:
        tour_dict["total_rent"] = tour_dict["quantity"] * tour_dict["rate"]
    
    # Get related entity names
    party = await db.parties.find_one({"_id": ObjectId(tour_dict["party_id"])})
    vehicle = await db.vehicles.find_one({"_id": ObjectId(tour_dict["vehicle_id"])})
    driver = await db.drivers.find_one({"_id": ObjectId(tour_dict["driver_id"])})
    
    if party:
        tour_dict["party_name"] = party.get("name")
    if vehicle:
        tour_dict["vehicle_number"] = vehicle.get("vehicle_number")
    if driver:
        tour_dict["driver_name"] = driver.get("name")
    
    result = await db.tours.insert_one(tour_dict)
    tour_dict["id"] = str(result.inserted_id)
    
    # Create ledger entry for party (debit)
    await db.ledgers.insert_one({
        "entity_type": "party",
        "entity_id": tour_dict["party_id"],
        "entity_name": tour_dict.get("party_name"),
        "transaction_type": "tour",
        "debit": tour_dict["total_rent"],
        "credit": 0.0,
        "balance": tour_dict["total_rent"],
        "tour_id": tour_dict["id"],
        "date": tour_dict["date"],
        "remarks": f"Tour {tour_dict['tour_number']}",
        "created_at": datetime.utcnow()
    })
    
    return Tour(**tour_dict)

@api_router.get("/tours", response_model=List[Tour])
async def get_tours(status: Optional[str] = None, current_user: User = Depends(get_current_user)):
    query = {}
    if status:
        query["status"] = status
    
    tours = await db.tours.find(query).sort("created_at", -1).to_list(10000)
    for tour in tours:
        tour["id"] = str(tour["_id"])
    return [Tour(**tour) for tour in tours]

@api_router.get("/tours/{tour_id}", response_model=Tour)
async def get_tour(tour_id: str, current_user: User = Depends(get_current_user)):
    tour = await db.tours.find_one({"_id": ObjectId(tour_id)})
    if not tour:
        raise HTTPException(status_code=404, detail="Tour not found")
    tour["id"] = str(tour["_id"])
    return Tour(**tour)

@api_router.put("/tours/{tour_id}/close")
async def close_tour(tour_id: str, current_user: User = Depends(get_current_user)):
    tour = await db.tours.find_one({"_id": ObjectId(tour_id)})
    if not tour:
        raise HTTPException(status_code=404, detail="Tour not found")
    
    # Get all expenses for this tour
    expenses = await db.expenses.find({"tour_id": tour_id}).to_list(10000)
    total_expenses = sum(exp.get("amount", 0) for exp in expenses)
    
    total_rent = tour.get("total_rent", 0)
    profit_loss = total_rent - total_expenses
    
    # Update tour status
    await db.tours.update_one(
        {"_id": ObjectId(tour_id)},
        {"$set": {"status": "completed"}}
    )
    
    return {
        "tour_number": tour.get("tour_number"),
        "total_rent": total_rent,
        "total_expenses": total_expenses,
        "profit": profit_loss if profit_loss > 0 else 0,
        "loss": abs(profit_loss) if profit_loss < 0 else 0
    }


# ===== EXPENSE ROUTES =====

@api_router.post("/expenses", response_model=Expense)
async def create_expense(expense_data: ExpenseCreate, current_user: User = Depends(get_current_user)):
    expense_dict = expense_data.dict()
    expense_dict["created_at"] = datetime.utcnow()
    result = await db.expenses.insert_one(expense_dict)
    expense_dict["id"] = str(result.inserted_id)
    
    # Create ledger entry for cash (credit)
    await db.ledgers.insert_one({
        "entity_type": "cash",
        "entity_id": "cash",
        "entity_name": "Cash",
        "transaction_type": "expense",
        "debit": 0.0,
        "credit": expense_dict["amount"],
        "balance": -expense_dict["amount"],
        "tour_id": expense_dict["tour_id"],
        "date": datetime.utcnow(),
        "remarks": f"{expense_dict['expense_head']} - {expense_dict['remarks']}",
        "created_at": datetime.utcnow()
    })
    
    return Expense(**expense_dict)

@api_router.get("/expenses", response_model=List[Expense])
async def get_expenses(tour_id: Optional[str] = None, current_user: User = Depends(get_current_user)):
    query = {}
    if tour_id:
        query["tour_id"] = tour_id
    
    expenses = await db.expenses.find(query).sort("created_at", -1).to_list(10000)
    for expense in expenses:
        expense["id"] = str(expense["_id"])
    return [Expense(**expense) for expense in expenses]


# ===== LEDGER ROUTES =====

@api_router.get("/ledgers", response_model=List[Ledger])
async def get_ledgers(
    entity_type: Optional[str] = None,
    entity_id: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    query = {}
    if entity_type:
        query["entity_type"] = entity_type
    if entity_id:
        query["entity_id"] = entity_id
    
    ledgers = await db.ledgers.find(query).sort("created_at", -1).to_list(10000)
    for ledger in ledgers:
        ledger["id"] = str(ledger["_id"])
    return [Ledger(**ledger) for ledger in ledgers]


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asc)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
