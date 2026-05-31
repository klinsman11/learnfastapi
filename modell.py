from pydantic import BaseModel

class kitten(BaseModel):
    name : str
    age : float