import uuid
from datetime import datetime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Column , String, Text, JSON, DateTime


class Base(DeclarativeBase):
    pass


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=lambda: str(uuid.uuid4())
    )

    title = Column(String, nullable=True)
    input_type: Mapped[str] = mapped_column(String(20))
    input_value: Mapped[str] = mapped_column(Text)
    extracted_content: Mapped[str] = mapped_column(Text)

    summary: Mapped[str] = mapped_column(Text)
    keywords: Mapped[dict] = mapped_column(JSON)
    sentiment: Mapped[str] = mapped_column(String(20))

    status: Mapped[str] = mapped_column(String(20), default="completed")

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now
    )