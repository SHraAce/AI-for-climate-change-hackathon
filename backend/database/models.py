from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from backend.database.database import Base

def utcnow():
    return datetime.now(timezone.utc)

class FarmerProfile(Base):
    __tablename__ = "farmer_profiles"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    phone = Column(String(30), nullable=True)
    preferred_language = Column(String(16), default="en")
    created_at = Column(DateTime, default=utcnow)
    farms = relationship("Farm", back_populates="farmer")

class Farm(Base):
    __tablename__ = "farms"
    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("farmer_profiles.id"), nullable=False)
    name = Column(String(120), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    soil_type = Column(String(64), nullable=True)
    area_hectares = Column(Float, nullable=True)
    farmer = relationship("FarmerProfile", back_populates="farms")

class CropRecord(Base):
    __tablename__ = "crop_records"
    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), nullable=False)
    crop_name = Column(String(80), nullable=False)
    growth_stage = Column(String(64), nullable=True)
    planted_at = Column(DateTime, nullable=True)

class ClimateRecord(Base):
    __tablename__ = "climate_records"
    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), nullable=True)
    location_name = Column(String(120), index=True, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    agro_zone = Column(String(32), default="unknown")
    temperature_c = Column(Float, nullable=True)
    rainfall_mm = Column(Float, nullable=True)
    humidity_percent = Column(Float, nullable=True)
    wind_speed_kmh = Column(Float, nullable=True)
    risk_assessment = Column(JSON, nullable=True)
    data_source = Column(String(80), default="Open-Meteo")
    recorded_at = Column(DateTime, default=utcnow, index=True)

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), nullable=True)
    category = Column(String(64), nullable=False)
    severity = Column(String(32), nullable=False)  # low | moderate | high
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utcnow)

class RecommendationHistory(Base):
    __tablename__ = "recommendation_history"
    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), nullable=True)
    crop_name = Column(String(80), nullable=True)
    recommendation_json = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=utcnow)

class ChatHistory(Base):
    __tablename__ = "chat_history"
    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("farmer_profiles.id"), nullable=True)
    role = Column(String(20), nullable=False)  # user | assistant
    message = Column(Text, nullable=False)
    context_ref = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=utcnow)