# IGF v9.3 Usage Guide

## How to Use the Global Neutral Governance Framework

### Option A: TypeScript/JavaScript (Recommended for Node.js)

```
bash
# Navigate to project directory
cd universal-ai-agent-framework-v5.3

# Install dependencies
npm install
# or
yarn
```

```
typescript
// Import IGF modules
import { 
  ConstitutionalInvariants,
  StructuralMetricsEngine,
  AdaptiveBaselineEngine,
  CrossRiskFusionModel,
  OrganizationalPhaseClassifier,
  RedTeamSimulation,
  GovernanceResilienceIndex
} from './governance-kernel/src/igf';

// Example: Check constitutional invariants
const igf = new ConstitutionalInvariants();
const result = igf.checkAuthorityConcentration({
  user_A: 0.30,
  user_B: 0.25,
  user_C: 0.20,
  user_D: 0.15,
  user_E: 0.10
});
console.log(result);
```

### Option B: Python

```
bash
# Navigate to project directory
cd universal-ai-agent-framework-v5.3

# Install dependencies
pip install -e .
# or
poetry install
```

### 2. Quick Start - Using the Modules (Python)

#### Layer 0: Constitutional Invariants
```
python
from governance_kernel.core.constitutional_invariants import ConstitutionalInvariants

# Initialize with default constraints
igf = ConstitutionalInvariants()

# Check if an action violates constitutional constraints
result = igf.check_authority_concentration(0.65)  # 65% concentration
print(result)  # {'violated': True, 'constraint': 'MAX_AUTHORITY_CONCENTRATION', ...}
```

#### Layer 1: Structural Metrics
```
python
from governance_kernel.core.structural_metrics_engine import StructuralMetricsEngine

metrics = StructuralMetricsEngine()

# Calculate metrics from authority distribution
authority_dist = {
    "user_A": 0.30,
    "user_B": 0.25,
    "user_C": 0.20,
    "user_D": 0.15,
    "user_E": 0.10
}

result = metrics.calculate_all_metrics(authority_dist)
# Returns: {concentration_index, shannon_entropy, gini_coefficient, volatility, ...}
```

#### Layer 2: Adaptive Baseline (Anomaly Detection)
```
python
from governance_kernel.core.adaptive_baseline_engine import AdaptiveBaselineEngine, BaselineStats
from datetime import datetime

baseline = AdaptiveBaselineEngine()

# Add historical data points
for i in range(30):
    baseline.add_data_point(0.15 + (i * 0.001))  # Gradual trend

# Check new value against baseline
result = baseline.check_anomaly(0.25)  # Check if 0.25 is anomalous
print(result)  # {'is_anomaly': True, 'z_score': 3.2, ...}
```

#### Layer 3: Cross-Risk Fusion
```
python
from governance_kernel.core.cross_risk_fusion_model import CrossRiskFusionModel

fusion = CrossRiskFusionModel()

# Combine multiple risk signals
risks = {
    "authority_capture_risk": 0.7,
    "weight_manipulation_risk": 0.5,
    "entropy_risk": 0.4,
    "ai_expansion_risk": 0.6
}

result = fusion.calculate_meta_risk(risks)
# Returns: {meta_risk_score, correlation_pattern, recommended_actions}
```

#### Layer 4: Phase Classification
```
python
from governance_kernel.core.organizational_phase_classifier import OrganizationalPhaseClassifier, PhaseIndicators

classifier = OrganizationalPhaseClassifier()

# Classify current organizational phase
indicators = PhaseIndicators(
    override_rate=0.35,
    decision_velocity=2.5,
    emergency_frequency=0.08,
    external_indicators=["market_volatility", "regulatory_change"]
)

result = classifier.classify_phase(indicators)
print(result.current_phase)  # CRISIS, GROWTH, STABLE, etc.
```

#### Layer 5: Red Team Simulation
```
python
from governance_kernel.core.red_team_simulation import RedTeamSimulation, AttackIntensity

red_team = RedTeamSimulation()

# Create and run attack simulation
scenario = red_team.create_authority_capture_scenario(
    intensity=AttackIntensity.MEDIUM,
    duration_days=30
)

result = await red_team.run_simulation(scenario)
print(result.resilience_score)  # 0.0 - 1.0
```

#### Layer 6: Resilience Index
```
python
from governance_kernel.core.governance_resilience_index import GovernanceResilienceIndex

gri = GovernanceResilienceIndex()

# Calculate overall resilience
metrics = {
    "concentration_score": 0.7,
    "volatility_score": 0.3,
    "entropy_score": 0.5,
    "baseline_adherence": 0.8,
    "phase_stability": 0.9
}

result = gri.calculate_resilience_index(metrics)
# Returns: {overall_resilience, component_scores, recommendations}
```

### 3. API Usage

Start the API server:
```
bash
# Run the FastAPI server
uvicorn governance_kernel.api.igf_api:router --host 0.0.0.0 --port 8000
```

Available endpoints:
- `POST /igf/v1/metrics/calculate` - Calculate structural metrics
- `POST /igf/v1/baseline/check` - Check anomaly against baseline
- `POST /igf/v1/fusion/meta-risk` - Calculate meta risk
- `POST /igf/v1/phase/classify` - Classify organizational phase
- `POST /igf/v1/simulation/run` - Run red team simulation
- `GET /igf/v1/resilience/calculate` - Calculate resilience index

### 4. Database Migration

Apply v9.3 schema:
```
bash
# Run migration
psql -d your_database -f database/migrations/v9.2_to_v9.3.sql
```

### 5. Configuration

Edit `config/settings.py` to customize:
- Threshold values
- Baseline windows
- Sensitivity modifiers
- Alert levels

### 6. Integration with Existing v5.3

The IGF v9.3 modules integrate with existing infrastructure:
- Uses existing `AuditLogger` for logging
- Compatible with `PolicyRegistry` 
- Extends `GovernanceOSAPI`

```
python
from governance_kernel.core.constitutional_invariants import ConstitutionalInvariants
from governance_kernel.core.audit_logger import AuditLogger

# Integrate with existing audit logger
logger = AuditLogger()
igf = ConstitutionalInvariants(audit_logger=logger)
```

---

For more details, see `v9.2-ADVANCED-GOVERNANCE-CHALLENGES.md` and `tests/test_igf_v9_3.py`.

---

## TypeScript Usage Example (Node.js)

```
typescript
import {
  ConstitutionalInvariants,
  StructuralMetricsEngine,
  AdaptiveBaselineEngine,
  CrossRiskFusionModel,
  OrganizationalPhaseClassifier,
  RedTeamSimulation,
  GovernanceResilienceIndex,
  OrganizationalPhase,
  AttackIntensity
} from './governance-kernel/src/igf';

// Layer 0: Check constitutional invariants
const igf = new ConstitutionalInvariants();
const authorityDist = { user_A: 0.30, user_B: 0.25, user_C: 0.20, user_D: 0.15, user_E: 0.10 };
const concentrationResult = igf.checkAuthorityConcentration(authorityDist);
console.log('Concentration Check:', concentrationResult);

// Layer 1: Calculate structural metrics
const metrics = new StructuralMetricsEngine();
const metricResult = metrics.calculateAuthorityConcentration(authorityDist);
console.log('Metrics:', metricResult);

// Layer 2: Adaptive baseline
const baseline = new AdaptiveBaselineEngine();
for (let i = 0; i < 15; i++) {
  baseline.updateBaseline('authority_concentration', 0.15 + Math.random() * 0.01);
}
const anomalyCheck = baseline.checkThreshold('authority_concentration', 0.25);
console.log('Anomaly Check:', anomalyCheck);

// Layer 3: Cross-risk fusion
const fusion = new CrossRiskFusionModel();
const riskResult = fusion.calculateMetaRisk({
  authority_capture: { raw_score: 0.7, threshold: 0.7 },
  weight_manipulation: { raw_score: 0.5, threshold: 0.7 },
  entropy: { raw_score: 0.4, threshold: 0.7 },
  ai_expansion: { raw_score: 0.6, threshold: 0.7 }
});
console.log('Risk Fusion:', riskResult);

// Layer 4: Phase classification
const classifier = new OrganizationalPhaseClassifier();
const phaseResult = classifier.classifyPhase({
  override_rate: 0.35,
  decision_velocity: 2.5,
  emergency_frequency: 0.08,
  external_indicators: ['market_volatility']
});
console.log('Phase:', phaseResult);

// Layer 5: Red team simulation
const redTeam = new RedTeamSimulation();
const scenario = redTeam.createAuthorityCaptureScenario(AttackIntensity.MEDIUM, 30);
redTeam.runSimulation(scenario).then(result => {
  console.log('Simulation:', result);
});

// Layer 6: Resilience index
const gri = new GovernanceResilienceIndex();
const resilienceResult = gri.calculateResilienceIndex({
  constitutionalViolations: 1,
  authorityDistribution: authorityDist,
  baselineEstablished: true,
  zScoreVariance: 0.5,
  trendStability: 0.8,
  detectionRate: 0.85,
  falsePositiveRate: 0.1,
  responseTimeHours: 24,
  defensesAvailable: 5,
  defensesTriggered: 3,
  meanTimeToRecovery: 24,
  recoverySuccessRate: 0.9,
  backupSystemsAvailable: true,
  incidentPostMortemsCompleted: 5,
  totalIncidents: 10
});
console.log('Resilience:', resilienceResult);
```
