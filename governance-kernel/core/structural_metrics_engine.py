"""
IGF v9.3 - Layer 1: Structural Metrics Engine
Culture-neutral metric collection for governance analysis
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from enum import Enum
import math
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)


class MetricCategory(Enum):
    """Categories of structural metrics"""
    CONCENTRATION = "concentration"
    VOLATILITY = "volatility"
    ENTROPY = "entropy"
    AI_BOUNDARY = "ai_boundary"


@dataclass
class MetricValue:
    """A single metric value with metadata"""
    name: str
    value: float
    timestamp: datetime
    category: MetricCategory
    unit: str = "ratio"  # ratio, count, days, etc.
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "value": self.value,
            "timestamp": self.timestamp.isoformat(),
            "category": self.category.value,
            "unit": self.unit
        }


@dataclass
class MetricsSnapshot:
    """Complete snapshot of structural metrics at a point in time"""
    timestamp: datetime
    metrics: Dict[str, MetricValue]
    
    def get_by_category(self, category: MetricCategory) -> Dict[str, MetricValue]:
        """Get all metrics in a specific category"""
        return {
            k: v for k, v in self.metrics.items() 
            if v.category == category
        }


class StructuralMetricsEngine:
    """
    Layer 1: Culture-neutral metric collection
    
    Measures only structural variables:
    - Concentration (authority distribution)
    - Volatility (weight/policy changes)
    - Entropy (governance decay indicators)
    - AI Boundary (AI authority metrics)
    """
    
    def __init__(self, audit_logger=None, metrics_store=None):
        self.audit_logger = audit_logger
        self.metrics_store = metrics_store or []
        self.metric_history: Dict[str, List[MetricValue]] = defaultdict(list)
        
    # ============================================
    # 1. CONCENTRATION METRICS
    # ============================================
    
    def calculate_shannon_diversity(self, distribution: Dict[str, float]) -> float:
        """
        Calculate Shannon Diversity Index for authority distribution
        
        H = -Σ(pi × ln(pi))
        
        Higher = more distributed (better)
        Lower = more concentrated (risk)
        """
        if not distribution:
            return 0.0
        
        # Normalize to ensure sum = 1
        total = sum(distribution.values())
        if total == 0:
            return 0.0
        
        normalized = {k: v/total for k, v in distribution.items()}
        
        # Calculate Shannon entropy
        shannon = 0.0
        for p in normalized.values():
            if p > 0:
                shannon -= p * math.log(p)
        
        return shannon
    
    def calculate_concentration_index(self, distribution: Dict[str, float]) -> float:
        """
        Calculate normalized concentration index (0-1)
        
        C = 1 - H / log(n)
        
        0 = perfectly distributed
        1 = completely concentrated
        """
        n = len(distribution)
        if n <= 1:
            return 1.0 if n == 1 else 0.0
        
        shannon = self.calculate_shannon_diversity(distribution)
        max_shannon = math.log(n)
        
        if max_shannon == 0:
            return 0.0
        
        concentration = 1 - (shannon / max_shannon)
        return max(0.0, min(1.0, concentration))
    
    def calculate_gini_coefficient(self, values: List[float]) -> float:
        """
        Calculate Gini coefficient for inequality measurement
        
        0 = perfect equality
        1 = perfect inequality
        """
        if not values or len(values) < 2:
            return 0.0
        
        n = len(values)
        sorted_values = sorted(values)
        
        # Gini formula
        cumsum = 0
        for i, val in enumerate(sorted_values, 1):
            cumsum += (2 * i - n - 1) * val
        
        mean_val = sum(values) / n
        if mean_val == 0:
            return 0.0
        
        gini = cumsum / (n * n * mean_val)
        return max(0.0, min(1.0, gini))
    
    def calculate_network_centrality_skew(self, 
                                         centrality_scores: Dict[str, float]) -> float:
        """
        Calculate skewness of network centrality distribution
        
        High skew = few nodes dominate network
        """
        if not centrality_scores:
            return 0.0
        
        values = list(centrality_scores.values())
        n = len(values)
        
        if n < 3:
            return 0.0
        
        mean_val = sum(values) / n
        
        # Calculate variance
        variance = sum((x - mean_val) ** 2 for x in values) / n
        std_dev = math.sqrt(variance) if variance > 0 else 0
        
        if std_dev == 0:
            return 0.0
        
        # Calculate skewness
        skewness = sum(((x - mean_val) / std_dev) ** 3 for x in values) / n
        
        # Normalize to 0-1 range (typical skewness range is -3 to 3)
        normalized_skew = (skewness + 3) / 6
        return max(0.0, min(1.0, normalized_skew))
    
    async def collect_concentration_metrics(self) -> Dict[str, MetricValue]:
        """
        Collect all concentration-related metrics
        """
        metrics = {}
        
        # Get authority distribution from audit log
        if self.audit_logger:
            authority_dist = await self._get_authority_distribution_from_logs()
            
            # Shannon diversity
            shannon = self.calculate_shannon_diversity(authority_dist)
            metrics["authority_shannon_diversity"] = MetricValue(
                name="authority_shannon_diversity",
                value=shannon,
                timestamp=datetime.utcnow(),
                category=MetricCategory.CONCENTRATION,
                unit="bits"
            )
            
            # Concentration index
            concentration = self.calculate_concentration_index(authority_dist)
            metrics["authority_concentration_index"] = MetricValue(
                name="authority_concentration_index",
                value=concentration,
                timestamp=datetime.utcnow(),
                category=MetricCategory.CONCENTRATION,
                unit="ratio"
            )
            
            # Gini coefficient
            gini = self.calculate_gini_coefficient(list(authority_dist.values()))
            metrics["authority_gini_coefficient"] = MetricValue(
                name="authority_gini_coefficient",
                value=gini,
                timestamp=datetime.utcnow(),
                category=MetricCategory.CONCENTRATION,
                unit="ratio"
            )
        
        return metrics
    
    # ============================================
    # 2. VOLATILITY METRICS
    # ============================================
    
    def calculate_drift_magnitude(self, 
                                 original: Dict[str, float],
                                 current: Dict[str, float]) -> float:
        """
        Calculate Euclidean distance between weight vectors
        
        D = ||W(t) - W(t-1)||
        """
        all_keys = set(original.keys()) | set(current.keys())
        
        squared_diff_sum = 0.0
        for key in all_keys:
            orig_val = original.get(key, 0.0)
            curr_val = current.get(key, 0.0)
            squared_diff_sum += (curr_val - orig_val) ** 2
        
        return math.sqrt(squared_diff_sum)
    
    def calculate_volatility(self, 
                            values: List[float], 
                            window_size: int = 30) -> float:
        """
        Calculate rolling volatility (standard deviation)
        """
        if len(values) < 2:
            return 0.0
        
        # Use last window_size values
        window = values[-window_size:] if len(values) > window_size else values
        
        mean_val = sum(window) / len(window)
        variance = sum((x - mean_val) ** 2 for x in window) / len(window)
        
        return math.sqrt(variance)
    
    async def collect_volatility_metrics(self) -> Dict[str, MetricValue]:
        """
        Collect all volatility-related metrics
        """
        metrics = {}
        
        # Get weight history
        if self.audit_logger:
            weight_history = await self._get_weight_history_from_logs()
            
            for weight_name, values in weight_history.items():
                if len(values) >= 2:
                    # Calculate drift from baseline
                    drift = abs(values[-1] - values[0])
                    metrics[f"weight_drift_{weight_name}"] = MetricValue(
                        name=f"weight_drift_{weight_name}",
                        value=drift,
                        timestamp=datetime.utcnow(),
                        category=MetricCategory.VOLATILITY,
                        unit="ratio"
                    )
                    
                    # Calculate volatility
                    if len(values) >= 5:
                        vol = self.calculate_volatility(values)
                        metrics[f"weight_volatility_{weight_name}"] = MetricValue(
                            name=f"weight_volatility_{weight_name}",
                            value=vol,
                            timestamp=datetime.utcnow(),
                            category=MetricCategory.VOLATILITY,
                            unit="ratio"
                        )
        
        return metrics
    
    # ============================================
    # 3. ENTROPY METRICS
    # ============================================
    
    async def calculate_override_ratio(self, 
                                       time_window: timedelta = timedelta(days=30)) -> float:
        """
        Calculate ratio of overrides to standard approvals
        """
        if not self.audit_logger:
            return 0.0
        
        # Get counts from audit log
        standard_count = await self.audit_logger.count_actions(
            action_type="standard_approved",
            time_window=time_window
        )
        
        override_count = await self.audit_logger.count_actions(
            action_type="override_approved",
            time_window=time_window
        )
        
        total = standard_count + override_count
        if total == 0:
            return 0.0
        
        return override_count / total
    
    async def calculate_bypass_frequency(self,
                                        time_window: timedelta = timedelta(days=30)) -> float:
        """
        Calculate frequency of governance bypass
        """
        if not self.audit_logger:
            return 0.0
        
        # Count bypass actions
        bypass_count = await self.audit_logger.count_actions(
            action_type="governance_bypassed",
            time_window=time_window
        )
        
        total_decisions = await self.audit_logger.count_actions(
            action_type="decision_made",
            time_window=time_window
        )
        
        if total_decisions == 0:
            return 0.0
        
        return bypass_count / total_decisions
    
    async def calculate_decision_latency_variance(self,
                                                   time_window: timedelta = timedelta(days=30)) -> float:
        """
        Calculate variance in decision-making time
        """
        if not self.audit_logger:
            return 0.0
        
        # Get decision latencies from audit log
        latencies = await self.audit_logger.get_decision_latencies(time_window)
        
        if len(latencies) < 2:
            return 0.0
        
        mean_latency = sum(latencies) / len(latencies)
        variance = sum((x - mean_latency) ** 2 for x in latencies) / len(latencies)
        
        # Normalize by mean to get coefficient of variation
        if mean_latency == 0:
            return 0.0
        
        cv = math.sqrt(variance) / mean_latency
        return min(1.0, cv)  # Cap at 1.0
    
    async def collect_entropy_metrics(self) -> Dict[str, MetricValue]:
        """
        Collect all entropy-related metrics
        """
        metrics = {}
        now = datetime.utcnow()
        
        # Override ratio
        override_ratio = await self.calculate_override_ratio()
        metrics["governance_override_ratio"] = MetricValue(
            name="governance_override_ratio",
            value=override_ratio,
            timestamp=now,
            category=MetricCategory.ENTROPY,
            unit="ratio"
        )
        
        # Bypass frequency
        bypass_freq = await self.calculate_bypass_frequency()
        metrics["governance_bypass_frequency"] = MetricValue(
            name="governance_bypass_frequency",
            value=bypass_freq,
            timestamp=now,
            category=MetricCategory.ENTROPY,
            unit="ratio"
        )
        
        # Decision latency variance
        latency_var = await self.calculate_decision_latency_variance()
        metrics["decision_latency_variance"] = MetricValue(
            name="decision_latency_variance",
            value=latency_var,
            timestamp=now,
            category=MetricCategory.ENTROPY,
            unit="ratio"
        )
        
        # Composite entropy score
        composite = (override_ratio + bypass_freq + latency_var) / 3
        metrics["composite_entropy_score"] = MetricValue(
            name="composite_entropy_score",
            value=composite,
            timestamp=now,
            category=MetricCategory.ENTROPY,
            unit="ratio"
        )
        
        return metrics
    
    # ============================================
    # 4. AI BOUNDARY METRICS
    # ============================================
    
    async def calculate_ai_delegation_level(self) -> float:
        """
        Calculate current AI delegation level (0-1)
        """
        if not self.audit_logger:
            return 0.0
        
        # Get AI decision ratio
        ai_decisions = await self.audit_logger.count_actions(
            action_type="ai_decision",
            time_window=timedelta(days=30)
        )
        
        total_decisions = await self.audit_logger.count_actions(
            action_type="decision_made",
            time_window=timedelta(days=30)
        )
        
        if total_decisions == 0:
            return 0.0
        
        return ai_decisions / total_decisions
    
    async def calculate_ai_escalation_velocity(self) -> float:
        """
        Calculate rate of change in AI authority level
        """
        # Get historical AI delegation levels
        history = self.metric_history.get("ai_delegation_level", [])
        
        if len(history) < 2:
            return 0.0
        
        # Calculate rate of change
        recent = history[-1].value
        previous = history[-5].value if len(history) >= 5 else history[0].value
        
        time_diff = (history[-1].timestamp - history[-5].timestamp).days if len(history) >= 5 else 30
        
        if time_diff == 0:
            return 0.0
        
        velocity = (recent - previous) / time_diff
        return velocity
    
    async def calculate_human_override_frequency(self) -> float:
        """
        Calculate frequency of human overrides of AI decisions
        """
        if not self.audit_logger:
            return 0.0
        
        ai_decisions = await self.audit_logger.count_actions(
            action_type="ai_decision",
            time_window=timedelta(days=30)
        )
        
        human_overrides = await self.audit_logger.count_actions(
            action_type="human_override_ai",
            time_window=timedelta(days=30)
        )
        
        if ai_decisions == 0:
            return 0.0
        
        return human_overrides / ai_decisions
    
    async def collect_ai_boundary_metrics(self) -> Dict[str, MetricValue]:
        """
        Collect all AI boundary-related metrics
        """
        metrics = {}
        now = datetime.utcnow()
        
        # AI delegation level
        delegation_level = await self.calculate_ai_delegation_level()
        metrics["ai_delegation_level"] = MetricValue(
            name="ai_delegation_level",
            value=delegation_level,
            timestamp=now,
            category=MetricCategory.AI_BOUNDARY,
            unit="ratio"
        )
        
        # AI escalation velocity
        escalation_vel = await self.calculate_ai_escalation_velocity()
        metrics["ai_escalation_velocity"] = MetricValue(
            name="ai_escalation_velocity",
            value=escalation_vel,
            timestamp=now,
            category=MetricCategory.AI_BOUNDARY,
            unit="ratio_per_day"
        )
        
        # Human override frequency
        override_freq = await self.calculate_human_override_frequency()
        metrics["human_override_frequency"] = MetricValue(
            name="human_override_frequency",
            value=override_freq,
            timestamp=now,
            category=MetricCategory.AI_BOUNDARY,
            unit="ratio"
        )
        
        return metrics
    
    # ============================================
    # COMPREHENSIVE COLLECTION
    # ============================================
    
    async def collect_all_metrics(self) -> MetricsSnapshot:
        """
        Collect all structural metrics
        """
        all_metrics = {}
        
        # Collect from each category
        concentration = await self.collect_concentration_metrics()
        all_metrics.update(concentration)
        
        volatility = await self.collect_volatility_metrics()
        all_metrics.update(volatility)
        
        entropy = await self.collect_entropy_metrics()
        all_metrics.update(entropy)
        
        ai_boundary = await self.collect_ai_boundary_metrics()
        all_metrics.update(ai_boundary)
        
        # Store in history
        for name, metric in all_metrics.items():
            self.metric_history[name].append(metric)
            # Keep only last 90 days
            cutoff = datetime.utcnow() - timedelta(days=90)
            self.metric_history[name] = [
                m for m in self.metric_history[name] 
                if m.timestamp > cutoff
            ]
        
        return MetricsSnapshot(
            timestamp=datetime.utcnow(),
            metrics=all_metrics
        )
    
    def get_metric_history(self, 
                          metric_name: str,
                          time_window: timedelta = timedelta(days=30)) -> List[MetricValue]:
        """
        Get historical values for a specific metric
        """
        if metric_name not in self.metric_history:
            return []
        
        cutoff = datetime.utcnow() - time_window
        return [
            m for m in self.metric_history[metric_name]
            if m.timestamp > cutoff
        ]
    
    # ============================================
    # HELPER METHODS (Integration with Audit Logger)
    # ============================================
    
    async def _get_authority_distribution_from_logs(self) -> Dict[str, float]:
        """Extract authority distribution from audit logs"""
        if not self.audit_logger:
            return {}
        
        # Query audit log for decision counts by actor
        # This is a placeholder - actual implementation depends on audit_logger interface
        try:
            distribution = await self.audit_logger.get_authority_distribution(
                time_window=timedelta(days=90)
            )
            return distribution
        except Exception as e:
            logger.error(f"Failed to get authority distribution: {e}")
            return {}
    
    async def _get_weight_history_from_logs(self) -> Dict[str, List[float]]:
        """Extract weight history from audit logs"""
        if not self.audit_logger:
            return {}
        
        try:
            history = await self.audit_logger.get_weight_history(
                time_window=timedelta(days=180)
            )
            return history
        except Exception as e:
            logger.error(f"Failed to get weight history: {e}")
            return {}
