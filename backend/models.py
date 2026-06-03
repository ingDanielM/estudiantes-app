from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    is_active = Column(Boolean, default=True)
    otp_code = Column(String, nullable=True)
    otp_created_at = Column(DateTime, nullable=True)

    # Relaciones
    inventory = relationship("UserIngredient", back_populates="user", cascade="all, delete-orphan")
    recipes = relationship("Recipe", back_populates="user", cascade="all, delete-orphan")


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    grade = Column(Float, nullable=False)


class Ingredient(Base):
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)

    # Relación inversa con el inventario de usuarios
    user_associations = relationship("UserIngredient", back_populates="ingredient", cascade="all, delete-orphan")


class UserIngredient(Base):
    __tablename__ = "user_ingredients"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    ingredient_id = Column(Integer, ForeignKey("ingredients.id"), nullable=False)
    quantity = Column(String, nullable=True)  # Ejemplo: "500g", "3 unidades", "Al gusto"

    # Relaciones de mapeo
    user = relationship("User", back_populates="inventory")
    ingredient = relationship("Ingredient", back_populates="user_associations")


class Recipe(Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Campos obligatorios requeridos por el profesor para el JSON
    nombre_plato = Column(String, nullable=False)
    ingredientes = Column(String, nullable=False)  # Se guardará como texto plano serializado o JSON plano
    pasos = Column(String, nullable=False)         # Se guardará como texto plano serializado
    tiempo_estimado = Column(String, nullable=False)
    nivel_dificultad = Column(String, nullable=False)
    
    # Control e historial del usuario
    rating = Column(Integer, nullable=True)  # Calificación de 1 a 5 estrellas
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relación
    user = relationship("User", back_populates="recipes")