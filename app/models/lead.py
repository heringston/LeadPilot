from datetime import datetime

from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    full_name : Mapped[str] = mapped_column(String(150), nullable=False)
    email : Mapped[str] = mapped_column(String(255) , nullable=False, unique=True, index=True)
    company : Mapped[str] = mapped_column(String(200), nullable=False)

    job_title : Mapped[str | None] = mapped_column(String(150), nullable=True)
    industry: Mapped[str | None] = mapped_column(String(100), nullable=True)
    company_size : Mapped[str | None] = mapped_column(String(50), nullable=True)
    location : Mapped[str | None] = mapped_column(String(150), nullable=True)
    website: Mapped[str | None] = mapped_column(String(255), nullable=True)

    created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True), 
                                                  server_default=func.now(),
                                                  nullable=False)

    updated_at : Mapped[datetime] = mapped_column(DateTime(timezone=True),
                                                  server_default=func.now(),
                                                  onupdate=func.now(),
                                                  nullable=False)

