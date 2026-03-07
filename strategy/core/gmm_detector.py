"""GMM State Detector for market regime identification"""

import pickle
import warnings
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.mixture import GaussianMixture


class GMMStateDetector:
    """Gaussian Mixture Model based market state detector"""

    # Market state labels
    STATE_TREND = "trend"
    STATE_OSCILLATION = "oscillation"
    STATE_RISK = "risk"

    def __init__(
        self,
        n_components: int = 3,
        max_iter: int = 100,
        random_state: int = 42,
        model_path: Optional[str] = None,
    ):
        """Initialize GMM State Detector

        Args:
            n_components: Number of GMM components (market states)
            max_iter: Maximum iterations for EM algorithm
            random_state: Random seed for reproducibility
            model_path: Path to save/load trained model
        """
        self.n_components = n_components
        self.max_iter = max_iter
        self.random_state = random_state
        self.model_path = model_path

        self.gmm: Optional[GaussianMixture] = None
        self.state_labels: Dict[int, str] = {}
        self.is_fitted = False
        self.feature_names: List[str] = []

    def fit(self, features_df: pd.DataFrame) -> "GMMStateDetector":
        """Train GMM model on feature data

        Args:
            features_df: DataFrame with standardized features

        Returns:
            Self for method chaining
        """
        if features_df.empty:
            raise ValueError("Feature data is empty")

        self.feature_names = list(features_df.columns)
        X = features_df.values

        # Train GMM
        self.gmm = GaussianMixture(
            n_components=self.n_components,
            max_iter=self.max_iter,
            random_state=self.random_state,
            covariance_type="full",
        )
        self.gmm.fit(X)

        # Check convergence
        if not self.gmm.converged_:
            warnings.warn(
                f"GMM did not converge after {self.max_iter} iterations. "
                "Consider increasing max_iter or checking data quality."
            )

        self.is_fitted = True

        # Auto-label states based on feature statistics
        self._auto_label_states(features_df)

        return self

    def _auto_label_states(self, features_df: pd.DataFrame) -> None:
        """Automatically label GMM components based on feature statistics

        Labels states based on:
        - Trend: High price deviation (momentum), low BB width
        - Oscillation: Low price deviation, low volatility
        - Risk: High ATR (volatility), high volume change

        Args:
            features_df: Feature DataFrame used for training
        """
        if not self.is_fitted or self.gmm is None:
            raise RuntimeError("Model must be fitted before labeling states")

        # Get hard assignments for training data
        X = features_df.values
        labels = self.gmm.predict(X)

        # Calculate statistics for each component
        component_stats = []
        for i in range(self.n_components):
            mask = labels == i
            if mask.sum() == 0:
                continue

            component_data = features_df[mask]
            stats = {
                "component": i,
                "mean_price_dev": component_data["price_deviation"].mean(),
                "mean_bb_width": component_data["bb_width"].mean(),
                "mean_atr_norm": component_data["atr_norm"].mean(),
                "mean_volume_change": component_data["volume_change"].mean(),
                "count": mask.sum(),
            }
            component_stats.append(stats)

        if len(component_stats) < self.n_components:
            warnings.warn("Some components have no assigned samples")

        # Sort by absolute price deviation (trend strength)
        component_stats.sort(key=lambda x: abs(x["mean_price_dev"]), reverse=True)

        # Label states
        self.state_labels = {}

        # Highest price deviation = Trend
        if len(component_stats) > 0:
            self.state_labels[component_stats[0]["component"]] = self.STATE_TREND

        # Highest ATR = Risk
        component_stats.sort(key=lambda x: x["mean_atr_norm"], reverse=True)
        for stats in component_stats:
            comp = stats["component"]
            if comp not in self.state_labels:
                self.state_labels[comp] = self.STATE_RISK
                break

        # Remaining = Oscillation
        for stats in component_stats:
            comp = stats["component"]
            if comp not in self.state_labels:
                self.state_labels[comp] = self.STATE_OSCILLATION

    def set_state_labels(self, labels: Dict[int, str]) -> None:
        """Manually set state labels for components

        Args:
            labels: Dictionary mapping component index to state name
        """
        self.state_labels = labels.copy()

    def predict_proba(self, features_df: pd.DataFrame) -> np.ndarray:
        """Predict state probabilities for given features

        Args:
            features_df: DataFrame with features

        Returns:
            Array of shape (n_samples, n_components) with probabilities
        """
        if not self.is_fitted or self.gmm is None:
            raise RuntimeError("Model must be fitted before prediction")

        X = features_df[self.feature_names].values
        return self.gmm.predict_proba(X)

    def predict(self, features_df: pd.DataFrame) -> np.ndarray:
        """Predict most likely state for given features

        Args:
            features_df: DataFrame with features

        Returns:
            Array of state indices
        """
        if not self.is_fitted or self.gmm is None:
            raise RuntimeError("Model must be fitted before prediction")

        X = features_df[self.feature_names].values
        return self.gmm.predict(X)

    def predict_state_labels(self, features_df: pd.DataFrame) -> List[str]:
        """Predict state labels for given features

        Args:
            features_df: DataFrame with features

        Returns:
            List of state label strings
        """
        state_indices = self.predict(features_df)
        return [self.state_labels.get(i, f"state_{i}") for i in state_indices]

    def get_state_probabilities(
        self,
        features_df: pd.DataFrame,
    ) -> Dict[str, np.ndarray]:
        """Get state probabilities with labels

        Args:
            features_df: DataFrame with features

        Returns:
            Dictionary mapping state labels to probability arrays
        """
        probs = self.predict_proba(features_df)
        result = {}

        for comp_idx, state_label in self.state_labels.items():
            result[state_label] = probs[:, comp_idx]

        return result

    def get_dominant_state(self, features_df: pd.DataFrame) -> Tuple[str, float]:
        """Get the dominant state and its probability for given features

        Args:
            features_df: DataFrame with single row of features

        Returns:
            Tuple of (state_label, probability)
        """
        if len(features_df) != 1:
            raise ValueError("Expected single row of features")

        probs = self.predict_proba(features_df)[0]
        dominant_idx = np.argmax(probs)
        dominant_prob = probs[dominant_idx]
        dominant_label = self.state_labels.get(
            dominant_idx, f"state_{dominant_idx}"
        )

        return dominant_label, dominant_prob

    def save(self, path: Optional[str] = None) -> None:
        """Save trained model to file

        Args:
            path: Path to save model. If None, uses self.model_path
        """
        if not self.is_fitted:
            raise RuntimeError("Model must be fitted before saving")

        save_path = path or self.model_path
        if save_path is None:
            raise ValueError("No model path specified")

        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)

        model_data = {
            "gmm": self.gmm,
            "state_labels": self.state_labels,
            "feature_names": self.feature_names,
            "n_components": self.n_components,
            "is_fitted": self.is_fitted,
        }

        with open(save_path, "wb") as f:
            pickle.dump(model_data, f)

    def load(self, path: Optional[str] = None) -> "GMMStateDetector":
        """Load trained model from file

        Args:
            path: Path to load model from. If None, uses self.model_path

        Returns:
            Self for method chaining
        """
        load_path = path or self.model_path
        if load_path is None:
            raise ValueError("No model path specified")

        with open(load_path, "rb") as f:
            model_data = pickle.load(f)

        self.gmm = model_data["gmm"]
        self.state_labels = model_data["state_labels"]
        self.feature_names = model_data["feature_names"]
        self.n_components = model_data["n_components"]
        self.is_fitted = model_data["is_fitted"]

        return self

    def get_model_info(self) -> Dict:
        """Get model information

        Returns:
            Dictionary with model info
        """
        info = {
            "n_components": self.n_components,
            "is_fitted": self.is_fitted,
            "state_labels": self.state_labels,
            "feature_names": self.feature_names,
        }

        if self.is_fitted and self.gmm is not None:
            info["converged"] = self.gmm.converged_
            info["n_iter"] = self.gmm.n_iter_
            info["log_likelihood"] = self.gmm.lower_bound_
            info["weights"] = self.gmm.weights_.tolist()

        return info
