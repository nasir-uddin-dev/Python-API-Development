from typing import Optional, List
from fastapi import FastAPI, Response, status, HTTPException, Depends
from fastapi import Body
from pydantic import BaseModel
from random import randrange
import psycopg2
from psycopg2.extras import RealDictCursor
import time
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from . import models, schema, utils
from .database import engine, get_db
from .routers import post , user, auth



models.Base.metadata.create_all(bind=engine)


app = FastAPI()



while True:

    try:
        conn = psycopg2.connect(host='localhost', database='fastapi',
             user='postgres', password='#Nasir9325', cursor_factory=RealDictCursor)
        cursor = conn.cursor()
        print('Database connection was successfully!')
        break

    except Exception as error:
        print('Connecting to database as failed')
        print('Error', error)
        time.sleep(2)



my_posts = [{'title': 'title of post 1', 'content': 'content of post 1', 'id': 1}, {'title': 'favorite foods', 'content': 'I like pizza', 'id': 2}]

def find_post(id):
    for p in my_posts:
        if p['id'] == id:
            return p
    return None

def find_index_post(id):
    for i, p in enumerate(my_posts):
        if p['id'] == id:
            return i
    return None


app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)


@app.get('/')
async def root():
    return {'message': 'Hello World'}

@app.get("/sqlalchemy")
def test_posts(db: Session = Depends(get_db)):
    posts =  db.query(models.Post).all()
    return {"status": posts}



