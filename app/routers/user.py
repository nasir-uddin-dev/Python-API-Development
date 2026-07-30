# ------------------------ User API --------------------------------------
from fastapi import FastAPI, Response, status, HTTPException, Depends, APIRouter
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .. import models, schema, utils
from ..database import get_db


router = APIRouter(tags=["Users"])

@router.post("/users", status_code=status.HTTP_201_CREATED, response_model=schema.UserOut)
def create_user(user: schema.UserCreate, db: Session = Depends(get_db)):

    # hash the password - user.password

    hashed_password =  utils.hash(user.password)
    user.password = hashed_password
    try:
        new_user = models.User(**user.model_dump())
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    except IntegrityError as e:
        db.rollback()
        error_message = str(e.orig if getattr(e, "orig", None) else e)
        if "users_email_key" in error_message:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )
        raise


@router.get("/users/{id}", response_model=schema.UserOut)
def get_user(id: int, db: Session = Depends(get_db),):
   user = db.query(models.User).filter(models.User.id == id).first()

   if not user:
       raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"User with id: {id} does not exist")
   
   return user