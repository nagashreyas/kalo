import os
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, Text, Boolean, Date, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from datetime import datetime
import streamlit as st

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///healthcoach.db")

engine = create_engine(
    DATABASE_URL,
    poolclass=NullPool,
    connect_args={"connect_timeout": 10} if "postgresql" in DATABASE_URL else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class UserProfile(Base):
    __tablename__ = "user_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    password = Column(String, nullable=True)
    age = Column(Integer)
    gender = Column(String)
    height = Column(Float)
    current_weight = Column(Float)
    goal = Column(String)
    activity_level = Column(String)
    diet_preference = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ProgressEntry(Base):
    __tablename__ = "progress_entries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_name = Column(String, index=True)
    date = Column(DateTime, default=datetime.utcnow)
    weight = Column(Float)
    bmi = Column(Float)
    chest = Column(Float, nullable=True)
    waist = Column(Float, nullable=True)
    hips = Column(Float, nullable=True)
    thighs = Column(Float, nullable=True)
    arms = Column(Float, nullable=True)
    body_fat_percentage = Column(Float, nullable=True)
    muscle_mass = Column(Float, nullable=True)
    resting_heart_rate = Column(Integer, nullable=True)
    workout_duration_minutes = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)

class MealPlan(Base):
    __tablename__ = "meal_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    user_name = Column(String, index=True)
    week_start_date = Column(DateTime)
    goal = Column(String)
    daily_calories = Column(Integer)
    meal_data = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

class FoodItem(Base):
    __tablename__ = "food_items"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    calories = Column(Integer)
    protein = Column(Float)
    carbs = Column(Float)
    fats = Column(Float)
    serving_size = Column(String)

class DailyStreak(Base):
    __tablename__ = "daily_streaks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_name = Column(String, index=True)
    date = Column(Date, index=True)
    workout_completed = Column(Boolean, default=False)
    progress_logged = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

def init_db():
    """Initialize the database tables"""
    try:
        Base.metadata.create_all(bind=engine)
        migrate_add_email_column()
    except Exception as e:
        print(f"Database initialization error: {e}")
        pass

def migrate_add_email_column():
    """Add email and password columns to user_profiles table if they don't exist"""
    try:
        db = SessionLocal()
        if "sqlite" in DATABASE_URL.lower():
            result = db.execute(text("PRAGMA table_info(user_profiles)"))
            columns = [row[1] for row in result.fetchall()]
            if "email" not in columns:
                db.execute(text("ALTER TABLE user_profiles ADD COLUMN email VARCHAR"))
                db.commit()
                print("Added email column to user_profiles table")
            if "password" not in columns:
                db.execute(text("ALTER TABLE user_profiles ADD COLUMN password VARCHAR"))
                db.commit()
                print("Added password column to user_profiles table")
            if "diet_preference" not in columns:
                db.execute(text("ALTER TABLE user_profiles ADD COLUMN diet_preference VARCHAR"))
                db.commit()
                print("Added diet_preference column to user_profiles table")
        elif "postgresql" in DATABASE_URL.lower():
            result = db.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='user_profiles' AND column_name='email'
            """))
            if not result.fetchone():
                db.execute(text("ALTER TABLE user_profiles ADD COLUMN email VARCHAR UNIQUE"))
                db.commit()
                print("Added email column to user_profiles table")
            
            result = db.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='user_profiles' AND column_name='password'
            """))
            if not result.fetchone():
                db.execute(text("ALTER TABLE user_profiles ADD COLUMN password VARCHAR"))
                db.commit()
                print("Added password column to user_profiles table")
            
            result = db.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='user_profiles' AND column_name='diet_preference'
            """))
            if not result.fetchone():
                db.execute(text("ALTER TABLE user_profiles ADD COLUMN diet_preference VARCHAR"))
                db.commit()
                print("Added diet_preference column to user_profiles table")
        db.close()
    except Exception as e:
        print(f"Migration error (may be expected if column already exists): {e}")
        pass

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        return db
    finally:
        pass

@st.cache_resource
def get_cached_engine():
    """Cache database engine for Streamlit"""
    return engine

def seed_food_database():
    """Seed the database with common food items"""
    db = SessionLocal()
    try:
        existing_count = db.query(FoodItem).count()
        if existing_count > 0:
            return
        
        common_foods = [
            {"name": "Chicken Breast (100g)", "calories": 165, "protein": 31, "carbs": 0, "fats": 3.6, "serving_size": "100g"},
            {"name": "Brown Rice (1 cup cooked)", "calories": 216, "protein": 5, "carbs": 45, "fats": 1.8, "serving_size": "1 cup"},
            {"name": "Broccoli (1 cup)", "calories": 55, "protein": 4, "carbs": 11, "fats": 0.6, "serving_size": "1 cup"},
            {"name": "Salmon (100g)", "calories": 208, "protein": 20, "carbs": 0, "fats": 13, "serving_size": "100g"},
            {"name": "Eggs (1 large)", "calories": 72, "protein": 6, "carbs": 0.6, "fats": 5, "serving_size": "1 egg"},
            {"name": "Oatmeal (1 cup cooked)", "calories": 166, "protein": 6, "carbs": 28, "fats": 3.6, "serving_size": "1 cup"},
            {"name": "Banana (1 medium)", "calories": 105, "protein": 1.3, "carbs": 27, "fats": 0.4, "serving_size": "1 medium"},
            {"name": "Greek Yogurt (1 cup)", "calories": 100, "protein": 17, "carbs": 6, "fats": 0.7, "serving_size": "1 cup"},
            {"name": "Almonds (1 oz)", "calories": 164, "protein": 6, "carbs": 6, "fats": 14, "serving_size": "1 oz"},
            {"name": "Sweet Potato (1 medium)", "calories": 103, "protein": 2.3, "carbs": 24, "fats": 0.2, "serving_size": "1 medium"},
            {"name": "Avocado (1/2 fruit)", "calories": 120, "protein": 1.5, "carbs": 6, "fats": 11, "serving_size": "1/2 fruit"},
            {"name": "Quinoa (1 cup cooked)", "calories": 222, "protein": 8, "carbs": 39, "fats": 3.6, "serving_size": "1 cup"},
            {"name": "Spinach (1 cup raw)", "calories": 7, "protein": 0.9, "carbs": 1.1, "fats": 0.1, "serving_size": "1 cup"},
            {"name": "Apple (1 medium)", "calories": 95, "protein": 0.5, "carbs": 25, "fats": 0.3, "serving_size": "1 medium"},
            {"name": "Whole Wheat Bread (1 slice)", "calories": 81, "protein": 4, "carbs": 14, "fats": 1.1, "serving_size": "1 slice"},
            {"name": "Tuna (100g)", "calories": 132, "protein": 28, "carbs": 0, "fats": 1.3, "serving_size": "100g"},
            {"name": "Cottage Cheese (1 cup)", "calories": 163, "protein": 28, "carbs": 6, "fats": 2.3, "serving_size": "1 cup"},
            {"name": "Peanut Butter (2 tbsp)", "calories": 188, "protein": 8, "carbs": 7, "fats": 16, "serving_size": "2 tbsp"},
            {"name": "Milk (1 cup)", "calories": 149, "protein": 8, "carbs": 12, "fats": 8, "serving_size": "1 cup"},
            {"name": "Turkey Breast (100g)", "calories": 135, "protein": 30, "carbs": 0, "fats": 0.7, "serving_size": "100g"},
            {"name": "Blueberries (1 cup)", "calories": 84, "protein": 1.1, "carbs": 21, "fats": 0.5, "serving_size": "1 cup"},
            {"name": "Beef (lean, 100g)", "calories": 250, "protein": 26, "carbs": 0, "fats": 15, "serving_size": "100g"},
            {"name": "Olive Oil (1 tbsp)", "calories": 119, "protein": 0, "carbs": 0, "fats": 13.5, "serving_size": "1 tbsp"},
            {"name": "Pasta (1 cup cooked)", "calories": 220, "protein": 8, "carbs": 43, "fats": 1.3, "serving_size": "1 cup"},
            {"name": "Lentils (1 cup cooked)", "calories": 230, "protein": 18, "carbs": 40, "fats": 0.8, "serving_size": "1 cup"},
            
            {"name": "White Rice (1 cup cooked)", "calories": 205, "protein": 4.3, "carbs": 45, "fats": 0.4, "serving_size": "1 cup"},
            {"name": "Basmati Rice (1 cup cooked)", "calories": 191, "protein": 4, "carbs": 41, "fats": 0.5, "serving_size": "1 cup"},
            {"name": "Roti/Chapati (1 piece)", "calories": 71, "protein": 3, "carbs": 15, "fats": 0.4, "serving_size": "1 piece"},
            {"name": "Paratha (1 piece)", "calories": 126, "protein": 3, "carbs": 18, "fats": 5, "serving_size": "1 piece"},
            {"name": "Naan (1 piece)", "calories": 262, "protein": 9, "carbs": 45, "fats": 5, "serving_size": "1 piece"},
            {"name": "Poha (1 cup)", "calories": 180, "protein": 3, "carbs": 35, "fats": 3, "serving_size": "1 cup"},
            {"name": "Upma (1 cup)", "calories": 200, "protein": 5, "carbs": 35, "fats": 4, "serving_size": "1 cup"},
            {"name": "Idli (1 piece)", "calories": 39, "protein": 2, "carbs": 8, "fats": 0.2, "serving_size": "1 piece"},
            {"name": "Dosa (1 piece)", "calories": 133, "protein": 4, "carbs": 22, "fats": 3, "serving_size": "1 piece"},
            {"name": "Paneer (100g)", "calories": 265, "protein": 18, "carbs": 3.5, "fats": 20, "serving_size": "100g"},
            {"name": "Tofu (100g)", "calories": 76, "protein": 8, "carbs": 1.9, "fats": 4.8, "serving_size": "100g"},
            {"name": "Moong Dal (1 cup cooked)", "calories": 212, "protein": 14, "carbs": 39, "fats": 0.8, "serving_size": "1 cup"},
            {"name": "Toor Dal (1 cup cooked)", "calories": 203, "protein": 11, "carbs": 37, "fats": 0.7, "serving_size": "1 cup"},
            {"name": "Chana Dal (1 cup cooked)", "calories": 269, "protein": 15, "carbs": 45, "fats": 4, "serving_size": "1 cup"},
            {"name": "Urad Dal (1 cup cooked)", "calories": 229, "protein": 18, "carbs": 38, "fats": 1, "serving_size": "1 cup"},
            {"name": "Masoor Dal (1 cup cooked)", "calories": 230, "protein": 18, "carbs": 40, "fats": 0.8, "serving_size": "1 cup"},
            {"name": "Rajma (1 cup cooked)", "calories": 225, "protein": 15, "carbs": 40, "fats": 0.9, "serving_size": "1 cup"},
            {"name": "Chole/Chickpeas (1 cup cooked)", "calories": 269, "protein": 15, "carbs": 45, "fats": 4, "serving_size": "1 cup"},
            {"name": "Black Chana (1 cup cooked)", "calories": 210, "protein": 11, "carbs": 35, "fats": 3, "serving_size": "1 cup"},
            {"name": "Soya Chunks (100g)", "calories": 345, "protein": 52, "carbs": 33, "fats": 0.5, "serving_size": "100g"},
            {"name": "Curd/Dahi (1 cup)", "calories": 98, "protein": 11, "carbs": 7, "fats": 4, "serving_size": "1 cup"},
            {"name": "Buttermilk (1 cup)", "calories": 40, "protein": 2, "carbs": 5, "fats": 1, "serving_size": "1 cup"},
            {"name": "Khichdi (1 cup)", "calories": 180, "protein": 6, "carbs": 35, "fats": 2, "serving_size": "1 cup"},
            {"name": "Pulao (1 cup)", "calories": 250, "protein": 5, "carbs": 45, "fats": 6, "serving_size": "1 cup"},
            
            {"name": "Tomato (1 medium)", "calories": 22, "protein": 1, "carbs": 5, "fats": 0.2, "serving_size": "1 medium"},
            {"name": "Cucumber (1 cup sliced)", "calories": 16, "protein": 0.7, "carbs": 3.6, "fats": 0.1, "serving_size": "1 cup"},
            {"name": "Onion (1 medium)", "calories": 44, "protein": 1.2, "carbs": 10, "fats": 0.1, "serving_size": "1 medium"},
            {"name": "Potato (1 medium)", "calories": 163, "protein": 4, "carbs": 37, "fats": 0.2, "serving_size": "1 medium"},
            {"name": "Carrot (1 medium)", "calories": 25, "protein": 0.6, "carbs": 6, "fats": 0.1, "serving_size": "1 medium"},
            {"name": "Beetroot (1 cup)", "calories": 58, "protein": 2.2, "carbs": 13, "fats": 0.2, "serving_size": "1 cup"},
            {"name": "Cauliflower (1 cup)", "calories": 25, "protein": 2, "carbs": 5, "fats": 0.3, "serving_size": "1 cup"},
            {"name": "Cabbage (1 cup)", "calories": 22, "protein": 1, "carbs": 5, "fats": 0.1, "serving_size": "1 cup"},
            {"name": "Bell Pepper (1 medium)", "calories": 30, "protein": 1, "carbs": 7, "fats": 0.3, "serving_size": "1 medium"},
            {"name": "Eggplant (1 cup)", "calories": 35, "protein": 0.8, "carbs": 9, "fats": 0.2, "serving_size": "1 cup"},
            {"name": "Okra/Bhindi (1 cup)", "calories": 33, "protein": 2, "carbs": 7, "fats": 0.2, "serving_size": "1 cup"},
            {"name": "Bottle Gourd/Lauki (1 cup)", "calories": 14, "protein": 0.6, "carbs": 3, "fats": 0, "serving_size": "1 cup"},
            {"name": "Ridge Gourd (1 cup)", "calories": 20, "protein": 1.2, "carbs": 4, "fats": 0.2, "serving_size": "1 cup"},
            {"name": "Bitter Gourd/Karela (1 cup)", "calories": 17, "protein": 1, "carbs": 3.7, "fats": 0.2, "serving_size": "1 cup"},
            {"name": "Pumpkin (1 cup)", "calories": 30, "protein": 1, "carbs": 7.5, "fats": 0.1, "serving_size": "1 cup"},
            {"name": "Green Beans (1 cup)", "calories": 44, "protein": 2, "carbs": 10, "fats": 0.4, "serving_size": "1 cup"},
            {"name": "Peas (1 cup)", "calories": 117, "protein": 7.9, "carbs": 21, "fats": 0.6, "serving_size": "1 cup"},
            {"name": "Corn (1 cup)", "calories": 177, "protein": 5.4, "carbs": 41, "fats": 2.1, "serving_size": "1 cup"},
            {"name": "Mushroom (1 cup)", "calories": 15, "protein": 2.2, "carbs": 2.3, "fats": 0.2, "serving_size": "1 cup"},
            
            {"name": "Mango (1 medium)", "calories": 202, "protein": 2.8, "carbs": 50, "fats": 1.3, "serving_size": "1 medium"},
            {"name": "Orange (1 medium)", "calories": 62, "protein": 1.2, "carbs": 15, "fats": 0.2, "serving_size": "1 medium"},
            {"name": "Grapes (1 cup)", "calories": 104, "protein": 1.1, "carbs": 27, "fats": 0.2, "serving_size": "1 cup"},
            {"name": "Papaya (1 cup)", "calories": 55, "protein": 0.9, "carbs": 14, "fats": 0.2, "serving_size": "1 cup"},
            {"name": "Watermelon (1 cup)", "calories": 46, "protein": 0.9, "carbs": 11.5, "fats": 0.2, "serving_size": "1 cup"},
            {"name": "Pomegranate (1 cup seeds)", "calories": 144, "protein": 2.9, "carbs": 32, "fats": 2, "serving_size": "1 cup"},
            {"name": "Guava (1 medium)", "calories": 37, "protein": 1.4, "carbs": 8, "fats": 0.5, "serving_size": "1 medium"},
            {"name": "Strawberries (1 cup)", "calories": 49, "protein": 1, "carbs": 12, "fats": 0.5, "serving_size": "1 cup"},
            {"name": "Pineapple (1 cup)", "calories": 82, "protein": 0.9, "carbs": 22, "fats": 0.2, "serving_size": "1 cup"},
            {"name": "Kiwi (1 medium)", "calories": 42, "protein": 0.8, "carbs": 10, "fats": 0.4, "serving_size": "1 medium"},
            
            {"name": "Fish (100g)", "calories": 206, "protein": 22, "carbs": 0, "fats": 12, "serving_size": "100g"},
            {"name": "Prawns (100g)", "calories": 99, "protein": 24, "carbs": 0.2, "fats": 0.3, "serving_size": "100g"},
            {"name": "Mutton (100g)", "calories": 294, "protein": 25, "carbs": 0, "fats": 21, "serving_size": "100g"},
            {"name": "Chicken Thigh (100g)", "calories": 209, "protein": 26, "carbs": 0, "fats": 11, "serving_size": "100g"},
            
            {"name": "Walnuts (1 oz)", "calories": 185, "protein": 4.3, "carbs": 3.9, "fats": 18.5, "serving_size": "1 oz"},
            {"name": "Cashews (1 oz)", "calories": 157, "protein": 5.2, "carbs": 8.6, "fats": 12.4, "serving_size": "1 oz"},
            {"name": "Pistachios (1 oz)", "calories": 159, "protein": 5.7, "carbs": 7.7, "fats": 12.9, "serving_size": "1 oz"},
            {"name": "Peanuts (1 oz)", "calories": 161, "protein": 7.3, "carbs": 4.6, "fats": 14, "serving_size": "1 oz"},
            {"name": "Flaxseeds (1 tbsp)", "calories": 37, "protein": 1.3, "carbs": 2, "fats": 3, "serving_size": "1 tbsp"},
            {"name": "Chia Seeds (1 tbsp)", "calories": 58, "protein": 2, "carbs": 5, "fats": 3.7, "serving_size": "1 tbsp"},
            {"name": "Pumpkin Seeds (1 oz)", "calories": 151, "protein": 7, "carbs": 5, "fats": 13, "serving_size": "1 oz"},
            {"name": "Sunflower Seeds (1 oz)", "calories": 165, "protein": 5.8, "carbs": 6.8, "fats": 14, "serving_size": "1 oz"},
            
            {"name": "Roasted Chana (1 cup)", "calories": 269, "protein": 15, "carbs": 45, "fats": 4, "serving_size": "1 cup"},
            {"name": "Makhana (1 cup)", "calories": 347, "protein": 9.7, "carbs": 77, "fats": 0.1, "serving_size": "1 cup"},
            {"name": "Sprouts (1 cup)", "calories": 31, "protein": 4, "carbs": 6, "fats": 0.4, "serving_size": "1 cup"},
            {"name": "Besan/Chickpea Flour (100g)", "calories": 387, "protein": 22, "carbs": 57, "fats": 6, "serving_size": "100g"},
            {"name": "Atta/Wheat Flour (100g)", "calories": 340, "protein": 11, "carbs": 72, "fats": 1.7, "serving_size": "100g"},
            {"name": "Ragi/Finger Millet (100g)", "calories": 336, "protein": 7.3, "carbs": 72, "fats": 1.3, "serving_size": "100g"},
            {"name": "Jowar/Sorghum (100g)", "calories": 329, "protein": 10.4, "carbs": 72, "fats": 1.9, "serving_size": "100g"},
            {"name": "Bajra/Pearl Millet (100g)", "calories": 361, "protein": 11.6, "carbs": 67, "fats": 5, "serving_size": "100g"},
            {"name": "Daliya/Broken Wheat (1 cup cooked)", "calories": 150, "protein": 5, "carbs": 33, "fats": 0.5, "serving_size": "1 cup"},
            
            {"name": "Ghee (1 tbsp)", "calories": 112, "protein": 0, "carbs": 0, "fats": 12.7, "serving_size": "1 tbsp"},
            {"name": "Coconut Oil (1 tbsp)", "calories": 117, "protein": 0, "carbs": 0, "fats": 13.6, "serving_size": "1 tbsp"},
            {"name": "Mustard Oil (1 tbsp)", "calories": 124, "protein": 0, "carbs": 0, "fats": 14, "serving_size": "1 tbsp"},
            {"name": "Coconut (1 oz)", "calories": 99, "protein": 0.9, "carbs": 4.3, "fats": 9.4, "serving_size": "1 oz"},
            
            {"name": "Protein Powder (1 scoop)", "calories": 120, "protein": 24, "carbs": 3, "fats": 1.5, "serving_size": "1 scoop"},
            {"name": "Whey Protein (1 scoop)", "calories": 110, "protein": 25, "carbs": 2, "fats": 1, "serving_size": "1 scoop"},
            {"name": "Honey (1 tbsp)", "calories": 64, "protein": 0.1, "carbs": 17, "fats": 0, "serving_size": "1 tbsp"},
            {"name": "Jaggery/Gur (1 tbsp)", "calories": 38, "protein": 0, "carbs": 10, "fats": 0, "serving_size": "1 tbsp"},
            
            {"name": "Dates (1 piece)", "calories": 20, "protein": 0.2, "carbs": 5, "fats": 0, "serving_size": "1 piece"},
            {"name": "Raisins (1 oz)", "calories": 85, "protein": 0.9, "carbs": 22, "fats": 0.1, "serving_size": "1 oz"},
            {"name": "Figs/Anjeer (1 piece)", "calories": 37, "protein": 0.5, "carbs": 10, "fats": 0.1, "serving_size": "1 piece"},
            {"name": "Prunes (1 piece)", "calories": 23, "protein": 0.2, "carbs": 6, "fats": 0, "serving_size": "1 piece"},
            
            {"name": "Green Tea (1 cup)", "calories": 2, "protein": 0, "carbs": 0, "fats": 0, "serving_size": "1 cup"},
            {"name": "Black Coffee (1 cup)", "calories": 2, "protein": 0.3, "carbs": 0, "fats": 0, "serving_size": "1 cup"},
            {"name": "Lassi (1 cup)", "calories": 150, "protein": 8, "carbs": 20, "fats": 4, "serving_size": "1 cup"},
            {"name": "Coconut Water (1 cup)", "calories": 46, "protein": 1.7, "carbs": 9, "fats": 0.5, "serving_size": "1 cup"},
            {"name": "Lemon Water (1 cup)", "calories": 6, "protein": 0.1, "carbs": 2, "fats": 0, "serving_size": "1 cup"},
            {"name": "Sugarcane Juice (1 cup)", "calories": 180, "protein": 0, "carbs": 45, "fats": 0, "serving_size": "1 cup"},
            
            {"name": "Aloo Paratha (1 piece)", "calories": 200, "protein": 4, "carbs": 30, "fats": 7, "serving_size": "1 piece"},
            {"name": "Paneer Paratha (1 piece)", "calories": 230, "protein": 8, "carbs": 28, "fats": 9, "serving_size": "1 piece"},
            {"name": "Methi Paratha (1 piece)", "calories": 140, "protein": 4, "carbs": 22, "fats": 4, "serving_size": "1 piece"},
            {"name": "Masala Dosa (1 piece)", "calories": 200, "protein": 5, "carbs": 35, "fats": 5, "serving_size": "1 piece"},
            {"name": "Rava Dosa (1 piece)", "calories": 170, "protein": 4, "carbs": 30, "fats": 4, "serving_size": "1 piece"},
            {"name": "Uttapam (1 piece)", "calories": 180, "protein": 6, "carbs": 32, "fats": 3, "serving_size": "1 piece"},
            {"name": "Vada (1 piece)", "calories": 150, "protein": 4, "carbs": 18, "fats": 7, "serving_size": "1 piece"},
            {"name": "Sambar (1 cup)", "calories": 120, "protein": 6, "carbs": 20, "fats": 2, "serving_size": "1 cup"},
            {"name": "Rasam (1 cup)", "calories": 50, "protein": 2, "carbs": 10, "fats": 1, "serving_size": "1 cup"},
            
            {"name": "Samosa (1 piece)", "calories": 252, "protein": 4, "carbs": 34, "fats": 11, "serving_size": "1 piece"},
            {"name": "Kachori (1 piece)", "calories": 180, "protein": 4, "carbs": 24, "fats": 8, "serving_size": "1 piece"},
            {"name": "Pakora (1 piece)", "calories": 80, "protein": 2, "carbs": 8, "fats": 5, "serving_size": "1 piece"},
            {"name": "Bhel Puri (1 cup)", "calories": 200, "protein": 4, "carbs": 35, "fats": 6, "serving_size": "1 cup"},
            {"name": "Pani Puri (1 piece)", "calories": 36, "protein": 1, "carbs": 6, "fats": 1, "serving_size": "1 piece"},
            {"name": "Dhokla (1 piece)", "calories": 120, "protein": 4, "carbs": 22, "fats": 2, "serving_size": "1 piece"},
            {"name": "Khandvi (1 piece)", "calories": 45, "protein": 2, "carbs": 6, "fats": 1.5, "serving_size": "1 piece"},
            
            {"name": "Paneer Tikka (100g)", "calories": 220, "protein": 15, "carbs": 8, "fats": 14, "serving_size": "100g"},
            {"name": "Tandoori Chicken (100g)", "calories": 150, "protein": 25, "carbs": 2, "fats": 4, "serving_size": "100g"},
            {"name": "Chicken Curry (1 cup)", "calories": 280, "protein": 22, "carbs": 12, "fats": 16, "serving_size": "1 cup"},
            {"name": "Butter Chicken (1 cup)", "calories": 350, "protein": 20, "carbs": 10, "fats": 25, "serving_size": "1 cup"},
            {"name": "Palak Paneer (1 cup)", "calories": 270, "protein": 12, "carbs": 15, "fats": 18, "serving_size": "1 cup"},
            {"name": "Dal Makhani (1 cup)", "calories": 250, "protein": 10, "carbs": 30, "fats": 10, "serving_size": "1 cup"},
            {"name": "Aloo Gobi (1 cup)", "calories": 150, "protein": 4, "carbs": 25, "fats": 5, "serving_size": "1 cup"},
            {"name": "Baingan Bharta (1 cup)", "calories": 120, "protein": 3, "carbs": 18, "fats": 5, "serving_size": "1 cup"},
            {"name": "Malai Kofta (1 cup)", "calories": 320, "protein": 10, "carbs": 22, "fats": 22, "serving_size": "1 cup"},
            {"name": "Kadai Paneer (1 cup)", "calories": 290, "protein": 14, "carbs": 12, "fats": 20, "serving_size": "1 cup"},
            
            {"name": "Biryani (1 cup)", "calories": 280, "protein": 12, "carbs": 45, "fats": 6, "serving_size": "1 cup"},
            {"name": "Veg Biryani (1 cup)", "calories": 240, "protein": 6, "carbs": 45, "fats": 5, "serving_size": "1 cup"},
            {"name": "Fried Rice (1 cup)", "calories": 230, "protein": 5, "carbs": 42, "fats": 5, "serving_size": "1 cup"},
            {"name": "Jeera Rice (1 cup)", "calories": 210, "protein": 4, "carbs": 43, "fats": 3, "serving_size": "1 cup"},
            
            {"name": "Raita (1/2 cup)", "calories": 60, "protein": 3, "carbs": 7, "fats": 2, "serving_size": "1/2 cup"},
            {"name": "Mixed Salad (1 cup)", "calories": 40, "protein": 2, "carbs": 8, "fats": 0.5, "serving_size": "1 cup"},
            {"name": "Coleslaw (1 cup)", "calories": 150, "protein": 1, "carbs": 13, "fats": 11, "serving_size": "1 cup"},
            {"name": "Fruit Salad (1 cup)", "calories": 80, "protein": 1, "carbs": 20, "fats": 0.3, "serving_size": "1 cup"},
            
            {"name": "Gulab Jamun (1 piece)", "calories": 175, "protein": 3, "carbs": 28, "fats": 6, "serving_size": "1 piece"},
            {"name": "Rasgulla (1 piece)", "calories": 106, "protein": 4, "carbs": 18, "fats": 2, "serving_size": "1 piece"},
            {"name": "Jalebi (1 piece)", "calories": 150, "protein": 1, "carbs": 28, "fats": 4, "serving_size": "1 piece"},
            {"name": "Ladoo (1 piece)", "calories": 120, "protein": 2, "carbs": 18, "fats": 5, "serving_size": "1 piece"},
            {"name": "Barfi (1 piece)", "calories": 100, "protein": 2, "carbs": 15, "fats": 4, "serving_size": "1 piece"},
            {"name": "Kheer (1/2 cup)", "calories": 150, "protein": 4, "carbs": 25, "fats": 4, "serving_size": "1/2 cup"},
            {"name": "Halwa (1/2 cup)", "calories": 200, "protein": 3, "carbs": 30, "fats": 8, "serving_size": "1/2 cup"},
            
            {"name": "Dark Chocolate (1 oz)", "calories": 170, "protein": 2, "carbs": 13, "fats": 12, "serving_size": "1 oz"},
            {"name": "Milk Chocolate (1 oz)", "calories": 150, "protein": 2, "carbs": 17, "fats": 9, "serving_size": "1 oz"},
            {"name": "Ice Cream (1/2 cup)", "calories": 137, "protein": 2, "carbs": 16, "fats": 7, "serving_size": "1/2 cup"},
            
            {"name": "Bread (1 slice)", "calories": 79, "protein": 2.7, "carbs": 15, "fats": 1, "serving_size": "1 slice"},
            {"name": "Brown Bread (1 slice)", "calories": 69, "protein": 3.6, "carbs": 12, "fats": 0.9, "serving_size": "1 slice"},
            {"name": "Multigrain Bread (1 slice)", "calories": 65, "protein": 3, "carbs": 12, "fats": 1, "serving_size": "1 slice"},
            {"name": "Pav (1 piece)", "calories": 120, "protein": 4, "carbs": 23, "fats": 1.5, "serving_size": "1 piece"},
            
            {"name": "Boiled Egg (1 large)", "calories": 78, "protein": 6, "carbs": 0.6, "fats": 5, "serving_size": "1 egg"},
            {"name": "Scrambled Eggs (2 eggs)", "calories": 180, "protein": 13, "carbs": 2, "fats": 13, "serving_size": "2 eggs"},
            {"name": "Omelette (2 eggs)", "calories": 154, "protein": 12, "carbs": 1, "fats": 12, "serving_size": "2 eggs"},
            {"name": "Egg Bhurji (2 eggs)", "calories": 200, "protein": 14, "carbs": 4, "fats": 14, "serving_size": "2 eggs"},
            
            {"name": "Pizza (1 slice)", "calories": 285, "protein": 12, "carbs": 36, "fats": 10, "serving_size": "1 slice"},
            {"name": "Burger (1 piece)", "calories": 295, "protein": 17, "carbs": 30, "fats": 12, "serving_size": "1 piece"},
            {"name": "Sandwich (1 piece)", "calories": 200, "protein": 10, "carbs": 28, "fats": 5, "serving_size": "1 piece"},
            {"name": "Grilled Sandwich (1 piece)", "calories": 250, "protein": 12, "carbs": 30, "fats": 9, "serving_size": "1 piece"},
            
            {"name": "French Fries (1 cup)", "calories": 365, "protein": 4, "carbs": 48, "fats": 17, "serving_size": "1 cup"},
            {"name": "Potato Chips (1 oz)", "calories": 152, "protein": 2, "carbs": 15, "fats": 10, "serving_size": "1 oz"},
            {"name": "Popcorn (1 cup)", "calories": 31, "protein": 1, "carbs": 6, "fats": 0.4, "serving_size": "1 cup"},
            
            {"name": "Hummus (2 tbsp)", "calories": 50, "protein": 1.4, "carbs": 5, "fats": 3, "serving_size": "2 tbsp"},
            {"name": "Tzatziki (2 tbsp)", "calories": 30, "protein": 1, "carbs": 2, "fats": 2, "serving_size": "2 tbsp"},
            {"name": "Salsa (2 tbsp)", "calories": 9, "protein": 0.4, "carbs": 2, "fats": 0, "serving_size": "2 tbsp"},
            
            {"name": "Chai/Tea with Milk (1 cup)", "calories": 60, "protein": 2, "carbs": 10, "fats": 2, "serving_size": "1 cup"},
            {"name": "Masala Chai (1 cup)", "calories": 70, "protein": 2, "carbs": 12, "fats": 2, "serving_size": "1 cup"},
            {"name": "Cappuccino (1 cup)", "calories": 80, "protein": 4, "carbs": 8, "fats": 4, "serving_size": "1 cup"},
            {"name": "Latte (1 cup)", "calories": 120, "protein": 6, "carbs": 11, "fats": 6, "serving_size": "1 cup"},
        ]
        
        for food in common_foods:
            db.add(FoodItem(**food))
        
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()
