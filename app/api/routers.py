from fastapi import APIRouter, HTTPException, Depends
from app.schemas import AnalyzeRequest
from scraper.base import SmartScraper
from scraper.parser import HTMLParser
from ai.analyzer import ContentAnalyzer
from db.database import AsyncSessionLocal
from sqlalchemy.ext.asyncio import AsyncSession
from db import crud
from urllib.parse import urlparse
from sqlalchemy import select
from db.model import AnalysisResult


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session



router = APIRouter()

scraper = SmartScraper()
parser = HTMLParser()
analyzer = ContentAnalyzer()




def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    if not parsed.scheme:
        return "https://" + url
    return url


@router.post("/analyze-content/")
async def analyze_content(
    payload: AnalyzeRequest,
    db: AsyncSession = Depends(get_db)
):

    if not payload.url and not payload.text:
        raise HTTPException(status_code=400, detail="Provide either url or text")

    try:
       
        scraper_used = "not applicable (text input)"

        if payload.url:
            url = normalize_url(payload.url)

            html,scraper_used = await scraper.scrape(url)

            if not html:
                raise HTTPException(
                    status_code=400,
                    detail="Failed to fetch website content"
                )

            parsed = parser.parse(html)
            content = parsed["text"]

            input_type = "url"
            input_value = url

        else:
            content = payload.text
            input_type = "text"
            input_value = payload.text

      
        ai_result = await analyzer.analyze(content)
       
        summary_words = ai_result.summary.split()
        title = " ".join(summary_words[:10])
        
        if len(summary_words) > 10:
            title += "..."

        # SAVE TO DB
        db_obj = await crud.create_analysis(
            db,
            title=title,
            input_type=input_type,
            input_value=input_value,
            extracted_content=content,
            summary=ai_result.summary,
            keywords=ai_result.keywords,
            sentiment=ai_result.sentiment,
        )

        return {
            "id": db_obj.id,
            "summary": db_obj.summary,
            "keywords": db_obj.keywords,
            "sentiment": db_obj.sentiment,
            "scraper_used": scraper_used
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))



@router.get("/analysis/")
async def list_analysis(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AnalysisResult)
        .order_by(AnalysisResult.created_at.desc())
        .limit(30)
    )

    records = result.scalars().all()

    return [
        {
            "id": r.id,
            "title": r.title,
            "sentiment": r.sentiment,
            "created_at": r.created_at
        }
        for r in records
    ]



@router.get("/analysis/{analysis_id}/")
async def get_analysis(
    analysis_id: str,
    db: AsyncSession = Depends(get_db)
):
    obj = await crud.get_analysis(db, analysis_id)

    if not obj:
        raise HTTPException(status_code=404, detail="Analysis not found")

    return {
        "id": obj.id,
        "input_type": obj.input_type,
        "input_value": obj.input_value,
        "summary": obj.summary,
        "keywords": obj.keywords,
        "sentiment": obj.sentiment,
        "status": obj.status,
        "created_at": obj.created_at
    }



@router.delete("/analysis/{analysis_id}/")
async def delete_analysis(
    analysis_id: str,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(AnalysisResult).where(AnalysisResult.id == analysis_id)
    )

    record = result.scalar_one_or_none()

    if not record:
        raise HTTPException(status_code=404, detail="Analysis not found")

    await db.delete(record)
    await db.commit()

    return {"message": "Analysis deleted successfully"}
