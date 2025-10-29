from fastapi import Query,APIRouter,Depends,HTTPException,status
from fastapi import FastAPI
from database import SessionLocal, engine
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer
from models import Base
from models import User
from models import Password
from encryption import encrypt_password
from utils import get_password_hash
from utils import verify_password
from passlib.context import CryptContext
from jose import JWTError,jwt
from fastapi.security import OAuth2PasswordRequestForm
from datetime import datetime,timedelta, timezone
import random
import string

Base.metadata.create_all(bind=engine)

router = APIRouter()

secret_key = "2f7a0c2c66b2ac4f8a9d7e329f2a53e7e2b889b9e6c9f3d1bce7b1a5a4a9f1f0"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def verify_password(plain_password,hashed_password):
    return pwd_context.verify(plain_password,hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data:dict,expires_delta:timedelta |None = None):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc)+ (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp":expire})
    return jwt.encode(to_encode,secret_key,algorithm=ALGORITHM)

                                 
@router.post("/register")
def register(username: str,password: str,db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username ALready exists")
    

    hashed_pw = get_password_hash(password)
    new_user = User(username = username, hashed_password = hashed_pw)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message":'User Added Successfully'}



@router.post("/login")
def login(fromdata:OAuth2PasswordRequestForm = Depends() ,db:Session = Depends(get_db)):
    user = db.query(User).filter(User.username == fromdata.username ).first()
    if not user or not verify_password(fromdata.password,user.hashed_password):
        raise HTTPException(status_code=401,detail="Invalid Credentials")
    
    access_token = create_access_token(data={"sub":user.username})
    return {"access_token": access_token,'token_type': 'bearer'}


def generate_password(length = 12,include_digits = True , include_symbols = True):
    letters = string.ascii_letters
    digits = string.digits if include_digits else ""
    symbols = string.punctuation if include_symbols else ""
    all_chars = letters + digits + symbols

    password = ''.join(random.choice(all_chars) for _ in range(length))
    return password

@router.get('/Wellcome')
def read_root():
    return{'message':'Wellcome to Password Generator Api'}


@router.get('/generate')

def generate(
    length :int = Query(12,ge=4,le=50),
    include_digits:bool = True,
    include_symbols:bool = True,
    count:int = Query(1,ge=1,le=10)  
    ):

    passwords = [
        generate_password(length,include_digits,include_symbols)
        for _ in range(count)
    ]

    return{'passwords':passwords}

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
def get_current_user(token: str = Depends(oauth2_scheme),db:Session = Depends(get_db)):
    try:
        payload = jwt.decode(token ,secret_key,algorithms=[ALGORITHM])
        username:str = payload.get('sub')
        if username is None:
            raise HTTPException(status_code=401,detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401,detail="Invalid Token")
    

    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise HTTPException(status_code=401,detail="Invalid Token")
    return user

@router.post("/save-pasword")
def save_password(
    name: str,
    password_value: str,
    current_user: User = Depends(get_current_user),
    db:Session = Depends(get_db)
):
    encrypted_pw = encrypt_password(password_value)
    new_password = Password(name = name, password_value = encrypted_pw, owner_id = current_user.id)
    db.add(new_password)
    db.commit()
    db.refresh(new_password)
    return {'message':f"Password for {name} saved successfully"}
@router.get("/get-password")
def get_my_password(

    current_user: User = Depends(get_current_user),
    db:Session = Depends(get_db)

):
    passwords = db.query(Password).filter(Password.owner_id == current_user.id).all()
    decrypted_passwords = [
        {'name': p.name, 'password': decrypted_passwords(p.password_value)} for p in passwords
    ]
    return decrypted_passwords


