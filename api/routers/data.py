"""Data endpoints for stock and index data."""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import date

import sys
from pathlib import Path

# Add strategy to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from strategy.adapters.data_adapter import DataAdapter
from api.models.schemas import StockDataResponse, OHLCVData

router = APIRouter()

# Initialize data adapter
data_adapter = DataAdapter()


@router.get("/stock/{symbol}", response_model=StockDataResponse)
async def get_stock_data(
    symbol: str,
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
):
    """Fetch stock historical data."""
    try:
        df = data_adapter.get_stock_data(symbol, start_date, end_date)

        # Convert DataFrame to list of OHLCVData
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

        return StockDataResponse(
            symbol=symbol,
            start_date=data[0].date if data else "",
            end_date=data[-1].date if data else "",
            data=data,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch stock data: {e}")


@router.get("/index/{symbol}", response_model=StockDataResponse)
async def get_index_data(
    symbol: str,
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
):
    """Fetch index historical data."""
    try:
        df = data_adapter.get_index_data(symbol, start_date, end_date)

        # Convert DataFrame to list of OHLCVData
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

        return StockDataResponse(
            symbol=symbol,
            start_date=data[0].date if data else "",
            end_date=data[-1].date if data else "",
            data=data,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch index data: {e}")
