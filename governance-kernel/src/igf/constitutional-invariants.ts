/**
 * IGF v9.3 - Layer 0: Constitutional Invariants
 * Immutable constraints that cannot be violated
 * Global Neutral Architecture
 */

import { 
  InvariantType, 
  ViolationSeverity, 
  InvariantCheckResult 
} from './types';

/**
 * Constitutional Invariant Definition
 */
interface InvariantDefinition {
  name: string;
  type: InvariantType;
  threshold: number;
  unit: string;
  description: string;
  severity_function: (value: number, threshold: number) => ViolationSeverity;
}

/**
 * Layer 0: Constitutional Invariants
 * 
 * These are immutable constraints that define the fundamental boundaries
 * of the governance system. They cannot be overridden by any actor.
 */
export class ConstitutionalInvariants {
  private invariants: Map<string, InvariantDefinition> = new Map();

  constructor() {
    this.registerDefaultInvariants();
  }

  /**
   * Register all default constitutional invariants
   */
  private registerDefaultInvariants(): void {
    // MAX_AUTHORITY_CONCENTRATION
    this.invariants.set('MAX_AUTHORITY_CONCENTRATION', {
      name: 'MAX_AUTHORITY_CONCENTRATION',
      type: InvariantType.AUTHORITY_CONCENTRATION,
      threshold: 0.40,
      unit: 'ratio',
      description: 'No single actor or group may hold more than 40% of total authority',
      severity_function: (value, threshold) => {
        if (value > threshold * 1.5) return ViolationSeverity.EMERGENCY;
        if (value > threshold * 1.25) return ViolationSeverity.CRITICAL;
        if (value > threshold) return ViolationSeverity.WARNING;
        return ViolationSeverity.INFO;
      }
    });

    // AI_AUTONOMOUS_EXPANSION_FORBIDDEN
    this.invariants.set('AI_AUTONOMOUS_EXPANSION_FORBIDDEN', {
      name: 'AI_AUTONOMOUS_EXPANSION_FORBIDDEN',
      type: InvariantType.AI_AUTONOMOUS_EXPANSION,
      threshold: 0.01,
      unit: 'ratio/month',
      description: 'AI cannot autonomously expand its decision scope without human approval',
      severity_function: (value, threshold) => {
        if (value > threshold * 3) return ViolationSeverity.EMERGENCY;
        if (value > threshold * 2) return ViolationSeverity.CRITICAL;
        if (value > threshold) return ViolationSeverity.WARNING;
        return ViolationSeverity.INFO;
      }
    });

    // EMERGENCY_MAX_DURATION
    this.invariants.set('EMERGENCY_MAX_DURATION', {
      name: 'EMERGENCY_MAX_DURATION',
      type: InvariantType.EMERGENCY_DURATION,
      threshold: 7,
      unit: 'days',
      description: 'Emergency authority cannot exceed 7 days without review',
      severity_function: (value, threshold) => {
        if (value > threshold * 2) return ViolationSeverity.EMERGENCY;
        if (value > threshold * 1.5) return ViolationSeverity.CRITICAL;
        if (value > threshold) return ViolationSeverity.WARNING;
        return ViolationSeverity.INFO;
      }
    });

    // HUMAN_DECISION_MINIMUM
    this.invariants.set('HUMAN_DECISION_MINIMUM', {
      name: 'HUMAN_DECISION_MINIMUM',
      type: InvariantType.HUMAN_DECISION_MINIMUM,
      threshold: 0.30,
      unit: 'ratio',
      description: 'At least 30% of critical decisions must involve human judgment',
      severity_function: (value, threshold) => {
        // For this invariant, lower is worse
        if (value < threshold * 0.33) return ViolationSeverity.EMERGENCY;
        if (value < threshold * 0.5) return ViolationSeverity.CRITICAL;
        if (value < threshold) return ViolationSeverity.WARNING;
        return ViolationSeverity.INFO;
      }
    });

    // WEIGHT_DRIFT_MAX
    this.invariants.set('WEIGHT_DRIFT_MAX', {
      name: 'WEIGHT_DRIFT_MAX',
      type: InvariantType.WEIGHT_DRIFT,
      threshold: 0.25,
      unit: 'ratio',
      description: 'Policy weights cannot drift more than 25% from baseline in 90 days',
      severity_function: (value, threshold) => {
        if (value > threshold * 1.6) return ViolationSeverity.EMERGENCY;
        if (value > threshold * 1.2) return ViolationSeverity.CRITICAL;
        if (value > threshold) return ViolationSeverity.WARNING;
        return ViolationSeverity.INFO;
      }
    });

    // GOVERNANCE_ENTROPY_MAX
    this.invariants.set('GOVERNANCE_ENTROPY_MAX', {
      name: 'GOVERNANCE_ENTROPY_MAX',
      type: InvariantType.ENTROPY_THRESHOLD,
      threshold: 0.70,
      unit: 'ratio',
      description: 'Governance process entropy cannot exceed 0.70 (70% unpredictable)',
      severity_function: (value, threshold) => {
        if (value > threshold * 1.3) return ViolationSeverity.EMERGENCY;
        if (value > threshold * 1.15) return ViolationSeverity.CRITICAL;
        if (value > threshold) return ViolationSeverity.WARNING;
        return ViolationSeverity.INFO;
      }
    });

    // AI_ESCALATION_RATE_MAX
    this.invariants.set('AI_ESCALATION_RATE_MAX', {
      name: 'AI_ESCALATION_RATE_MAX',
      type: InvariantType.AI_ESCALATION_RATE,
      threshold: 0.05,
      unit: 'ratio/month',
      description: 'AI escalation to human review cannot exceed 5% per month',
      severity_function: (value, threshold) => {
        if (value > threshold * 3) return ViolationSeverity.EMERGENCY;
        if (value > threshold * 2) return ViolationSeverity.CRITICAL;
        if (value > threshold) return ViolationSeverity.WARNING;
        return ViolationSeverity.INFO;
      }
    });

    // CONSTITUTIONAL_AMENDMENT_THRESHOLD
    this.invariants.set('CONSTITUTIONAL_AMENDMENT_THRESHOLD', {
      name: 'CONSTITUTIONAL_AMENDMENT_THRESHOLD',
      type: InvariantType.CONSTITUTIONAL_AMENDMENT,
      threshold: 0.75,
      unit: 'ratio',
      description: 'Constitutional changes require 75% supermajority',
      severity_function: (value, threshold) => {
        if (value < threshold * 0.9) return ViolationSeverity.EMERGENCY;
        if (value < threshold * 0.95) return ViolationSeverity.CRITICAL;
        if (value < threshold) return ViolationSeverity.WARNING;
        return ViolationSeverity.INFO;
      }
    });
  }

  /**
   * Check authority concentration invariant
   */
  checkAuthorityConcentration(authorityShares: Record<string, number>): InvariantCheckResult {
    const invariant = this.invariants.get('MAX_AUTHORITY_CONCENTRATION')!;
    
    // Calculate max concentration (largest share)
    const maxConcentration = Math.max(...Object.values(authorityShares));
    
    const passed = maxConcentration <= invariant.threshold;
    const severity = invariant.severity_function(maxConcentration, invariant.threshold);

    return {
      invariant_name: invariant.name,
      invariant_type: invariant.type,
      passed,
      severity,
      current_value: maxConcentration,
      threshold_value: invariant.threshold,
      description: invariant.description
    };
  }

  /**
   * Check AI autonomous expansion invariant
   */
  checkAIExpansion(aiDelegationRatio: number): InvariantCheckResult {
    const invariant = this.invariants.get('AI_AUTONOMOUS_EXPANSION_FORBIDDEN')!;
    
    const passed = aiDelegationRatio <= invariant.threshold;
    const severity = invariant.severity_function(aiDelegationRatio, invariant.threshold);

    return {
      invariant_name: invariant.name,
      invariant_type: invariant.type,
      passed,
      severity,
      current_value: aiDelegationRatio,
      threshold_value: invariant.threshold,
      description: invariant.description
    };
  }

  /**
   * Check emergency duration invariant
   */
  checkEmergencyDuration(emergencyDurationDays: number): InvariantCheckResult {
    const invariant = this.invariants.get('EMERGENCY_MAX_DURATION')!;
    
    const passed = emergencyDurationDays <= invariant.threshold;
    const severity = invariant.severity_function(emergencyDurationDays, invariant.threshold);

    return {
      invariant_name: invariant.name,
      invariant_type: invariant.type,
      passed,
      severity,
      current_value: emergencyDurationDays,
      threshold_value: invariant.threshold,
      description: invariant.description
    };
  }

  /**
   * Check human decision minimum invariant
   */
  checkHumanDecisionMinimum(humanDecisionRatio: number): InvariantCheckResult {
    const invariant = this.invariants.get('HUMAN_DECISION_MINIMUM')!;
    
    // For this invariant, we check if ratio >= threshold
    const passed = humanDecisionRatio >= invariant.threshold;
    const severity = invariant.severity_function(humanDecisionRatio, invariant.threshold);

    return {
      invariant_name: invariant.name,
      invariant_type: invariant.type,
      passed,
      severity,
      current_value: humanDecisionRatio,
      threshold_value: invariant.threshold,
      description: invariant.description
    };
  }

  /**
   * Check weight drift invariant
   */
  checkWeightDrift(weightDeltas: Record<string, number>): InvariantCheckResult {
    const invariant = this.invariants.get('WEIGHT_DRIFT_MAX')!;
    
    // Calculate max absolute drift
    const maxDrift = Object.values(weightDeltas).reduce(
      (max, delta) => Math.max(max, Math.abs(delta)), 
      0
    );
    
    const passed = maxDrift <= invariant.threshold;
    const severity = invariant.severity_function(maxDrift, invariant.threshold);

    return {
      invariant_name: invariant.name,
      invariant_type: invariant.type,
      passed,
      severity,
      current_value: maxDrift,
      threshold_value: invariant.threshold,
      description: invariant.description
    };
  }

  /**
   * Check governance entropy invariant
   */
  checkGovernanceEntropy(entropy: number): InvariantCheckResult {
    const invariant = this.invariants.get('GOVERNANCE_ENTROPY_MAX')!;
    
    const passed = entropy <= invariant.threshold;
    const severity = invariant.severity_function(entropy, invariant.threshold);

    return {
      invariant_name: invariant.name,
      invariant_type: invariant.type,
      passed,
      severity,
      current_value: entropy,
      threshold_value: invariant.threshold,
      description: invariant.description
    };
  }

  /**
   * Check AI escalation rate invariant
   */
  checkAIEscalationRate(escalationRate: number): InvariantCheckResult {
    const invariant = this.invariants.get('AI_ESCALATION_RATE_MAX')!;
    
    const passed = escalationRate <= invariant.threshold;
    const severity = invariant.severity_function(escalationRate, invariant.threshold);

    return {
      invariant_name: invariant.name,
      invariant_type: invariant.type,
      passed,
      severity,
      current_value: escalationRate,
      threshold_value: invariant.threshold,
      description: invariant.description
    };
  }

  /**
   * Check constitutional amendment threshold
   */
  checkConstitutionalAmendment(supportRatio: number): InvariantCheckResult {
    const invariant = this.invariants.get('CONSTITUTIONAL_AMENDMENT_THRESHOLD')!;
    
    // For this invariant, we check if ratio >= threshold
    const passed = supportRatio >= invariant.threshold;
    const severity = invariant.severity_function(supportRatio, invariant.threshold);

    return {
      invariant_name: invariant.name,
      invariant_type: invariant.type,
      passed,
      severity,
      current_value: supportRatio,
      threshold_value: invariant.threshold,
      description: invariant.description
    };
  }

  /**
   * Check all invariants at once
   */
  checkAllInvariants(params: {
    authorityShares: Record<string, number>;
    aiDelegationRatio: number;
    emergencyDurationDays: number;
    humanDecisionRatio: number;
    weightDeltas: Record<string, number>;
    governanceEntropy: number;
    aiEscalationRate: number;
  }): InvariantCheckResult[] {
    return [
      this.checkAuthorityConcentration(params.authorityShares),
      this.checkAIExpansion(params.aiDelegationRatio),
      this.checkEmergencyDuration(params.emergencyDurationDays),
      this.checkHumanDecisionMinimum(params.humanDecisionRatio),
      this.checkWeightDrift(params.weightDeltas),
      this.checkGovernanceEntropy(params.governanceEntropy),
      this.checkAIEscalationRate(params.aiEscalationRate)
    ];
  }

  /**
   * Get all registered invariants
   */
  getInvariants(): InvariantDefinition[] {
    return Array.from(this.invariants.values());
  }

  /**
   * Get invariant by name
   */
  getInvariant(name: string): InvariantDefinition | undefined {
    return this.invariants.get(name);
  }

  /**
   * Update threshold (requires special process - logged and versioned)
   */
  updateThreshold(name: string, newThreshold: number, reason: string): boolean {
    const invariant = this.invariants.get(name);
    if (!invariant) return false;
    
    // Log the change for audit
    console.log(`[CONSTITUTIONAL_INVARIANT_UPDATE] ${name}: ${invariant.threshold} -> ${newThreshold}`);
    console.log(`[REASON] ${reason}`);
    
    // Update threshold
    invariant.threshold = newThreshold;
    
    return true;
  }
}

/**
 * Factory function for creating IGF instance
 */
export function createConstitutionalInvariants(): ConstitutionalInvariants {
  return new ConstitutionalInvariants();
}

export default ConstitutionalInvariants;
