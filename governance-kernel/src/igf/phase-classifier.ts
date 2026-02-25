/**
 * IGF v9.3 - Layer 4: Organizational Phase Classifier
 * Adjusts sensitivity by phase
 * Global Neutral Architecture
 */

import { 
  OrganizationalPhase, 
  PhaseClassification, 
  PhaseIndicators 
} from './types';

/**
 * Layer 4: Organizational Phase Classifier
 * 
 * Detects organizational phase and adjusts governance sensitivity.
 * Phases: STABLE, GROWTH, CRISIS, TRANSITION, EXTERNAL_SHOCK
 */
export class OrganizationalPhaseClassifier {
  private phaseHistory: PhaseClassification[] = [];
  private readonly sensitivityModifiers: Record<OrganizationalPhase, number> = {
    [OrganizationalPhase.STABLE]: 1.0,
    [OrganizationalPhase.GROWTH]: 1.2,
    [OrganizationalPhase.CRISIS]: 1.5,
    [OrganizationalPhase.TRANSITION]: 0.8,
    [OrganizationalPhase.EXTERNAL_SHOCK]: 1.3
  };

  /**
   * Classify current organizational phase
   */
  classifyPhase(indicators: PhaseIndicators): PhaseClassification {
    // Priority 1: External shock
    if (indicators.external_indicators.length > 0) {
      return this.createClassification(
        OrganizationalPhase.EXTERNAL_SHOCK, 
        0.8, 
        indicators
      );
    }

    // Priority 2: Crisis
    if (indicators.override_rate > 0.5 || indicators.emergency_frequency > 0.1) {
      return this.createClassification(
        OrganizationalPhase.CRISIS, 
        this.calculateCrisisConfidence(indicators), 
        indicators
      );
    }

    // Priority 3: Growth
    if (indicators.decision_velocity > 2.0 && indicators.override_rate < 0.3) {
      return this.createClassification(
        OrganizationalPhase.GROWTH, 
        0.7, 
        indicators
      );
    }

    // Priority 4: Transition
    if (indicators.decision_velocity < 0.5 || 
        (indicators.organizational_changes && indicators.organizational_changes > 3)) {
      return this.createClassification(
        OrganizationalPhase.TRANSITION, 
        0.6, 
        indicators
      );
    }

    // Default: Stable
    return this.createClassification(
      OrganizationalPhase.STABLE, 
      0.9, 
      indicators
    );
  }

  private createClassification(
    phase: OrganizationalPhase, 
    confidence: number, 
    indicators: PhaseIndicators
  ): PhaseClassification {
    const classification: PhaseClassification = {
      current_phase: phase,
      confidence,
      indicators,
      recommended_sensitivity_modifier: this.sensitivityModifiers[phase]
    };
    
    this.phaseHistory.push(classification);
    return classification;
  }

  private calculateCrisisConfidence(indicators: PhaseIndicators): number {
    let confidence = 0.5;
    if (indicators.override_rate > 0.7) confidence += 0.3;
    if (indicators.emergency_frequency > 0.15) confidence += 0.2;
    return Math.min(1, confidence);
  }

  /**
   * Get phase-specific recommendations
   */
  getRecommendations(phase: OrganizationalPhase): string[] {
    const recommendations: Record<OrganizationalPhase, string[]> = {
      [OrganizationalPhase.STABLE]: [
        'Maintain standard governance monitoring',
        'Focus on preventive measures'
      ],
      [OrganizationalPhase.GROWTH]: [
        'Increase monitoring frequency',
        'Ensure governance scales with organization'
      ],
      [OrganizationalPhase.CRISIS]: [
        'Activate emergency protocols',
        'Daily risk monitoring',
        'Document all emergency decisions'
      ],
      [OrganizationalPhase.TRANSITION]: [
        'Enhanced monitoring during change',
        'Maintain oversight continuity'
      ],
      [OrganizationalPhase.EXTERNAL_SHOCK]: [
        'Monitor for opportunistic authority grabs',
        'Ensure governance not bypassed'
      ]
    };
    return recommendations[phase];
  }

  /**
   * Get phase trend
   */
  getPhaseTrend(days: number = 30): {
    mostCommon: OrganizationalPhase | null;
    stability: number;
    trend: string;
  } {
    if (this.phaseHistory.length === 0) {
      return { mostCommon: null, stability: 0, trend: 'unknown' };
    }

    const phaseCounts = new Map<OrganizationalPhase, number>();
    for (const p of this.phaseHistory) {
      phaseCounts.set(p.current_phase, (phaseCounts.get(p.current_phase) || 0) + 1);
    }

    let mostCommon = OrganizationalPhase.STABLE;
    let maxCount = 0;
    for (const [phase, count] of phaseCounts) {
      if (count > maxCount) {
        maxCount = count;
        mostCommon = phase;
      }
    }

    const stability = maxCount / this.phaseHistory.length;
    
    return {
      mostCommon,
      stability: Math.round(stability * 100) / 100,
      trend: stability > 0.7 ? 'stable' : 'volatile'
    };
  }
}

export default OrganizationalPhaseClassifier;
