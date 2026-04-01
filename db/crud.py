from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.model import AnalysisResult


async def create_analysis(
    db: AsyncSession,
    **kwargs
):
    obj = AnalysisResult(**kwargs)
    db.add(obj)
    await db.commit()
    await db.refresh(obj)
    return obj


async def get_analysis(db: AsyncSession, analysis_id: str):
    result = await db.execute(
        select(AnalysisResult).where(AnalysisResult.id == analysis_id)
    )
    return result.scalar_one_or_none()