from fastapi import Depends, FastAPI, HTTPException, Response, status
from sqlalchemy.orm import Session
import models
import schema
from database import SessionLocal, engine
from auth import hash_password, verify_password, create_token

schema.Base.metadata.create_all(bind=engine)

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db 
    finally:
        db.close()


@app.get("/", response_model=list[models.NoteRead])
def read_notes(db: Session = Depends(get_db)):
    return db.query(schema.Note).all()


@app.get("/notes/{note_id}", response_model=models.NoteRead)
def spe_notes(note_id: int, db: Session = Depends(get_db)):
    note = db.query(schema.Note).filter(schema.Note.id == note_id).first()
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return note


@app.post("/notes", response_model=models.NoteRead, status_code=status.HTTP_201_CREATED)
def create_note(note: models.NoteCreate, db: Session = Depends(get_db)):
    new_note = schema.Note(title=note.title, content=note.content)
    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    return new_note


@app.put("/notes/{note_id}", response_model=models.NoteRead)
def update_note(note_id: int, note: models.NoteCreate, db: Session = Depends(get_db)):
    stored_note = db.query(schema.Note).filter(schema.Note.id == note_id).first()
    if stored_note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    stored_note.title = note.title
    stored_note.content = note.content
    db.commit()
    db.refresh(stored_note)
    return stored_note


@app.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_note(note_id: int, db: Session = Depends(get_db)):
    note = db.query(schema.Note).filter(schema.Note.id == note_id).first()
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    db.delete(note)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


#registration
@app.post("/register")
def register(Username: str, Password: str, db = Depends(get_db)):
    hashed_password = hash_password(Password)
    user = schema.User(username=Username, hashed_password=hashed_password)
    db.add(user)
    db.commit()
    return {"message": "User created"}

#login
@app.post("/login")
def login(Username: str, Password: str, db = Depends(get_db)):
    user = db.query(schema.User).filter(schema.User.username == Username).first()
    if not user or not verify_password(Password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}


#@app.get("/") 
#def read_root():
 #   return{"message": "hello world"}

#@app.post("/items/")
#def create_item(name: str, price: float):
 #   return {"name": name, "price": price}

#@app.put("/items/{item_id}")
#def update_item(item_id: int, name: str, price: float):
 #   return {"item_id": item_id, "name": name, "price": price}

#@app.delete("/items/{item_id}")
#def delete_item(item_id: int):
 #   return {"message": f"item {item_id} has been deleted succesfully"}



#@app.post("/notesrrr/")
#def update_Notes(note: Note):
 #   return {"received": note}

#@app.post("/kittenxx/")
#def add_kitten(add: kitten):
 #   return{f"kitten addes succesfully"}


#@app.get("/user/{user_id}")
#def read_user(user_id: int):
    #return {"user": user_id}


#@app.get("/users/")
#def read_user(user_id: int, name: str=None):
 #   return {"user_id": user_id, "name": name}

    
#@app.get("/users/{user_id}/details")
#def read_user_details(user_id: int,inc_email:bool=False):
 #   if inc_email:
  #      return {"user_id":user_id,"include mail?":"Email included"}
   # else:
    #    return {"user_id":user_id,"include mail?":"Email not included"}
