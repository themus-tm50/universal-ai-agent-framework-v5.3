/**
 * IGF v9.3 - Layer 3: Cross-Risk Fusion Model
 * Probabilistic risk fusion with interaction terms
 * Global Neutral Architecture
 */

import { MetaRiskResult } from './types';

/**
 * Layer 3: Cross-Risk Fusion Model
 * 
 * Combines multiple risk dimensions with interaction terms.
 * Uses probabilistic approach with correlation detection.
 */
export class CrossRiskFusionModel {
  
  /**
   * Calculate meta-risk from multiple dimensions
   */
  calculateMetaRisk(
    dimensions: Record<string, {
      raw_score: number;
      normalized_score?: number;
      weight?: number;
      threshold?: number;
    }>
  ): MetaRiskResult {
    const dimensionNames = Object.keys(dimensions);
    
    if (dimensionNames.length === 0) {
      return {
        meta_risk_score: 0,
        confidence_interval: [0, 0],
        correlation_pattern: 'none',
        interaction_effects: {},
        recommended_actions: []
      };
    }

    // Normalize scores if not provided
    for (const name of dimensionNames) {
      const dim = dimensions[name];
      if (dim.normalized_score === undefined) {
        dim.normalized_score = this.normalizeScore(dim.raw_score, dim.threshold || 0.7);
      }
      if (dim.weight === undefined) {
        dim.weight = 1.0 / dimensionNames.length;
      }
    }

    // Calculate weighted average
    let weightedSum = 0;
    let totalWeight = 0;
    for (const name of dimensionNames) {
      const dim = dimensions[name];
      weightedSum += dim.normalized_score! * dim.weight!;
      totalWeight += dim.weight!;
    }
    const baseRisk = weightedSum / totalWeight;

    // Calculate interaction effects
    const interactionEffects = this.calculateInteractionEffects(dimensions);
    
    // Apply interaction boost/penalty
    let interactionBoost = 0;
    for (const effect of Object.values(interactionEffects)) {
      interactionBoost += effect;
    }
    
    const metaRisk = Math.min(1, Math.max(0, baseRisk + interactionBoost * 0.2));

    // Determine correlation pattern
    const correlationPattern = this.detectCorrelationPattern(dimensions);

    // Calculate confidence interval
    const confidenceInterval = this.calculateConfidenceInterval(
      metaRisk, 
      dimensionNames.length
    );

    // Generate recommendations
    const recommendations = this.generateRecommendations(
      metaRisk, 
      dimensions, 
      correlationPattern
    );

    return {
      meta_risk_score: Math.round(metaRisk * 1000) / 1000,
      confidence_interval: [
        Math.round(confidenceInterval[0] * 1000) / 1000,
        Math.round(confidenceInterval[1] * 1000) / 1000
      ],
      correlation_pattern: correlationPattern,
      interaction_effects: interactionEffects,
      recommended_actions: recommendations
    };
  }

  /**
   * Normalize score to 0-1 range
   */
  private normalizeScore(raw: number, threshold: number): number {
    if (threshold <= 0) return Math.min(1, Math.max(0, raw));
    return Math.min(1, Math.max(0, raw / threshold));
  }

  /**
   * Calculate interaction effects between dimensions
   */
  private calculateInteractionEffects(
    dimensions: Record<string, { normalized_score?: number }>
  ): Record<string, number> {
    const effects: Record<string, number> = {};
    const names = Object.keys(dimensions);

    // Check for compounding risks
    const highRiskDims = names.filter(
      n => (dimensions[n].normalized_score || 0) > 0.7
    );
    
    if (highRiskDims.length >= 2) {
      // Multiple high risks compound
      effects.compounding_risk = (highRiskDims.length - 1) * 0.1;
    }

    // Check for cascade potential (authority + entropy)
    if (
      (dimensions['authority_capture']?.normalized_score || 0) > 0.5 &&
      (dimensions['entropy']?.normalized_score || 0) > 0.5
    ) {
      effects.cascade_risk = 0.15;
    }

    // Check for AI-specific risks
    if (
      (dimensions['ai_expansion']?.normalized_score || 0) > 0.6 &&
      (dimensions['human_oversight']?.normalized_score || 0) < 0.4
    ) {
      effects.ai_governance_gap = 0.2;
    }

    return effects;
  }

  /**
   * Detect correlation pattern between risk dimensions
   */
  private detectCorrelationPattern(
    dimensions: Record<string, { normalized_score?: number }>
  ): string {
    const scores = Object.values(dimensions)
      .map(d => d.normalized_score || 0)
      .filter(s => s > 0);

    if (scores.length < 2) return 'insufficient_data';

    // Check for high correlation (all similar)
    const mean = scores.reduce((a, b) => a + b, 0) / scores.length;
    const variance = scores.reduce((sum, s) => sum + Math.pow(s - mean, 2), 0) / scores.length;
    
    if (variance < 0.02) return 'highly_correlated';
    if (variance < 0.1) return 'moderately_correlated';
    
    // Check for bipolar (some high, some low)
    const high = scores.filter(s => s > 0.6).length;
    const low = scores.filter(s => s < 0.3).length;
    
    if (high > 0 && low > 0 && high + low === scores.length) {
      return 'bipolar';
    }

    return 'diverse';
  }

  /**
   * Calculate confidence interval
   */
  private calculateConfidenceInterval(
    metaRisk: number, 
    numDimensions: number
  ): [number, number] {
    // More dimensions = narrower confidence interval
    const uncertainty = 0.1 / Math.sqrt(numDimensions);
    return [
      Math.max(0, metaRisk - uncertainty),
      Math.min(1, metaRisk + uncertainty)
    ];
  }

  /**
   * Generate recommendations based on risk analysis
   */
  private generateRecommendations(
    metaRisk: number,
    dimensions: Record<string, { normalized_score?: number; raw_score?: number }>,
    pattern: string
  ): string[] {
    const recommendations: string[] = [];

    if (metaRisk > 0.8) {
      recommendations.push('CRITICAL: Immediate governance intervention required');
    } else if (metaRisk > 0.6) {
      recommendations.push('HIGH: Enhanced monitoring and active mitigation');
    }

    if (pattern === 'highly_correlated') {
      recommendations.push('Systemic risk detected - check root cause');
    } else if (pattern === 'bipolar') {
      recommendations.push('Inconsistent risk profile - review risk classification');
    }

    // Dimension-specific recommendations
    for (const [name, dim] of Object.entries(dimensions)) {
      if ((dim.normalized_score || 0) > 0.8) {
        const action = this.getDimensionRecommendation(name);
        if (action) recommendations.push(action);
      }
    }

    return recommendations;
  }

  /**
   * Get dimension-specific recommendation
   */
  private getDimensionRecommendation(dimension: string): string | null {
    const recommendations: Record<string, string> = {
      authority_capture: 'AUTHORITY: Review decision-making distribution',
      weight_manipulation: 'WEIGHTS: Audit policy changes',
      entropy: 'ENTROPY: Strengthen governance processes',
      ai_expansion: 'AI: Reassert human authority boundaries',
      human_oversight: 'OVERSIGHT: Increase human review rate'
    };
    return recommendations[dimension] || null;
  }
}

export default CrossRiskFusionModel;
