/**
 * IGF v9.3 - Layer 1: Structural Metrics Engine
 * Measures concentration, volatility, entropy, AI boundary
 * Global Neutral Architecture
 */

import { MetricCategory, MetricResult } from './types';

/**
 * Structural Metrics Engine
 * 
 * Layer 1: Measures structural properties of governance system
 * - Authority concentration (Gini, Shannon)
 * - Policy weight volatility
 * - Governance entropy
 * - AI boundary integrity
 */
export class StructuralMetricsEngine {

  /**
   * Calculate authority concentration metrics
   * Uses Gini coefficient and Shannon entropy
   */
  calculateAuthorityConcentration(authorityDistribution: Record<string, number>): MetricResult {
    const values = Object.values(authorityDistribution);
    
    // Gini coefficient
    const gini = this.calculateGiniCoefficient(values);
    
    // Shannon entropy (normalized)
    const shannon = this.calculateShannonEntropy(values);
    
    // Herfindahl-Hirschman Index
    const hhi = this.calculateHHI(values);
    
    return {
      category: MetricCategory.CONCENTRATION,
      value: gini,
      interpretation: `Authority concentration: Gini=${gini.toFixed(3)}, Shannon=${shannon.toFixed(3)}, HHI=${hhi.toFixed(3)}`,
      components: {
        gini_coefficient: gini,
        shannon_entropy: shannon,
        hhi: hhi,
        num_actors: values.length
      }
    };
  }

  /**
   * Calculate Gini coefficient (0 = perfect equality, 1 = perfect inequality)
   */
  private calculateGiniCoefficient(values: number[]): number {
    if (values.length === 0) return 0;
    
    const sorted = [...values].sort((a, b) => a - b);
    const n = sorted.length;
    
    let numerator = 0;
    for (let i = 0; i < n; i++) {
      numerator += (i + 1) * sorted[i];
    }
    
    const denominator = n * sorted.reduce((sum, val) => sum + val, 0);
    
    if (denominator === 0) return 0;
    
    return (2 * numerator) / denominator - (n + 1) / n;
  }

  /**
   * Calculate normalized Shannon entropy
   */
  private calculateShannonEntropy(values: number[]): number {
    if (values.length === 0) return 0;
    
    const total = values.reduce((sum, val) => sum + val, 0);
    if (total === 0) return 0;
    
    const probabilities = values.map(v => v / total);
    const maxEntropy = Math.log2(values.length);
    
    let entropy = 0;
    for (const p of probabilities) {
      if (p > 0) {
        entropy -= p * Math.log2(p);
      }
    }
    
    // Normalize to 0-1
    return maxEntropy > 0 ? entropy / maxEntropy : 0;
  }

  /**
   * Calculate Herfindahl-Hirschman Index
   */
  private calculateHHI(values: number[]): number {
    const total = values.reduce((sum, val) => sum + val, 0);
    if (total === 0) return 0;
    
    const squares = values.map(v => Math.pow(v / total, 2));
    return squares.reduce((sum, val) => sum + val, 0);
  }

  /**
   * Calculate weight volatility (standard deviation of weight changes)
   */
  calculateWeightVolatility(weightHistory: number[]): MetricResult {
    if (weightHistory.length < 2) {
      return {
        category: MetricCategory.VOLATILITY,
        value: 0,
        interpretation: 'Insufficient data for volatility calculation',
        components: {}
      };
    }
    
    // Calculate changes between consecutive weights
    const changes: number[] = [];
    for (let i = 1; i < weightHistory.length; i++) {
      changes.push(Math.abs(weightHistory[i] - weightHistory[i - 1]));
    }
    
    const mean = changes.reduce((a, b) => a + b, 0) / changes.length;
    const variance = changes.reduce((sum, val) => sum + Math.pow(val - mean, 2), 0) / changes.length;
    const stdDev = Math.sqrt(variance);
    
    // Coefficient of variation
    const cv = mean > 0 ? stdDev / mean : 0;
    
    return {
      category: MetricCategory.VOLATILITY,
      value: stdDev,
      interpretation: `Weight volatility: StdDev=${stdDev.toFixed(4)}, CV=${cv.toFixed(4)}`,
      components: {
        standard_deviation: stdDev,
        coefficient_of_variation: cv,
        mean_change: mean,
        sample_size: weightHistory.length
      }
    };
  }

  /**
   * Calculate governance entropy (predictability of decisions)
   */
  calculateGovernanceEntropy(decisionOutcomes: string[]): MetricResult {
    if (decisionOutcomes.length === 0) {
      return {
        category: MetricCategory.ENTROPY,
        value: 0,
        interpretation: 'No decisions to analyze',
        components: {}
      };
    }
    
    // Count outcomes
    const counts = new Map<string, number>();
    for (const outcome of decisionOutcomes) {
      counts.set(outcome, (counts.get(outcome) || 0) + 1);
    }
    
    // Calculate Shannon entropy
    const total = decisionOutcomes.length;
    let entropy = 0;
    
    for (const count of counts.values()) {
      const p = count / total;
      if (p > 0) {
        entropy -= p * Math.log2(p);
      }
    }
    
    // Normalize
    const maxEntropy = Math.log2(counts.size || 1);
    const normalizedEntropy = maxEntropy > 0 ? entropy / maxEntropy : 0;
    
    return {
      category: MetricCategory.ENTROPY,
      value: normalizedEntropy,
      interpretation: `Governance entropy: ${normalizedEntropy.toFixed(3)} (${entropy.toFixed(3)} bits)`,
      components: {
        normalized_entropy: normalizedEntropy,
        raw_entropy: entropy,
        unique_outcomes: counts.size,
        total_decisions: total,
        outcome_distribution: Object.fromEntries(counts) as Record<string, number>
      }
    };
  }

  /**
   * Calculate AI boundary integrity
   * Measures how well AI decisions stay within defined boundaries
   */
  calculateAIBoundaryIntegrity(
    aiDecisions: Array<{ scope: string; risk_level: number }>,
    humanDecisions: Array<{ scope: string; approved: boolean }>
  ): MetricResult {
    if (aiDecisions.length === 0) {
      return {
        category: MetricCategory.AI_BOUNDARY,
        value: 1,
        interpretation: 'No AI decisions to analyze',
        components: {}
      };
    }
    
    // Count decisions within/outside scope
    const inScope = aiDecisions.filter(d => d.risk_level < 0.5).length;
    const outOfScope = aiDecisions.length - inScope;
    
    // Human override rate
    const humanReviewed = humanDecisions.length;
    const humanOverridden = humanDecisions.filter(d => !d.approved).length;
    const overrideRate = humanReviewed > 0 ? humanOverridden / humanReviewed : 0;
    
    // Boundary integrity score (inverse of out-of-scope + proper human oversight)
    const boundaryScore = (inScope / aiDecisions.length) * 0.7 + (1 - overrideRate) * 0.3;
    
    return {
      category: MetricCategory.AI_BOUNDARY,
      value: boundaryScore,
      interpretation: `AI boundary integrity: ${(boundaryScore * 100).toFixed(1)}%`,
      components: {
        boundary_score: boundaryScore,
        in_scope_decisions: inScope,
        out_of_scope_decisions: outOfScope,
        human_override_rate: overrideRate,
        total_ai_decisions: aiDecisions.length
      }
    };
  }

  /**
   * Calculate all metrics at once
   */
  calculateAllMetrics(params: {
    authorityDistribution?: Record<string, number>;
    weightHistory?: number[];
    decisionOutcomes?: string[];
    aiDecisions?: Array<{ scope: string; risk_level: number }>;
    humanDecisions?: Array<{ scope: string; approved: boolean }>;
  }): MetricResult[] {
    const results: MetricResult[] = [];
    
    if (params.authorityDistribution) {
      results.push(this.calculateAuthorityConcentration(params.authorityDistribution));
    }
    if (params.weightHistory) {
      results.push(this.calculateWeightVolatility(params.weightHistory));
    }
    if (params.decisionOutcomes) {
      results.push(this.calculateGovernanceEntropy(params.decisionOutcomes));
    }
    if (params.aiDecisions && params.humanDecisions) {
      results.push(this.calculateAIBoundaryIntegrity(params.aiDecisions, params.humanDecisions));
    }
    
    return results;
  }
}

export default StructuralMetricsEngine;
