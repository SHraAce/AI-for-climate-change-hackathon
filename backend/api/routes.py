import logging

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.database.models import (
    ChatHistory,
    Farm,
    FarmerProfile,
    RecommendationHistory,
)
from backend.engine.recommendation_engine import RecommendationEngine
from backend.modules.aquasense import AquaSenseModule
from backend.modules.cv_module import ComputerVisionModule
from backend.modules.krishi import KrishiGPTModule
from backend.modules.rag_context import RAGContextProvider
from backend.modules.smartcrop import SmartCropModule
from backend.modules.weather_module import WeatherModule
from backend.schemas.contracts import (
    APIResponse,
    ChatRequest,
    LocationInput,
    RecommendationRequest,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["KRISHI360"])

weather_module = WeatherModule()
cv_module = ComputerVisionModule()
smartcrop_module = SmartCropModule()
aquasense_module = AquaSenseModule()
krishigpt_module = KrishiGPTModule()
rag_context_provider = RAGContextProvider()
recommendation_engine = RecommendationEngine()
MAX_IMAGE_BYTES = 10 * 1024 * 1024


def _commit(db: Session) -> None:
    try:
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("Database write failed")
        raise HTTPException(status_code=500, detail="Unable to save the requested record.") from exc


@router.get("/climate", response_model=APIResponse)
async def get_climate(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
):
    location = LocationInput(latitude=latitude, longitude=longitude)
    weather = await weather_module.fetch_weather(location)
    return APIResponse(status="success", data=weather.model_dump(mode="json"))


@router.post("/recommendations", response_model=APIResponse)
async def generate_recommendation(
    req: RecommendationRequest,
    db: Session = Depends(get_db),
):
    if req.farm_id is not None and db.get(Farm, req.farm_id) is None:
        raise HTTPException(status_code=404, detail="Farm not found.")

    weather = await weather_module.fetch_weather(req.location)
    crop_result = (
        smartcrop_module.analyze(req.selected_crop, weather, req.soil)
        if req.selected_crop
        else None
    )
    irrigation_result = aquasense_module.evaluate(
        weather,
        req.soil,
        req.water_availability,
    )
    recommendation = recommendation_engine.synthesize(
        location=req.location,
        selected_crop=req.selected_crop,
        weather=weather,
        crop_analysis=crop_result,
        irrigation=irrigation_result,
        disease=req.disease_detection,
    )

    if req.include_gpt_explanation:
        explanation = await krishigpt_module.explain(
            "Explain this advisory for the farmer.",
            recommendation.model_dump(mode="json"),
        )
        recommendation.krishigpt_explanation = explanation.response
        recommendation.data_sources["krishigpt"] = explanation.provenance.value
        if explanation.note:
            recommendation.uncertainty_and_limitations.append(explanation.note)

    db.add(
        RecommendationHistory(
            farm_id=req.farm_id,
            crop_name=req.selected_crop,
            recommendation_json=recommendation.model_dump(mode="json"),
        )
    )
    _commit(db)
    return APIResponse(status="success", data=recommendation.model_dump(mode="json"))


@router.post("/disease/detect", response_model=APIResponse)
async def detect_disease(file: UploadFile = File(...)):
    image_bytes = await file.read(MAX_IMAGE_BYTES + 1)
    if len(image_bytes) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image must be 10 MB or smaller.")
    if not image_bytes:
        raise HTTPException(status_code=400, detail="The uploaded image is empty.")

    try:
        result = cv_module.predict(image_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return APIResponse(status="success", data=result.model_dump(mode="json"))


@router.post("/chat", response_model=APIResponse)
async def chat(req: ChatRequest, db: Session = Depends(get_db)):
    if req.farmer_id is not None and db.get(FarmerProfile, req.farmer_id) is None:
        raise HTTPException(status_code=404, detail="Farmer profile not found.")

    context, sources = rag_context_provider.retrieve(db, req.farmer_id, req.context)
    result = await krishigpt_module.explain(req.message, context or None)
    result.data_sources = sources
    db.add_all(
        [
            ChatHistory(
                farmer_id=req.farmer_id,
                role="user",
                message=req.message,
                context_ref=context or None,
            ),
            ChatHistory(
                farmer_id=req.farmer_id,
                role="assistant",
                message=result.response,
                context_ref={
                    "provenance": result.provenance.value,
                    "data_sources": sources,
                },
            ),
        ]
    )
    _commit(db)
    return APIResponse(status="success", data=result.model_dump(mode="json"))
