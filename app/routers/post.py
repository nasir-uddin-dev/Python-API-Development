# -------------------- CRUD Operation ------------------------------
from typing import List
from fastapi import FastAPI, Response, status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session
from .. import models, schema, oauth2
from ..database import engine, get_db

router = APIRouter(tags=["Posts"])

@router.get('/posts', response_model=List[schema.Post])
async def get_posts(db: Session = Depends(get_db)):
    #cursor.execute("""SELECT * FROM posts""")
    #posts = cursor.fetchall()
    posts = db.query(models.Post).all()
    print(posts)
    return posts


@router.post('/posts', status_code=status.HTTP_201_CREATED, response_model=schema.Post)
async def create_posts(post: schema.PostCreate, db: Session = Depends(get_db), get_current_user: int =  Depends(oauth2.get_current_user)):
    #cursor.execute("""INSERT INTO posts (title, content, published) VALUES (%s, %s, %s) RETURNING * """, (post.title, post.content, post.published))
    #new_post = cursor.fetchone()
    #conn.commit()
    new_post = models.Post(**post.model_dump())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post

#@app.get('/posts/latest')
#async def get_latest_post():
#    post =  my_posts[len(my_posts) - 1]
#    return {'detail': post}

@router.get('/posts/{id}', response_model=schema.Post)
async def get_post(id: int, db: Session = Depends(get_db)):
    #cursor.execute("""SELECT * from posts WHERE id = %s""", (str(id)))
    #post = cursor.fetchone()
    post = db.query(models.Post).filter(models.Post.id == id).first()
    print(post)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f'Post id {id} not found')
        
    return post

@router.delete('/posts/{id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_db)):
    # deleting post
    # find the index in the array that has required id
    # my_posts.pop(index)
    #cursor.execute("""DELETE FROM posts WHERE id = %s RETURNING * """, (str(id)))
    #deleted_post = cursor.fetchone()

    post_query = db.query(models.Post).filter(models.Post.id == id)
    
    if post_query.first == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f'post with id: {id} does not exist')

    post_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/posts/{id}", response_model=schema.Post)
def update_post(id: int, post_update: schema.PostCreate, db: Session = Depends(get_db)):
    #cursor.execute("""UPDATE posts SET title = %s, content = %s, published = %s WHERE id = %s RETURNING *""", (post.title,post.content,post.published, str(id)))
    #updated_post = cursor.fetchone()
    #conn.commit()
    post_update_query =   db.query(models.Post).filter(models.Post.id == id)
    post = post_update_query.first
    if post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id: {id} does not exist")
    post_update_query.update(post_update.model_dump(), synchronize_session=False)
    db.commit()
    return post_update_query.first()

