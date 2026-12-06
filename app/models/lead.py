from datetime import datetime

from sqlalchemy import DateTime, Integer, String, func, Boolean, Text, JSON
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

    is_qualified : Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    qualification_score : Mapped[int | None] = mapped_column(Integer, nullable=True)
    qualification_reasoning : Mapped[str | None] = mapped_column(Text, nullable=True)
    qualification_strengths : Mapped[list | None] = mapped_column(JSON, nullable=True)
    qualification_weaknesses : Mapped[list | None] = mapped_column(JSON, nullable=True)

    outreach_email_subject : Mapped[str | None] = mapped_column(Text, nullable=True)
    outreach_email_body : Mapped[str | None] = mapped_column(Text, nullable=True)


