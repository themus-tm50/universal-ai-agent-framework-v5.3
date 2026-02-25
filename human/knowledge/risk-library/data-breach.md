# ความเสี่ยง: Data Breach

**ID:** RISK-SEC-001  
**หมวดหมู่:** Security  
**ระดับความรุนแรง:** Critical

## คำอธิบาย
การรั่วไหลของข้อมูลสำคัญ (ข้อมูลส่วนบุคคล, ความลับทางการค้า) อันเนื่องมาจากช่องโหว่ด้านความปลอดภัยหรือการกระทำที่ไม่เหมาะสม

## ปัจจัยเสี่ยง
- ใช้ library ที่มี CVE
- ขาด encryption สำหรับข้อมูลสำคัญ
- กำหนดสิทธิ์การเข้าถึงไม่เหมาะสม
- ไม่มี audit log
- ขาดการทดสอบ security

## แนวทางป้องกัน
1. เข้ารหัสข้อมูล (at rest และ in transit)
2. ใช้หลัก least privilege ในการกำหนดสิทธิ์
3. อัปเดต dependencies สม่ำเสมอ
4. ทำ security testing ใน CI/CD (SAST, DAST, SCA)
5. มี incident response plan

## การตรวจจับ
- ใช้ IDS/IPS
- วิเคราะห์ log การเข้าถึงที่ผิดปกติ
- ตั้ง alert สำหรับ data transfer ปริมาณสูง

## แผนรับมือ (Incident Response)
1. หยุดการรั่วไหลทันที (ปิดช่องโหว่)
2. แจ้งผู้มีส่วนได้เสีย
3. วิเคราะห์สาเหตุ
4. แก้ไขถาวร
5. ทบทวนและปรับปรุง

## มาตรฐานที่เกี่ยวข้อง
- ISO 27001: A.8, A.9
- PDPA: มาตรา 37
- PCI DSS: Requirement 3

---

# Risk: Unauthorized Access

**ID:** RISK-SEC-002  
**Category:** Security  
**Severity:** High

## Description
Unauthorized access to systems, data, or resources due to weak authentication, compromised credentials, or privilege escalation.

## Risk Factors
- Weak or default passwords
- Missing multi-factor authentication (MFA)
- Improper session management
- Insufficient access control
- Credential stuffing attacks

## Prevention
1. Implement strong password policies
2. Enable MFA for all users
3. Use proper session timeout
4. Implement RBAC (Role-Based Access Control)
5. Monitor for suspicious login attempts

## Detection
- Login failure monitoring
- Anomaly detection for unusual access patterns
- Privilege escalation alerts

## Related Standards
- ISO 27001: A.9
- NIST 800-53: IA-2, IA-5
