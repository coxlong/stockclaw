"""Analysis endpoints for market insight."""

from fastapi import APIRouter, HTTPException
from typing import Optional, Dict, Any
from datetime import datetime
import uuid

import sys
from pathlib import Path

# Add strategy to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from api.models.schemas import AnalyzeRequest, AnalyzeResponse, OHLCVData
from api.routers.models import _get_model_path, _get_model_meta_path, MODELS_DIR
from strategy.adapters.data_adapter import DataAdapter
from strategy.adapters.indicator_adapter import IndicatorAdapter
from strategy.core.gmm_detector import GMMStateDetector

router = APIRouter()

# Position recommendation mapping
STATE_POSITION_MAP = {
    "上升趋势": 80,
    "趋势上升": 80,
    "uptrend": 80,
    "上涨": 80,
    "震荡": 30,
    "盘整": 30,
    "range_bound": 30,
    "sideways": 30,
    "下降趋势": 0,
    "趋势下降": 0,
    "downtrend": 0,
    "下跌": 0,
    "风险": 0,
    "risk": 0,
}


def _calculate_position_recommendation(dominant_state: str) -> int:
    """Calculate recommended position based on state."""
    # Try exact match first
    if dominant_state in STATE_POSITION_MAP:
        return STATE_POSITION_MAP[dominant_state]

    # Try partial match
    for state_key, position in STATE_POSITION_MAP.items():
        if state_key in dominant_state or dominant_state in state_key:
            return position

    # Default to conservative
    return 30


def _calculate_stats(data: list) -> Dict[str, Any]:
    """Calculate statistics from OHLCV data."""
    if not data:
        return {}

    closes = [d.close for d in data]
    highs = [d.high for d in data]
    lows = [d.low for d in data]
    volumes = [d.volume for d in data]

    first_close = closes[0]
    last_close = closes[-1]
    change = last_close - first_close
    change_percent = (change / first_close) * 100 if first_close != 0 else 0

    # Calculate volatility
    returns = []
    for i in range(1, len(closes)):
        returns.append((closes[i] - closes[i-1]) / closes[i-1])

    volatility = 0
    if returns:
        import math
        variance = sum(r * r for r in returns) / len(returns)
        volatility = math.sqrt(variance) * math.sqrt(252) * 100

    return {
        "latest_price": last_close,
        "change": change,
        "change_percent": round(change_percent, 2),
        "high": max(highs),
        "low": min(lows),
        "avg_volume": sum(volumes) / len(volumes),
        "volatility": round(volatility, 2),
    }


def _find_existing_model(symbol: str) -> Optional[str]:
    """Find existing model for symbol."""
    for meta_path in MODELS_DIR.glob("*.json"):
        try:
            import json
            with open(meta_path, "r") as f:
                metadata = json.load(f)
            if metadata.get("symbol") == symbol:
                return metadata.get("model_id")
        except Exception:
            continue
    return None


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_stock(request: AnalyzeRequest):
    """Analyze stock data and return market state."""
    try:
        # Fetch data
        data_adapter = DataAdapter()
        df = data_adapter.get_stock_data(request.symbol, request.start_date, request.end_date)

        if len(df) < 30:
            raise HTTPException(
                status_code=400,
                detail="Insufficient data points (minimum 30 required)"
            )

        # Convert to OHLCVData list
        data = []
        for idx, row in df.iterrows():
            data.append(OHLCVData(
                date=idx.strftime("%Y-%m-%d"),
                open=float(row["open"]),
                high=float(row["high"]),
                low=float(row["low"]),
                close=float(row["close"]),
                volume=int(row["volume"]),
            ))

        # Calculate stats
        stats = _calculate_stats(data)

        # Check for existing model or train new one
        model_id = _find_existing_model(request.symbol)
        detector = None

        if model_id:
            model_path = _get_model_path(model_id)
            if model_path.exists():
                detector = GMMStateDetector()
                detector.load(str(model_path))

        # If no model exists, train a new one
        if detector is None:
            indicator_adapter = IndicatorAdapter()
            features_df = indicator_adapter.extract_features(df, standardize=True, dropna=True)

            if len(features_df) < 20:
                raise HTTPException(
                    status_code=400,
                    detail="Insufficient data after feature calculation"
                )

            detector = GMMStateDetector(n_components=3)
            detector.fit(features_df)

            # Save model
            model_id = str(uuid.uuid4())[:8]
            model_path = _get_model_path(model_id)
            detector.save(str(model_path))

            # Save metadata
            import json
            meta_path = _get_model_meta_path(model_id)
            metadata = {
                "model_id": model_id,
                "symbol": request.symbol,
                "start_date": data[0].date,
                "end_date": data[-1].date,
                "n_components": 3,
                "feature_names": detector.feature_names,
                "state_labels": detector.state_labels,
                "created_at": datetime.now().isoformat(),
            }
            with open(meta_path, "w") as f:
                json.dump(metadata, f, indent=2)

        # Calculate features for prediction
        indicator_adapter = IndicatorAdapter()
        features_df = indicator_adapter.extract_features(df, standardize=True, dropna=True)

        if len(features_df) == 0:
            raise HTTPException(status_code=400, detail="No valid features for prediction")

        # Get prediction for latest data
        latest_features = features_df.iloc[[-1]]
        dominant_state, confidence = detector.get_dominant_state(latest_features)
        probs = detector.predict_proba(latest_features)[0]

        # Build state probabilities dict
        state_probabilities = {}
        for i, prob in enumerate(probs):
            label = detector.state_labels.get(i, f"state_{i}")
            state_probabilities[label] = round(float(prob), 4)

        # Calculate recommended position
        recommended_position = _calculate_position_recommendation(dominant_state)

        return AnalyzeResponse(
            symbol=request.symbol,
            start_date=data[0].date,
            end_date=data[-1].date,
            data=data,
            state_probabilities=state_probabilities,
            dominant_state=dominant_state,
            confidence=float(confidence),
            recommended_position=recommended_position,
            stats=stats,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze stock: {e}")
