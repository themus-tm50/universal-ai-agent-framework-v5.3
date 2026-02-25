/**
 * IGF v9.3 - Layer 2: Adaptive Baseline Engine
 * Z-score based anomaly detection
 * Global Neutral Architecture
 */

import { BaselineStats } from './types';

/**
 * Layer 2: Adaptive Baseline Engine
 * 
 * Learns from institutional history to establish normal ranges.
 * Uses z-score based anomaly detection (non-normative).
 */
export class AdaptiveBaselineEngine {
  private baselines: Map<string, BaselineStats> = new Map();
  private dataPoints: Map<string, number[]> = new Map();
  private readonly minSamples = 10;
  private readonly zScoreThreshold = 3.0;

  /**
   * Update baseline with new observation
   */
  updateBaseline(metricName: string, value: number): BaselineStats {
    // Get or create data points array
    let points = this.dataPoints.get(metricName);
    if (!points) {
      points = [];
      this.dataPoints.set(metricName, points);
    }
    
    points.push(value);
    
    // Keep only last 1000 points
    if (points.length > 1000) {
      points = points.slice(-1000);
      this.dataPoints.set(metricName, points);
    }
    
    // Calculate statistics
    const stats = this.calculateStats(points);
    this.baselines.set(metricName, stats);
    
    return stats;
  }

  /**
   * Calculate statistics from data points
   */
  private calculateStats(points: number[]): BaselineStats {
    if (points.length === 0) {
      return {
        mean: 0,
        std_dev: 0,
        min: 0,
        max: 0,
        sample_count: 0,
        is_established: false,
        last_updated: new Date()
      };
    }

    const mean = points.reduce((a, b) => a + b, 0) / points.length;
    const variance = points.reduce((sum, val) => sum + Math.pow(val - mean, 2), 0) / points.length;
    const stdDev = Math.sqrt(variance);
    
    return {
      mean,
      std_dev: stdDev,
      min: Math.min(...points),
      max: Math.max(...points),
      sample_count: points.length,
      is_established: points.length >= this.minSamples,
      last_updated: new Date()
    };
  }

  /**
   * Check if value is anomalous using z-score
   */
  checkThreshold(metricName: string, value: number): {
    isAnomaly: boolean;
    zScore: number;
    deviation: number;
    baseline: BaselineStats | undefined;
  } {
    const baseline = this.baselines.get(metricName);
    
    if (!baseline || !baseline.is_established) {
      return {
        isAnomaly: false,
        zScore: 0,
        deviation: 0,
        baseline
      };
    }
    
    const zScore = baseline.std_dev > 0 
      ? (value - baseline.mean) / baseline.std_dev 
      : 0;
    
    const isAnomaly = Math.abs(zScore) > this.zScoreThreshold;
    
    return {
      isAnomaly,
      zScore,
      deviation: value - baseline.mean,
      baseline
    };
  }

  /**
   * Get baseline statistics for a metric
   */
  getBaseline(metricName: string): BaselineStats | undefined {
    return this.baselines.get(metricName);
  }

  /**
   * Get all baseline metrics
   */
  getAllBaselines(): Map<string, BaselineStats> {
    return new Map(this.baselines);
  }

  /**
   * Detect trend (increasing, decreasing, stable)
   */
  detectTrend(metricName: string, windowSize: number = 10): 'increasing' | 'decreasing' | 'stable' {
    const points = this.dataPoints.get(metricName);
    if (!points || points.length < windowSize * 2) {
      return 'stable';
    }
    
    const recent = points.slice(-windowSize);
    const previous = points.slice(-windowSize * 2, -windowSize);
    
    const recentMean = recent.reduce((a, b) => a + b, 0) / recent.length;
    const previousMean = previous.reduce((a, b) => a + b, 0) / previous.length;
    
    const change = (recentMean - previousMean) / (previousMean || 1);
    
    if (change > 0.05) return 'increasing';
    if (change < -0.05) return 'decreasing';
    return 'stable';
  }

  /**
   * Calculate confidence interval
   */
  getConfidenceInterval(metricName: string, confidence: number = 0.95): [number, number] | null {
    const baseline = this.baselines.get(metricName);
    if (!baseline || !baseline.is_established) {
      return null;
    }
    
    // Simple confidence interval using standard error
    const se = baseline.std_dev / Math.sqrt(baseline.sample_count);
    const z = this.getZScoreForConfidence(confidence);
    
    return [
      baseline.mean - z * se,
      baseline.mean + z * se
    ];
  }

  private getZScoreForConfidence(confidence: number): number {
    // Approximate z-scores for common confidence levels
    const zScores: Record<number, number> = {
      0.90: 1.645,
      0.95: 1.96,
      0.99: 2.576
    };
    return zScores[confidence] || 1.96;
  }
}

export default AdaptiveBaselineEngine;
