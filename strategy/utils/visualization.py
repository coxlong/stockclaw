"""Visualization utilities for GMM strategy"""

from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def plot_state_probabilities(
    state_history: pd.DataFrame,
    price_data: Optional[pd.Series] = None,
    title: str = "Market State Probabilities",
) -> go.Figure:
    """Plot state probabilities over time as heatmap

    Args:
        state_history: DataFrame with state probabilities
        price_data: Optional price series to overlay
        title: Plot title

    Returns:
        Plotly figure
    """
    # Identify state probability columns
    state_cols = [col for col in state_history.columns if col not in ["date", "state", "state_prob"]]

    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.7, 0.3],
        subplot_titles=("Price", "State Probabilities"),
    )

    # Add price line if provided
    if price_data is not None:
        fig.add_trace(
            go.Scatter(
                x=price_data.index,
                y=price_data.values,
                name="Price",
                line=dict(color="black"),
            ),
            row=1,
            col=1,
        )

    # Add state probability areas
    colors = {"trend": "green", "oscillation": "blue", "risk": "red"}

    for col in state_cols:
        color = colors.get(col, "gray")
        fig.add_trace(
            go.Scatter(
                x=state_history["date"],
                y=state_history[col],
                name=f"{col} prob",
                fill="tozeroy",
                fillcolor=f"rgba({0 if color == 'blue' else 255 if color == 'red' else 0}, {255 if color == 'green' else 0 if color == 'red' else 0}, {255 if color == 'blue' else 0}, 0.3)",
                line=dict(color=color),
            ),
            row=2,
            col=1,
        )

    fig.update_layout(
        title=title,
        height=600,
        showlegend=True,
    )

    return fig


def plot_feature_distribution(
    features_df: pd.DataFrame,
    labels: Optional[pd.Series] = None,
    feature_x: str = "price_deviation",
    feature_y: str = "atr_norm",
    title: str = "Feature Distribution by State",
) -> go.Figure:
    """Plot feature distribution scatter plot colored by state

    Args:
        features_df: DataFrame with features
        labels: Optional state labels
        feature_x: Feature for x-axis
        feature_y: Feature for y-axis
        title: Plot title

    Returns:
        Plotly figure
    """
    df = features_df.copy()

    if labels is not None:
        df["state"] = labels.values
        fig = px.scatter(
            df,
            x=feature_x,
            y=feature_y,
            color="state",
            title=title,
            color_discrete_map={
                "trend": "green",
                "oscillation": "blue",
                "risk": "red",
            },
        )
    else:
        fig = px.scatter(
            df,
            x=feature_x,
            y=feature_y,
            title=title,
        )

    fig.update_layout(height=500)
    return fig


def plot_position_changes(
    position_history: List[float],
    dates: Optional[List] = None,
    price_data: Optional[pd.Series] = None,
    title: str = "Position Changes",
) -> go.Figure:
    """Plot position changes over time

    Args:
        position_history: List of position sizes
        dates: Optional list of dates
        price_data: Optional price series
        title: Plot title

    Returns:
        Plotly figure
    """
    if dates is None:
        dates = list(range(len(position_history)))

    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.7, 0.3],
        subplot_titles=("Price", "Position Size"),
    )

    # Add price line if provided
    if price_data is not None:
        fig.add_trace(
            go.Scatter(
                x=dates[:len(price_data)],
                y=price_data.values,
                name="Price",
                line=dict(color="black"),
            ),
            row=1,
            col=1,
        )

    # Add position size
    fig.add_trace(
        go.Scatter(
            x=dates[:len(position_history)],
            y=position_history,
            name="Position",
            fill="tozeroy",
            fillcolor="rgba(0, 100, 255, 0.3)",
            line=dict(color="blue"),
        ),
        row=2,
        col=1,
    )

    fig.update_layout(
        title=title,
        height=600,
        showlegend=True,
    )

    # Update y-axis for position subplot
    fig.update_yaxes(title_text="Position Size", range=[0, 1], row=2, col=1)

    return fig


def plot_backtest_results(
    equity_curve: pd.Series,
    trades: Optional[pd.DataFrame] = None,
    title: str = "Backtest Results",
) -> go.Figure:
    """Plot backtest equity curve and trades

    Args:
        equity_curve: Equity curve series
        trades: Optional trades DataFrame
        title: Plot title

    Returns:
        Plotly figure
    """
    fig = go.Figure()

    # Add equity curve
    fig.add_trace(
        go.Scatter(
            x=equity_curve.index,
            y=equity_curve.values,
            name="Equity",
            line=dict(color="blue"),
        )
    )

    # Add trade markers if provided
    if trades is not None and not trades.empty:
        # Buy markers
        buy_trades = trades[trades["Size"] > 0]
        if not buy_trades.empty:
            fig.add_trace(
                go.Scatter(
                    x=buy_trades["EntryTime"],
                    y=buy_trades["EntryPrice"],
                    mode="markers",
                    name="Buy",
                    marker=dict(color="green", symbol="triangle-up", size=10),
                )
            )

        # Sell markers
        sell_trades = trades[trades["Size"] < 0]
        if not sell_trades.empty:
            fig.add_trace(
                go.Scatter(
                    x=sell_trades["EntryTime"],
                    y=sell_trades["EntryPrice"],
                    mode="markers",
                    name="Sell",
                    marker=dict(color="red", symbol="triangle-down", size=10),
                )
            )

    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Equity",
        height=500,
    )

    return fig


def save_figure(fig: go.Figure, filepath: str) -> None:
    """Save figure to file

    Args:
        fig: Plotly figure
        filepath: Output file path
    """
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.suffix == ".html":
        fig.write_html(filepath)
    else:
        fig.write_image(filepath)


def create_dashboard(
    state_history: pd.DataFrame,
    position_history: List[float],
    features_df: pd.DataFrame,
    equity_curve: pd.Series,
    price_data: pd.Series,
    output_path: Optional[str] = None,
) -> go.Figure:
    """Create comprehensive dashboard with all visualizations

    Args:
        state_history: State history DataFrame
        position_history: Position history list
        features_df: Features DataFrame
        equity_curve: Equity curve series
        price_data: Price data series
        output_path: Optional output file path

    Returns:
        Plotly figure
    """
    fig = make_subplots(
        rows=3,
        cols=1,
        shared_xaxes=True,
        subplot_titles=("Price & Equity", "State Probabilities", "Position Size"),
        row_heights=[0.5, 0.25, 0.25],
    )

    # Row 1: Price and Equity
    fig.add_trace(
        go.Scatter(
            x=price_data.index,
            y=price_data.values,
            name="Price",
            line=dict(color="black"),
        ),
        row=1,
        col=1,
    )

    fig.add_trace(
        go.Scatter(
            x=equity_curve.index,
            y=equity_curve.values,
            name="Equity",
            line=dict(color="blue"),
            yaxis="y2",
        ),
        row=1,
        col=1,
    )

    # Row 2: State probabilities
    state_cols = [col for col in state_history.columns if col not in ["date", "state", "state_prob"]]
    colors = {"trend": "green", "oscillation": "blue", "risk": "red"}

    for col in state_cols:
        color = colors.get(col, "gray")
        fig.add_trace(
            go.Scatter(
                x=state_history["date"],
                y=state_history[col],
                name=f"{col}",
                fill="tozeroy",
                line=dict(color=color),
                showlegend=True,
            ),
            row=2,
            col=1,
        )

    # Row 3: Position size
    dates = state_history["date"].values[:len(position_history)]
    fig.add_trace(
        go.Scatter(
            x=dates,
            y=position_history,
            name="Position",
            fill="tozeroy",
            fillcolor="rgba(100, 100, 255, 0.3)",
            line=dict(color="blue"),
        ),
        row=3,
        col=1,
    )

    fig.update_layout(
        title="GMM Strategy Dashboard",
        height=900,
    )

    fig.update_yaxes(title_text="Price/Equity", row=1, col=1)
    fig.update_yaxes(title_text="Probability", range=[0, 1], row=2, col=1)
    fig.update_yaxes(title_text="Position", range=[0, 1], row=3, col=1)

    if output_path:
        save_figure(fig, output_path)

    return fig
