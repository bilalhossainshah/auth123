from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = 'users'
    id = Column(Integer,primary_key=True,index=True)
    username = Column(String,unique=True,index=True)
    hashed_password = Column(String)
    passwords = relationship('Password', back_populates="user")

class Password(Base):
    __tablename__ = 'passwords'
    id = Column(Integer,primary_key=True,index=True)
    name = Column(String,nullable=False)
    password_value = Column(String,nullable=False)
    owner_id = Column(Integer,ForeignKey('users.id'))

    user = relationship('User',back_populates='passwords')
