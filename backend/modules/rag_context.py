from typing import Any, Optional

from sqlalchemy.orm import Session

from backend.database.models import Farm, RecommendationHistory


class RAGContextProvider:
    """Retrieve recent, farm-linked advisory records as grounded chat context."""

    def retrieve(
        self,
        db: Session,
        farmer_id: Optional[int],
        current_context: Optional[dict[str, Any]] = None,
    ) -> tuple[dict[str, Any], list[str]]:
        context: dict[str, Any] = {}
        sources: list[str] = []
        if current_context:
            context["current_advisory"] = current_context
            sources.append("current advisory supplied with the chat request")

        if farmer_id is None:
            return context, sources

        records = (
            db.query(RecommendationHistory)
            .join(Farm, RecommendationHistory.farm_id == Farm.id)
            .filter(Farm.farmer_id == farmer_id)
            .order_by(RecommendationHistory.created_at.desc())
            .limit(3)
            .all()
        )
        if records:
            context["recent_saved_recommendations"] = [
                {
                    "recorded_at": record.created_at.isoformat(),
                    "recommendation": record.recommendation_json,
                }
                for record in records
            ]
            sources.append(
                f"{len(records)} recent saved farm recommendation(s) from the database"
            )
        return context, sources
