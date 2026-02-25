"""
IGF v9.3 - Layer 2: Adaptive Baseline Engine
Learns organization's own baseline using z-score, not fixed thresholds
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
import math
import logging
from collections import deque

logger = logging.getLogger(__name__)


@dataclass
class BaselineStats:
    """Statistical baseline for a metric"""
    metric_name: str
    mean: float
    std_dev: float
    sample_count: int
    window_start: datetime
    window_end: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "metric_name": self.metric_name,
            "mean": self.mean,
            "std_dev": self.std_dev,
            "sample_count": self.sample_count,
            "window_start": self.window_start.isoformat(),
            "window_end": self.window_end.isoformat()
        }


@dataclass
class ZScoreResult:
    """Result of z-score calculation"""
    metric_name: str
    current_value: float
    z_score: float
    baseline_mean: float
    baseline_std: float
    is_anomaly: bool
    threshold: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "metric_name": self.metric_name,
            "current_value": self.current_value,
            "z_score": self.z_score,
            "baseline_mean": self.baseline_mean,
            "baseline_std": self.baseline_std,
            "is_anomaly": self.is_anomaly,
            "threshold": self.threshold
        }


class AdaptiveBaselineEngine:
    """
    Layer 2: Adaptive Baseline Engine
    
    Learns organization's own baseline using statistical methods.
    Uses z-score to detect anomalies based on institutional history,
    not fixed global thresholds.
    
    Key principle: Global neutrality - we measure deviation from
    organization's own history, not from another culture or fixed standard.
    """
    
    def __init__(self, 
                 default_window_days: int = 90,
                 min_samples: int = 10,
                 default_threshold: float = 2.0):
        """
        Initialize adaptive baseline engine
        
        Args:
            default_window_days: Default rolling window for baseline calculation
            min_samples: Minimum samples required for valid baseline
            default_threshold: Default z-score threshold for anomaly detection
        """
        self.default_window_days = default_window_days
        self.min_samples = min_samples
        self.default_threshold = default_threshold
        
        # Store historical values for each metric
        self.metric_history: Dict[str, deque] = {}
        self.baselines: Dict[str, BaselineStats] = {}
        
    # ============================================
    # BASELINE CALCULATION
    # ============================================
    
    def add_metric_value(self, 
                        metric_name: str, 
                        value: float,
                        timestamp: Optional[datetime] = None):
        """
        Add a new metric value to history
        
        Args:
            metric_name: Name of the metric
            value: Metric value
            timestamp: Optional timestamp (defaults to now)
        """
        if timestamp is None:
            timestamp = datetime.utcnow()
        
        if metric_name not in self.metric_history:
            self.metric_history[metric_name] = deque(maxlen=1000)  # Keep last 1000 values
        
        self.metric_history[metric_name].append({
            "value": value,
            "timestamp": timestamp
        })
        
        # Recalculate baseline if we have enough samples
        if len(self.metric_history[metric_name]) >= self.min_samples:
            self._recalculate_baseline(metric_name)
    
    def _recalculate_baseline(self, metric_name: str):
        """
        Recalculate baseline statistics for a metric
        """
        if metric_name not in self.metric_history:
            return
        
        history = list(self.metric_history[metric_name])
        
        # Filter to window period
        cutoff = datetime.utcnow() - timedelta(days=self.default_window_days)
        recent_values = [
            h["value"] for h in history 
            if h["timestamp"] > cutoff
        ]
        
        if len(recent_values) < self.min_samples:
            return
        
        # Calculate statistics
        mean_val = sum(recent_values) / len(recent_values)
        
        # Calculate standard deviation
        variance = sum((x - mean_val) ** 2 for x in recent_values) / len(recent_values)
        std_dev = math.sqrt(variance)
        
        self.baselines[metric_name] = BaselineStats(
            metric_name=metric_name,
            mean=mean_val,
            std_dev=std_dev,
            sample_count=len(recent_values),
            window_start=cutoff,
            window_end=datetime.utcnow()
        )
        
        logger.debug(f"Recalculated baseline for {metric_name}: "
                    f"mean={mean_val:.4f}, std={std_dev:.4f}")
    
    def get_baseline(self, metric_name: str) -> Optional[BaselineStats]:
        """
        Get current baseline for a metric
        """
        return self.baselines.get(metric_name)
    
    # ============================================
    # Z-SCORE CALCULATION
    # ============================================
    
    def calculate_z_score(self, 
                         metric_name: str, 
                         current_value: float) -> Optional[ZScoreResult]:
        """
        Calculate z-score: deviation from institutional history
        
        z = (current - baseline) / std_dev
        
        This ensures global neutrality - we measure deviation from
        organization's own history, not from another culture.
        
        Args:
            metric_name: Name of the metric
            current_value: Current metric value
            
        Returns:
            ZScoreResult with z-score and anomaly status
        """
        baseline = self.get_baseline(metric_name)
        
        if baseline is None or baseline.std_dev == 0:
            # No valid baseline yet
            return ZScoreResult(
                metric_name=metric_name,
                current_value=current_value,
                z_score=0.0,
                baseline_mean=0.0,
                baseline_std=0.0,
                is_anomaly=False,
                threshold=self.default_threshold
            )
        
        # Calculate z-score
        z_score = (current_value - baseline.mean) / baseline.std_dev
        
        # Determine if anomaly
        is_anomaly = abs(z_score) > self.default_threshold
        
        return ZScoreResult(
            metric_name=metric_name,
            current_value=current_value,
            z_score=z_score,
            baseline_mean=baseline.mean,
            baseline_std=baseline.std_dev,
            is_anomaly=is_anomaly,
            threshold=self.default_threshold
        )
    
    def is_anomaly(self, 
                   metric_name: str, 
                   current_value: float,
                   custom_threshold: Optional[float] = None) -> bool:
        """
        Check if current value is anomalous based on baseline
        
        Args:
            metric_name: Name of the metric
            current_value: Current metric value
            custom_threshold: Optional custom z-score threshold
            
        Returns:
            True if anomaly detected
        """
        threshold = custom_threshold or self.default_threshold
        result = self.calculate_z_score(metric_name, current_value)
        
        if result is None:
            return False
        
        return abs(result.z_score) > threshold
    
    # ============================================
    # ADAPTIVE THRESHOLDS
    # ============================================
    
    def get_adaptive_threshold(self, 
                               metric_name: str,
                               sensitivity: str = "normal") -> float:
        """
        Get adaptive threshold based on metric volatility
        
        Args:
            metric_name: Name of the metric
            sensitivity: "low", "normal", or "high"
            
        Returns:
            Adaptive threshold value
        """
        baseline = self.get_baseline(metric_name)
        
        if baseline is None:
            return self.default_threshold
        
        # Adjust threshold based on metric's natural volatility
        # High volatility metrics need higher thresholds to avoid false positives
        cv = baseline.std_dev / baseline.mean if baseline.mean != 0 else 1.0
        
        # Base threshold modifiers
        sensitivity_modifiers = {
            "low": 3.0,      # Very conservative
            "normal": 2.0,   # Standard
            "high": 1.5      # Sensitive
        }
        
        base_threshold = sensitivity_modifiers.get(sensitivity, 2.0)
        
        # Adjust for coefficient of variation
        # High CV = more volatile = higher threshold needed
        if cv > 0.5:  # High volatility
            adjusted_threshold = base_threshold * 1.5
        elif cv > 0.3:  # Medium volatility
            adjusted_threshold = base_threshold * 1.2
        else:  # Low volatility
            adjusted_threshold = base_threshold
        
        return adjusted_threshold
    
    # ============================================
    # TREND DETECTION
    # ============================================
    
    def detect_trend(self, 
                     metric_name: str,
                     window_size: int = 7) -> Dict[str, Any]:
        """
        Detect trend direction and magnitude
        
        Args:
            metric_name: Name of the metric
            window_size: Number of recent samples to analyze
            
        Returns:
            Trend analysis result
        """
        if metric_name not in self.metric_history:
            return {
                "metric_name": metric_name,
                "trend_direction": "unknown",
                "trend_magnitude": 0.0,
                "confidence": 0.0
            }
        
        history = list(self.metric_history[metric_name])
        
        if len(history) < window_size:
            return {
                "metric_name": metric_name,
                "trend_direction": "insufficient_data",
                "trend_magnitude": 0.0,
                "confidence": 0.0
            }
        
        # Get recent window
        recent = history[-window_size:]
        values = [h["value"] for h in recent]
        
        # Simple linear regression
        n = len(values)
        x_mean = (n - 1) / 2
        y_mean = sum(values) / n
        
        numerator = sum((i - x_mean) * (v - y_mean) for i, v in enumerate(values))
        denominator = sum((i - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            slope = 0
        else:
            slope = numerator / denominator
        
        # Determine direction
        if abs(slope) < 0.001:
            direction = "stable"
        elif slope > 0:
            direction = "increasing"
        else:
            direction = "decreasing"
        
        # Calculate confidence (R-squared approximation)
        ss_res = sum((v - (y_mean + slope * (i - x_mean))) ** 2 for i, v in enumerate(values))
        ss_tot = sum((v - y_mean) ** 2 for v in values)
        
        if ss_tot == 0:
            r_squared = 1.0
        else:
            r_squared = 1 - (ss_res / ss_tot)
        
        return {
            "metric_name": metric_name,
            "trend_direction": direction,
            "trend_magnitude": abs(slope),
            "trend_slope": slope,
            "confidence": max(0.0, min(1.0, r_squared)),
            "window_size": window_size
        }
    
    # ============================================
    # BATCH PROCESSING
    # ============================================
    
    def process_metrics_batch(self, 
                              metrics: Dict[str, float]) -> Dict[str, ZScoreResult]:
        """
        Process multiple metrics and calculate z-scores
        
        Args:
            metrics: Dict mapping metric names to current values
            
        Returns:
            Dict mapping metric names to ZScoreResults
        """
        results = {}
        
        for metric_name, value in metrics.items():
            # Add to history
            self.add_metric_value(metric_name, value)
            
            # Calculate z-score
            result = self.calculate_z_score(metric_name, value)
            if result:
                results[metric_name] = result
        
        return results
    
    def get_anomaly_summary(self) -> Dict[str, Any]:
        """
        Get summary of all current anomalies
        """
        anomalies = []
        
        for metric_name in self.metric_history.keys():
            if metric_name in self.baselines:
                # Get most recent value
                recent = list(self.metric_history[metric_name])[-1]
                result = self.calculate_z_score(metric_name, recent["value"])
                
                if result and result.is_anomaly:
                    anomalies.append({
                        "metric_name": metric_name,
                        "current_value": result.current_value,
                        "z_score": result.z_score,
                        "severity": "high" if abs(result.z_score) > 3 else "medium"
                    })
        
        return {
            "total_metrics_tracked": len(self.metric_history),
            "baselines_established": len(self.baselines),
            "current_anomalies": len(anomalies),
            "anomalies": anomalies,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    # ============================================
    # PERSISTENCE
    # ============================================
    
    def export_baselines(self) -> Dict[str, Any]:
        """
        Export all baselines for persistence
        """
        return {
            metric_name: baseline.to_dict()
            for metric_name, baseline in self.baselines.items()
        }
    
    def import_baselines(self, baselines_data: Dict[str, Any]):
        """
        Import baselines from persisted data
        """
        for metric_name, data in baselines_data.items():
            self.baselines[metric_name] = BaselineStats(
                metric_name=data["metric_name"],
                mean=data["mean"],
                std_dev=data["std_dev"],
                sample_count=data["sample_count"],
                window_start=datetime.fromisoformat(data["window_start"]),
                window_end=datetime.fromisoformat(data["window_end"])
            )
