"""Features calculation endpoints."""

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np

import sys
from pathlib import Path

# Add strategy to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from strategy.adapters.indicator_adapter import IndicatorAdapter
from api.models.schemas import FeatureRequest, FeatureResponse, FeatureItem

router = APIRouter()


@router.post("/calculate", response_model=FeatureResponse)
async def calculate_features(request: FeatureRequest):
    """Calculate technical indicators for given data."""
    try:
        if len(request.data) < 50:
            raise HTTPException(
                status_code=400,
                detail="At least 50 data points required for feature calculation"
            )

        # Convert to DataFrame
        df_data = {
            "date": [item.date for item in request.data],
            "open": [item.open for item in request.data],
            "high": [item.high for item in request.data],
            "low": [item.low for item in request.data],
            "close": [item.close for item in request.data],
            "volume": [item.volume for item in request.data],
        }
        df = pd.DataFrame(df_data)
        df["date"] = pd.to_datetime(df["date"])
        df = df.set_index("date")

        # Calculate features using IndicatorAdapter
        adapter = IndicatorAdapter()
        features_df = adapter.extract_features(df, standardize=request.standardize, dropna=True)

        # Convert to response format
        features = []
        for idx, row in features_df.iterrows():
            feature_item = FeatureItem(
                date=idx.strftime("%Y-%m-%d"),
                rsi=row.get("rsi"),
                macd_hist=row.get("macd_hist"),
                bb_width=row.get("bb_width"),
                price_deviation=row.get("price_deviation"),
                atr_norm=row.get("atr_norm"),
                stoch_k=row.get("stoch_k"),
                obv_slope=row.get("obv_slope"),
                volume_change=row.get("volume_change"),
            )
            features.append(feature_item)

        return FeatureResponse(
            features=features,
            indicators=adapter.get_feature_names(),
            count=len(features),
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to calculate features: {e}")
