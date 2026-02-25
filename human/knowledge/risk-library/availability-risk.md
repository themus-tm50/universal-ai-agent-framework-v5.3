# Risk: Service Availability Failure

**ID:** RISK-OPS-001  
**Category:** Operations  
**Severity:** High

## Description
Service becomes unavailable or experiences significant downtime, affecting business operations.

## Risk Factors
- Single point of failure in architecture
- Insufficient monitoring and alerting
- Inadequate disaster recovery plans
- Poorly tested failover mechanisms

## Prevention
1. Design for high availability
2. Implement redundancy at all layers
3. Set up comprehensive monitoring
4. Test failover regularly
5. Have documented runbooks

## Detection
- Uptime monitoring
- Synthetic transactions
- Real user monitoring

## Mitigation
1. Automatic failover to backup
2. Load balancing
3. Graceful degradation
4. Incident response plan

## SLA Targets
- 99.9% (4.38 hours downtime/month) - Standard
- 99.99% (4.38 minutes downtime/month) - High
- 99.999% (25.9 seconds downtime/month) - Critical

---

# Risk: Data Loss

**ID:** RISK-OPS-002  
**Category:** Operations  
**Severity:** Critical

## Description
Unexpected data loss due to hardware failure, software bugs, or human error.

## Risk Factors
- Inadequate backup strategy
- No backup testing
- Single point of storage failure
- Ransomware attacks

## Prevention
1. Implement 3-2-1 backup rule
2. Regular backup testing
3. Geographic redundancy
4. Immutable backups

## Recovery
1. RTO (Recovery Time Objective) - How long can you be down?
2. RPO (Recovery Point Objective) - How much data can you lose?

## Related Standards
- ISO 27001: A.12.3
- NIST SP 800-34
