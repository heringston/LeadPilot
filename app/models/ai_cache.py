from app.db.database import Base

from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import DateTime, Integer, JSON, String, func

from datetime import datetime


class AICache(Base):
    __tablename__ = "ai_cache"

    id : Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    cache_key : Mapped[str] = mapped_column(String(64) , nullable=False, index=True, unique=True)

    operation : Mapped[str] = mapped_column(String(30), nullable=False)

    response : Mapped[dict] = mapped_column(JSON, nullable=False)

    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default = func.now(),
        nullable = False)

    expires_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable = False
    )
