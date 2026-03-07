"""GMM model management endpoints."""

from fastapi import APIRouter, HTTPException
from typing import List, Optional, Dict, Any
from datetime import datetime
from pathlib import Path
import uuid
import pickle
import json

import sys

# Add strategy to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from api.models.schemas import (
    TrainRequest, TrainResponse, ModelInfo, ModelDetail,
    PredictRequest, PredictResponse
)
from strategy.adapters.data_adapter import DataAdapter
from strategy.adapters.indicator_adapter import IndicatorAdapter
from strategy.core.gmm_detector import GMMStateDetector

router = APIRouter()

# Model storage directory
MODELS_DIR = Path(__file__).parent.parent.parent / "models"
MODELS_DIR.mkdir(exist_ok=True)


def _get_model_path(model_id: str) -> Path:
    """Get model file path from model ID."""
    return MODELS_DIR / f"{model_id}.pkl"


def _get_model_meta_path(model_id: str) -> Path:
    """Get model metadata file path from model ID."""
    return MODELS_DIR / f"{model_id}.json"


@router.post("/model/train", response_model=TrainResponse)
async def train_model(request: TrainRequest):
    """Train a new GMM model."""
    try:
        # Fetch data
        data_adapter = DataAdapter()
        df = data_adapter.get_stock_data(request.symbol, request.start_date, request.end_date)

        if len(df) < 50:
            raise HTTPException(
                status_code=400,
                detail="Insufficient data points (minimum 50 required)"
            )

        # Calculate features
        indicator_adapter = IndicatorAdapter()
        features_df = indicator_adapter.extract_features(df, standardize=True, dropna=True)

        if len(features_df) < 30:
            raise HTTPException(
                status_code=400,
                detail="Insufficient data after feature calculation"
            )

        # Train GMM model
        detector = GMMStateDetector(n_components=request.n_components)
        detector.fit(features_df)

        # Generate model ID
        model_id = str(uuid.uuid4())[:8]
        model_path = _get_model_path(model_id)

        # Save model
        detector.save(str(model_path))

        # Save metadata
        meta_path = _get_model_meta_path(model_id)
        metadata = {
            "model_id": model_id,
            "symbol": request.symbol,
            "start_date": request.start_date,
            "end_date": request.end_date,
            "n_components": request.n_components,
            "feature_names": detector.feature_names,
            "state_labels": detector.state_labels,
            "created_at": datetime.now().isoformat(),
        }
        with open(meta_path, "w") as f:
            json.dump(metadata, f, indent=2)

        return TrainResponse(
            model_id=model_id,
            symbol=request.symbol,
            n_components=request.n_components,
            state_labels=[detector.state_labels.get(i, f"state_{i}") for i in range(request.n_components)],
            created_at=metadata["created_at"],
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to train model: {e}")


@router.get("/models", response_model=List[ModelInfo])
async def list_models():
    """List all saved models."""
    try:
        models = []
        for meta_path in MODELS_DIR.glob("*.json"):
            try:
                with open(meta_path, "r") as f:
                    metadata = json.load(f)

                models.append(ModelInfo(
                    model_id=metadata["model_id"],
                    symbol=metadata["symbol"],
                    n_components=metadata["n_components"],
                    state_labels=[
                        metadata["state_labels"].get(str(i), f"state_{i}")
                        for i in range(metadata["n_components"])
                    ],
                    created_at=metadata["created_at"],
                ))
            except Exception:
                continue

        # Sort by created_at descending
        models.sort(key=lambda x: x.created_at, reverse=True)
        return models
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list models: {e}")


@router.get("/model/{model_id}", response_model=ModelDetail)
async def get_model(model_id: str):
    """Get model details."""
    try:
        meta_path = _get_model_meta_path(model_id)
        if not meta_path.exists():
            raise HTTPException(status_code=404, detail=f"Model {model_id} not found")

        with open(meta_path, "r") as f:
            metadata = json.load(f)

        # Load model to get additional info
        model_path = _get_model_path(model_id)
        if not model_path.exists():
            raise HTTPException(status_code=404, detail=f"Model file for {model_id} not found")

        detector = GMMStateDetector()
        detector.load(str(model_path))
        model_info = detector.get_model_info()

        return ModelDetail(
            model_id=model_id,
            symbol=metadata["symbol"],
            n_components=metadata["n_components"],
            state_labels=[
                metadata["state_labels"].get(str(i), f"state_{i}")
                for i in range(metadata["n_components"])
            ],
            parameters={
                "weights": model_info.get("weights", []),
                "converged": model_info.get("converged", False),
                "n_iter": model_info.get("n_iter", 0),
                "log_likelihood": model_info.get("log_likelihood", 0),
            },
            feature_names=metadata.get("feature_names", []),
            created_at=metadata["created_at"],
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get model: {e}")


@router.delete("/model/{model_id}")
async def delete_model(model_id: str):
    """Delete a model."""
    try:
        model_path = _get_model_path(model_id)
        meta_path = _get_model_meta_path(model_id)

        deleted = False
        if model_path.exists():
            model_path.unlink()
            deleted = True
        if meta_path.exists():
            meta_path.unlink()
            deleted = True

        if not deleted:
            raise HTTPException(status_code=404, detail=f"Model {model_id} not found")

        return {"message": f"Model {model_id} deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete model: {e}")


@router.post("/predict/state", response_model=PredictResponse)
async def predict_state(request: PredictRequest):
    """Predict current market state."""
    try:
        # Load model
        model_path = _get_model_path(request.model_id)
        if not model_path.exists():
            raise HTTPException(status_code=404, detail=f"Model {request.model_id} not found")

        detector = GMMStateDetector()
        detector.load(str(model_path))

        # Convert recent data to DataFrame
        import pandas as pd
        df = pd.DataFrame(request.recent_data)
        df["date"] = pd.to_datetime(df["date"])
        df = df.set_index("date")

        # Calculate features
        indicator_adapter = IndicatorAdapter()
        features_df = indicator_adapter.extract_features(df, standardize=True, dropna=True)

        if len(features_df) == 0:
            raise HTTPException(status_code=400, detail="No valid features for prediction")

        # Use the last row for prediction
        latest_features = features_df.iloc[[-1]]

        # Get state probabilities
        dominant_state, confidence = detector.get_dominant_state(latest_features)
        probs = detector.predict_proba(latest_features)[0]

        # Build state probabilities dict
        state_probabilities = {}
        for i, prob in enumerate(probs):
            label = detector.state_labels.get(i, f"state_{i}")
            state_probabilities[label] = float(prob)

        return PredictResponse(
            state_probabilities=state_probabilities,
            dominant_state=dominant_state,
            confidence=float(confidence),
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to predict state: {e}")
