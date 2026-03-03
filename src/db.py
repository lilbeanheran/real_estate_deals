from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.sql import func
import datetime
import os
from .config import DATABASE_URL

Base = declarative_base()


class Listing(Base):
    __tablename__ = 'listings'
    id = Column(Integer, primary_key=True)
    external_id = Column(String, unique=True, index=True)
    address = Column(String)
    zip_code = Column(String, index=True)
    price = Column(Float)
    sqft = Column(Float)
    units = Column(Integer)
    ppsqft = Column(Float)
    dom = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ZipBaseline(Base):
    __tablename__ = 'zip_baseline'
    zip_code = Column(String, primary_key=True)
    mean_ppsqft = Column(Float)
    std_ppsqft = Column(Float)
    mean_cap_rate = Column(Float)
    sample_size = Column(Integer)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow)


class AlertSent(Base):
    __tablename__ = 'alerts_sent'
    id = Column(Integer, primary_key=True)
    listing_id = Column(Integer)
    sent_at = Column(DateTime(timezone=True), server_default=func.now())


def get_engine(url: str = None):
    url = url or DATABASE_URL
    if not url:
        raise RuntimeError('DATABASE_URL not configured')
    return create_engine(url, future=True)


def get_session(engine=None):
    engine = engine or get_engine()
    Session = sessionmaker(bind=engine, future=True)
    return Session()
