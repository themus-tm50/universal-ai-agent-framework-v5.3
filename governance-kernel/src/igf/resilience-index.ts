/**
 * IGF v9.3 - Layer 6: Governance Resilience Index
 * Composite scoring across all dimensions
 * Global Neutral Architecture
 */

import { ResilienceDimension, ResilienceIndex } from './types';

/**
 * Layer 6: Governance Resilience Index
 * 
 * Calculates composite resilience score across 4 dimensions:
 * - Structural Stability
 * - Adaptive Capacity
 * - Defense Effectiveness
 * - Recovery Capability
 */
export class GovernanceResilienceIndex {
  private history: ResilienceIndex[] = [];

  /**
   * Calculate overall resilience index
   */
  calculateResilienceIndex(params: {
    // Structural
    constitutionalViolations: number;
    authorityDistribution: Record<string, number>;
    // Adaptive
    baselineEstablished: boolean;
    zScoreVariance: number;
    trendStability: number;
    // Defense
    detectionRate: number;
    falsePositiveRate: number;
    responseTimeHours: number;
    defensesAvailable: number;
    defensesTriggered: number;
    // Recovery
    meanTimeToRecovery: number;
    recoverySuccessRate: number;
    backupSystemsAvailable: boolean;
    incidentPostMortemsCompleted: number;
    totalIncidents: number;
  }): ResilienceIndex {
    
    // Calculate dimension scores (0-1, higher is better)
    const structuralScore = this.calculateStructuralScore(
      params.constitutionalViolations,
      params.authorityDistribution
    );
    
    const adaptiveScore = this.calculateAdaptiveScore(
      params.baselineEstablished,
      params.zScoreVariance,
      params.trendStability
    );
    
    const defenseScore = this.calculateDefenseScore(
      params.detectionRate,
      params.falsePositiveRate,
      params.responseTimeHours,
      params.defensesAvailable,
      params.defensesTriggered
    );
    
    const recoveryScore = this.calculateRecoveryScore(
      params.meanTimeToRecovery,
      params.recoverySuccessRate,
      params.backupSystemsAvailable,
      params.incidentPostMortemsCompleted,
      params.totalIncidents
    );

    // Weighted average (equal weights)
    const overallScore = (
      structuralScore * 0.25 +
      adaptiveScore * 0.25 +
      defenseScore * 0.25 +
      recoveryScore * 0.25
    );

    // Calculate confidence interval
    const variance = this.calculateVariance(
      structuralScore,
      adaptiveScore,
      defenseScore,
      recoveryScore
    );
    const confidenceInterval: [number, number] = [
      Math.max(0, overallScore - variance),
      Math.min(1, overallScore + variance)
    ];

    // Determine trend
    const trend = this.determineTrend();

    const index: ResilienceIndex = {
      overall_score: Math.round(overallScore * 1000) / 1000,
      dimension_scores: {
        [ResilienceDimension.STRUCTURAL_STABILITY]: Math.round(structuralScore * 1000) / 1000,
        [ResilienceDimension.ADAPTIVE_CAPACITY]: Math.round(adaptiveScore * 1000) / 1000,
        [ResilienceDimension.DEFENSE_EFFECTIVENESS]: Math.round(defenseScore * 1000) / 1000,
        [ResilienceDimension.RECOVERY_CAPABILITY]: Math.round(recoveryScore * 1000) / 1000
      },
      confidence_interval: [
        Math.round(confidenceInterval[0] * 1000) / 1000,
        Math.round(confidenceInterval[1] * 1000) / 1000
      ],
      trend,
      calculated_at: new Date()
    };

    this.history.push(index);
    return index;
  }

  private calculateStructuralScore(
    violations: number,
    distribution: Record<string, number>
  ): number {
    // More violations = lower score
    const violationPenalty = Math.min(0.5, violations * 0.1);
    
    // Check concentration
    const maxShare = Math.max(...Object.values(distribution), 0);
    const concentrationPenalty = maxShare > 0.4 ? (maxShare - 0.4) * 2 : 0;
    
    return Math.max(0, 1 - violationPenalty - concentrationPenalty);
  }

  private calculateAdaptiveScore(
    established: boolean,
    variance: number,
    stability: number
  ): number {
    let score = 0;
    
    // Baseline established contributes 40%
    if (established) score += 0.4;
    
    // Low variance contributes 30%
    const varianceScore = Math.max(0, 1 - variance);
    score += varianceScore * 0.3;
    
    // Stability contributes 30%
    score += stability * 0.3;
    
    return score;
  }

  private calculateDefenseScore(
    detectionRate: number,
    falsePositiveRate: number,
    responseTime: number,
    available: number,
    triggered: number
  ): number {
    let score = 0;
    
    // Detection rate 40%
    score += detectionRate * 0.4;
    
    // Low false positive 20%
    score += (1 - falsePositiveRate) * 0.2;
    
    // Fast response 20% (response < 24h = full)
    const responseScore = Math.max(0, 1 - (responseTime / 48));
    score += responseScore * 0.2;
    
    // Active defenses 20%
    const defenseActivity = available > 0 ? triggered / available : 0;
    score += defenseActivity * 0.2;
    
    return score;
  }

  private calculateRecoveryScore(
    mttRecovery: number,
    successRate: number,
    backupAvailable: boolean,
    postMortems: number,
    incidents: number
  ): number {
    let score = 0;
    
    // Fast recovery 30%
    const recoverySpeed = Math.max(0, 1 - (mttRecovery / 72)); // 72h = full score
    score += recoverySpeed * 0.3;
    
    // Success rate 30%
    score += successRate * 0.3;
    
    // Backup available 20%
    if (backupAvailable) score += 0.2;
    
    // Learning from incidents 20%
    const learningRate = incidents > 0 ? postMortems / incidents : 1;
    score += learningRate * 0.2;
    
    return score;
  }

  private calculateVariance(...scores: number[]): number {
    if (scores.length === 0) return 0;
    const mean = scores.reduce((a, b) => a + b, 0) / scores.length;
    const variance = scores.reduce((sum, s) => sum + Math.pow(s - mean, 2), 0) / scores.length;
    return Math.sqrt(variance);
  }

  private determineTrend(): 'improving' | 'stable' | 'declining' {
    if (this.history.length < 3) return 'stable';
    
    const recent = this.history.slice(-3);
    const scores = recent.map(r => r.overall_score);
    
    if (scores[2] > scores[0] + 0.1) return 'improving';
    if (scores[2] < scores[0] - 0.1) return 'declining';
    return 'stable';
  }

  /**
   * Get resilience assessment
   */
  getAssessment(index: ResilienceIndex): string {
    if (index.overall_score >= 0.8) {
      return 'EXCELLENT: Governance system highly resilient';
    } else if (index.overall_score >= 0.6) {
      return 'GOOD: Governance system adequately resilient';
    } else if (index.overall_score >= 0.4) {
      return 'MODERATE: Governance system needs improvement';
    } else if (index.overall_score >= 0.2) {
      return 'POOR: Governance system requires immediate attention';
    }
    return 'CRITICAL: Governance system at high risk';
  }

  /**
   * Get historical trend
   */
  getHistoricalTrend(days: number = 30): ResilienceIndex[] {
    const cutoff = new Date(Date.now() - days * 24 * 60 * 60 * 1000);
    return this.history.filter(r => r.calculated_at > cutoff);
  }
}

export default GovernanceResilienceIndex;
