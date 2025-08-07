from sqlalchemy import Column, Integer, String, ForeignKey, Float
from sqlalchemy.orm import relationship
from database import Base

class State(Base):
    __tablename__ = "states"
    __table_args__ = {"schema": "location_data"}
    id = Column("state_id", Integer, primary_key=True, index=True)
    name = Column("state", String, unique=True)
    latitude = Column("state_latitude", Float)
    longitude = Column("state_longitude", Float)
    districts = relationship("District", back_populates="state")


class District(Base):
    __tablename__ = "districts"
    __table_args__ = {"schema": "location_data"}
    id = Column("district_id", Integer, primary_key=True, index=True)
    name = Column("district", String)
    latitude = Column("district_latitude", Float)
    longitude = Column("district_longitude", Float)
    state_id = Column(Integer, ForeignKey("location_data.states.state_id"))
    state = relationship("State", back_populates="districts")
    sub_districts = relationship("SubDistrict", back_populates="district")


class SubDistrict(Base):
    __tablename__ = "sub_districts"
    __table_args__ = {"schema": "location_data"}
    id = Column("sub_district_id", Integer, primary_key=True, index=True)
    name = Column("sub_district", String)
    latitude = Column("sub_district_latitude", Float)
    longitude = Column("sub_district_longitude", Float)
    district_id = Column(Integer, ForeignKey("location_data.districts.district_id"))
    district = relationship("District", back_populates="sub_districts")
    villages = relationship("Village", back_populates="sub_district")


# class Village(Base):
#     __tablename__ = "villages"
#     __table_args__ = {"schema": "location_data"}
#     id = Column("village_id", Integer, primary_key=True, index=True)
#     name = Column("village", String)
#     latitude = Column("village_latitude", Float)
#     longitude = Column("village_longitude", Float)
#     sub_district_id = Column(Integer, ForeignKey("location_data.sub_districts.sub_district_id"))
#     sub_district = relationship("SubDistrict", back_populates="villages")


class Village(Base):
    __tablename__ = "villages"
    __table_args__ = {"schema": "location_data"}

    id = Column("village_id", Integer, primary_key=True, index=True)
    village_code = Column(Integer)  # ✅ Add this line
    name = Column("village", String)
    latitude = Column("village_latitude", Float)
    longitude = Column("village_longitude", Float)
    sub_district_id = Column(Integer, ForeignKey("location_data.sub_districts.sub_district_id"))
    sub_district = relationship("SubDistrict", back_populates="villages")
