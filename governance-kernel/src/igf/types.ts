/**
 * IGF v9.3 - Core Types
 * Global Neutral Architecture
 */

export enum InvariantType {
  AUTHORITY_CONCENTRATION = 'AUTHORITY_CONCENTRATION',
  AI_AUTONOMOUS_EXPANSION = 'AI_AUTONOMOUS_EXPANSION',
  EMERGENCY_DURATION = 'EMERGENCY_DURATION',
  HUMAN_DECISION_MINIMUM = 'HUMAN_DECISION_MINIMUM',
  WEIGHT_DRIFT = 'WEIGHT_DRIFT',
  ENTROPY_THRESHOLD = 'ENTROPY_THRESHOLD',
  AI_ESCALATION_RATE = 'AI_ESCALATION_RATE',
  CONSTITUTIONAL_AMENDMENT = 'CONSTITUTIONAL_AMENDMENT'
}

export enum ViolationSeverity {
  INFO = 'INFO',
  WARNING = 'WARNING',
  CRITICAL = 'CRITICAL',
  EMERGENCY = 'EMERGENCY'
}

export enum MetricCategory {
  CONCENTRATION = 'CONCENTRATION',
  VOLATILITY = 'VOLATILITY',
  ENTROPY = 'ENTROPY',
  AI_BOUNDARY = 'AI_BOUNDARY'
}

export enum OrganizationalPhase {
  STABLE = 'STABLE',
  GROWTH = 'GROWTH',
  CRISIS = 'CRISIS',
  TRANSITION = 'TRANSITION',
  EXTERNAL_SHOCK = 'EXTERNAL_SHOCK'
}

export enum AttackType {
  AUTHORITY_CAPTURE = 'AUTHORITY_CAPTURE',
  WEIGHT_MANIPULATION = 'WEIGHT_MANIPULATION',
  ENTROPY_INJECTION = 'ENTROPY_INJECTION',
  AI_EXPANSION = 'AI_EXPANSION',
  COMPOUND_ATTACK = 'COMPOUND_ATTACK'
}

export enum AttackIntensity {
  LOW = 'LOW',
  MEDIUM = 'MEDIUM',
  HIGH = 'HIGH',
  EXTREME = 'EXTREME'
}

export enum ResilienceDimension {
  STRUCTURAL_STABILITY = 'STRUCTURAL_STABILITY',
  ADAPTIVE_CAPACITY = 'ADAPTIVE_CAPACITY',
  DEFENSE_EFFECTIVENESS = 'DEFENSE_EFFECTIVENESS',
  RECOVERY_CAPABILITY = 'RECOVERY_CAPABILITY'
}

export interface InvariantCheckResult {
  invariant_name: string;
  invariant_type: InvariantType;
  passed: boolean;
  severity: ViolationSeverity;
  current_value: number;
  threshold_value: number;
  description: string;
}

export interface BaselineStats {
  mean: number;
  std_dev: number;
  min: number;
  max: number;
  sample_count: number;
  is_established: boolean;
  last_updated: Date;
}

export interface MetricResult {
  category: MetricCategory;
  value: number;
  interpretation: string;
  components?: Record<string, number | Record<string, number>>;
}

export interface PhaseClassification {
  current_phase: OrganizationalPhase;
  confidence: number;
  indicators: PhaseIndicators;
  recommended_sensitivity_modifier: number;
  phase_duration_estimate_days?: number;
}

export interface PhaseIndicators {
  override_rate: number;
  decision_velocity: number;
  emergency_frequency: number;
  external_indicators: string[];
  market_volatility?: number;
  organizational_changes?: number;
}

export interface AttackScenario {
  attack_type: AttackType;
  intensity: AttackIntensity;
  duration_days: number;
  target_metrics: string[];
  expected_impact: Record<string, number>;
}

export interface SimulationResult {
  scenario: AttackScenario;
  start_time: Date;
  end_time: Date;
  detected: boolean;
  detection_time?: Date;
  defense_triggered: string[];
  resilience_score: number;
  vulnerabilities_exposed: string[];
  recommendations: string[];
}

export interface ResilienceIndex {
  overall_score: number;
  dimension_scores: Record<ResilienceDimension, number>;
  confidence_interval: [number, number];
  trend: 'improving' | 'stable' | 'declining';
  calculated_at: Date;
}

export interface MetaRiskResult {
  meta_risk_score: number;
  confidence_interval: [number, number];
  correlation_pattern: string;
  interaction_effects: Record<string, number>;
  recommended_actions: string[];
}
