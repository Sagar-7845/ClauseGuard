import re
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass
from enum import Enum

class RiskCategory(Enum):
    """Privacy risk categories based on global privacy standards."""
    DATA_COLLECTION = "Data Collection"
    THIRD_PARTY_SHARING = "Third-Party Sharing"
    DATA_RETENTION = "Data Retention"
    USER_RIGHTS = "User Rights & Control"
    CONSENT = "Consent Mechanisms"
    TRACKING = "Tracking & Profiling"
    SECURITY = "Security Measures"
    CHILDREN = "Children's Privacy"
    CROSS_BORDER = "Cross-Border Transfers"
    TRANSPARENCY = "Policy Transparency"
    BIOMETRIC = "Biometric Data"
    SENSITIVE_DATA = "Sensitive Data Categories"

class Severity(Enum):
    """Risk severity levels."""
    CRITICAL = "CRITICAL"  # Serious violations
    HIGH = "HIGH"          # Major concerns
    MEDIUM = "MEDIUM"      # Moderate issues
    LOW = "LOW"            # Minor concerns

@dataclass
class Risk:
    """Represents a detected privacy risk."""
    category: RiskCategory
    severity: Severity
    description: str
    evidence: str
    recommendation: str
    score_impact: float  # How much this affects compliance (0-10)
    chunk_id: str = ""
    company: str = ""

class PrivacyRiskScorer:
    """
    Advanced privacy risk detection and scoring system.
    Uses pattern matching, keyword detection, and contextual analysis.
    """
    
    def __init__(self):
        """Initialize scorer with comprehensive rule patterns."""
        self.rules = self._initialize_rules()
        
        # Scoring weights for each category (total = 100%)
        self.category_weights = {
            RiskCategory.DATA_COLLECTION: 0.15,
            RiskCategory.THIRD_PARTY_SHARING: 0.18,
            RiskCategory.DATA_RETENTION: 0.12,
            RiskCategory.USER_RIGHTS: 0.15,
            RiskCategory.CONSENT: 0.10,
            RiskCategory.TRACKING: 0.08,
            RiskCategory.SECURITY: 0.08,
            RiskCategory.CHILDREN: 0.05,
            RiskCategory.CROSS_BORDER: 0.04,
            RiskCategory.TRANSPARENCY: 0.03,
            RiskCategory.BIOMETRIC: 0.01,
            RiskCategory.SENSITIVE_DATA: 0.01
        }
    
    def _initialize_rules(self) -> Dict[RiskCategory, List[Dict]]:
        """Initialize comprehensive detection rules for each category."""
        return {
            RiskCategory.DATA_COLLECTION: [
                {
                    "pattern": r"collect(?:s|ing)?\s+(?:all|any|every|unlimited)\s+(?:data|information)",
                    "severity": Severity.HIGH,
                    "description": "Excessive or unlimited data collection",
                    "score_impact": 8.0
                },
                {
                    "pattern": r"automatically\s+collect",
                    "severity": Severity.MEDIUM,
                    "description": "Automatic data collection without explicit notice",
                    "score_impact": 5.0
                },
                {
                    "pattern": r"collect.*(?:location|gps|geolocation)",
                    "severity": Severity.MEDIUM,
                    "description": "Location data collection",
                    "score_impact": 6.0
                },
                {
                    "pattern": r"collect.*(?:contact|address book|phone number)",
                    "severity": Severity.MEDIUM,
                    "description": "Contact information collection",
                    "score_impact": 5.5
                },
                {
                    "pattern": r"(?:biometric|fingerprint|face\s*recognition|facial|iris)",
                    "severity": Severity.CRITICAL,
                    "description": "Biometric data collection detected",
                    "score_impact": 9.0
                }
            ],
            
            RiskCategory.THIRD_PARTY_SHARING: [
                {
                    "pattern": r"share(?:s|d)?\s+(?:with|to)\s+(?:third[- ]?part(?:y|ies)|partners|affiliates)",
                    "severity": Severity.HIGH,
                    "description": "Data shared with third parties",
                    "score_impact": 8.0
                },
                {
                    "pattern": r"sell(?:s|ing)?\s+(?:your|user)?\s*(?:data|information)",
                    "severity": Severity.CRITICAL,
                    "description": "User data is sold to third parties",
                    "score_impact": 10.0
                },
                {
                    "pattern": r"advertis(?:ing|ers|ement)\s+(?:partner|network)",
                    "severity": Severity.HIGH,
                    "description": "Data shared with advertising partners",
                    "score_impact": 7.5
                },
                {
                    "pattern": r"may\s+share.*without\s+(?:your\s+)?(?:consent|permission)",
                    "severity": Severity.CRITICAL,
                    "description": "Data sharing without explicit consent",
                    "score_impact": 9.5
                },
                {
                    "pattern": r"share.*for\s+marketing",
                    "severity": Severity.HIGH,
                    "description": "Data shared for marketing purposes",
                    "score_impact": 7.0
                }
            ],
            
            RiskCategory.DATA_RETENTION: [
                {
                    "pattern": r"(?:retain|keep|store|maintain).*(?:indefinitely|permanently|forever)",
                    "severity": Severity.HIGH,
                    "description": "Data retained indefinitely",
                    "score_impact": 8.5
                },
                {
                    "pattern": r"no\s+(?:specific|clear|defined)\s+(?:retention|deletion)\s+period",
                    "severity": Severity.MEDIUM,
                    "description": "No clear retention period specified",
                    "score_impact": 6.0
                },
                {
                    "pattern": r"retain.*as\s+long\s+as\s+(?:necessary|needed|required)",
                    "severity": Severity.MEDIUM,
                    "description": "Vague retention period (as long as necessary)",
                    "score_impact": 5.5
                }
            ],
            
            RiskCategory.USER_RIGHTS: [
                {
                    "pattern": r"(?:cannot|unable|do\s+not\s+allow).*(?:delete|remove)\s+(?:your\s+)?(?:account|data)",
                    "severity": Severity.CRITICAL,
                    "description": "Users cannot delete their data",
                    "score_impact": 9.0
                },
                {
                    "pattern": r"no\s+(?:right|ability|option)\s+to\s+(?:access|view|download)\s+(?:your\s+)?data",
                    "severity": Severity.HIGH,
                    "description": "No data access rights provided",
                    "score_impact": 7.5
                },
                {
                    "pattern": r"(?:may\s+)?not\s+(?:be\s+)?able\s+to\s+(?:opt[- ]?out|unsubscribe)",
                    "severity": Severity.HIGH,
                    "description": "Limited or no opt-out options",
                    "score_impact": 7.0
                },
                {
                    "pattern": r"right\s+to\s+(?:access|deletion|portability|rectification)",
                    "severity": Severity.LOW,
                    "description": "User rights mentioned (positive indicator)",
                    "score_impact": -3.0  # Negative impact = improves score
                }
            ],
            
            RiskCategory.CONSENT: [
                {
                    "pattern": r"(?:deemed|considered|assumed)\s+to\s+(?:consent|agree)",
                    "severity": Severity.HIGH,
                    "description": "Consent is assumed rather than explicit",
                    "score_impact": 7.5
                },
                {
                    "pattern": r"by\s+(?:using|accessing|continuing)",
                    "severity": Severity.MEDIUM,
                    "description": "Consent bundled with service use",
                    "score_impact": 6.0
                },
                {
                    "pattern": r"(?:cannot|must)\s+accept.*to\s+(?:use|access)",
                    "severity": Severity.HIGH,
                    "description": "Forced consent (no granular choice)",
                    "score_impact": 7.0
                },
                {
                    "pattern": r"(?:withdraw|revoke)\s+consent",
                    "severity": Severity.LOW,
                    "description": "Ability to withdraw consent (positive)",
                    "score_impact": -2.5
                }
            ],
            
            RiskCategory.TRACKING: [
                {
                    "pattern": r"(?:track|monitor|follow).*(?:across|through|on)\s+(?:websites|sites|apps|devices)",
                    "severity": Severity.HIGH,
                    "description": "Cross-site/app tracking detected",
                    "score_impact": 7.5
                },
                {
                    "pattern": r"(?:cookies|pixel|beacon|fingerprint)",
                    "severity": Severity.MEDIUM,
                    "description": "Tracking technologies used",
                    "score_impact": 5.0
                },
                {
                    "pattern": r"profil(?:e|ing).*for\s+(?:advertis|target|personali[sz])",
                    "severity": Severity.HIGH,
                    "description": "User profiling for targeted advertising",
                    "score_impact": 7.0
                },
                {
                    "pattern": r"behavioral\s+(?:tracking|advertising)",
                    "severity": Severity.MEDIUM,
                    "description": "Behavioral tracking mentioned",
                    "score_impact": 6.0
                }
            ],
            
            RiskCategory.SECURITY: [
                {
                    "pattern": r"(?:no|not|cannot)\s+guarantee.*security",
                    "severity": Severity.MEDIUM,
                    "description": "Security not guaranteed",
                    "score_impact": 5.5
                },
                {
                    "pattern": r"(?:encrypt|encryption|secure|ssl|tls|https)",
                    "severity": Severity.LOW,
                    "description": "Security measures mentioned (positive)",
                    "score_impact": -2.0
                },
                {
                    "pattern": r"not\s+responsible.*(?:breach|hack|unauthorized\s+access)",
                    "severity": Severity.HIGH,
                    "description": "Limited liability for data breaches",
                    "score_impact": 7.0
                }
            ],
            
            RiskCategory.CHILDREN: [
                {
                    "pattern": r"(?:child|children|minor|under\s+(?:13|16|18)).*(?:collect|data|information)",
                    "severity": Severity.HIGH,
                    "description": "Children's data collection mentioned",
                    "score_impact": 8.0
                },
                {
                    "pattern": r"not\s+intended\s+for\s+(?:children|minors|under\s+\d+)",
                    "severity": Severity.LOW,
                    "description": "Service not intended for children (positive)",
                    "score_impact": -1.5
                },
                {
                    "pattern": r"parental\s+consent",
                    "severity": Severity.LOW,
                    "description": "Parental consent required (positive)",
                    "score_impact": -2.0
                }
            ],
            
            RiskCategory.CROSS_BORDER: [
                {
                    "pattern": r"transfer.*(?:outside|abroad|international|other\s+countr)",
                    "severity": Severity.MEDIUM,
                    "description": "International data transfers",
                    "score_impact": 6.0
                },
                {
                    "pattern": r"(?:adequate|standard\s+contractual\s+clauses|scc|privacy\s+shield)",
                    "severity": Severity.LOW,
                    "description": "Transfer safeguards mentioned (positive)",
                    "score_impact": -2.0
                }
            ],
            
            RiskCategory.TRANSPARENCY: [
                {
                    "pattern": r"(?:may|might|could|possibly)\s+(?:collect|share|use)",
                    "severity": Severity.MEDIUM,
                    "description": "Vague or unclear language used",
                    "score_impact": 4.5
                },
                {
                    "pattern": r"including\s+but\s+not\s+limited\s+to",
                    "severity": Severity.MEDIUM,
                    "description": "Open-ended data categories",
                    "score_impact": 5.0
                },
                {
                    "pattern": r"(?:reserve\s+the\s+right|may\s+change|can\s+modify).*(?:policy|terms)",
                    "severity": Severity.MEDIUM,
                    "description": "Policy can be changed without notice",
                    "score_impact": 5.5
                }
            ],
            
            RiskCategory.SENSITIVE_DATA: [
                {
                    "pattern": r"(?:health|medical|financial|racial|ethnic|political|religious|sexual\s+orientation)",
                    "severity": Severity.HIGH,
                    "description": "Sensitive personal data categories mentioned",
                    "score_impact": 8.0
                }
            ]
        }
    
    def analyze_text(self, text: str, chunk_id: str = "", company: str = "") -> List[Risk]:
        """
        Analyze text for privacy risks using pattern matching.
        
        Args:
            text: Text to analyze
            chunk_id: Identifier for the chunk
            company: Company name
        
        Returns:
            List of detected risks
        """
        detected_risks = []
        text_lower = text.lower()
        
        for category, rules in self.rules.items():
            for rule in rules:
                pattern = rule["pattern"]
                matches = list(re.finditer(pattern, text_lower, re.IGNORECASE))
                
                if matches:
                    for match in matches:
                        # Extract evidence (matched text with context)
                        start = max(0, match.start() - 50)
                        end = min(len(text), match.end() + 50)
                        evidence = text[start:end].strip()
                        
                        risk = Risk(
                            category=category,
                            severity=rule["severity"],
                            description=rule["description"],
                            evidence=evidence,
                            recommendation=self._get_recommendation(category, rule["severity"]),
                            score_impact=rule["score_impact"],
                            chunk_id=chunk_id,
                            company=company
                        )
                        detected_risks.append(risk)
        
        return detected_risks
    
    def analyze_chunks(self, chunks: List[Dict[str, Any]]) -> List[Risk]:
        """
        Analyze multiple chunks for risks.
        
        Args:
            chunks: List of chunk dictionaries with 'text', 'chunk_id', 'company'
        
        Returns:
            List of all detected risks
        """
        all_risks = []
        for chunk in chunks:
            risks = self.analyze_text(
                text=chunk.get('text', ''),
                chunk_id=chunk.get('chunk_id', ''),
                company=chunk.get('company', '')
            )
            all_risks.extend(risks)
        
        return all_risks
    
    def calculate_compliance_score(self, risks: List[Risk]) -> Dict[str, Any]:
        """
        Calculate compliance score (0-100) based on detected risks.
        
        Higher score = Better compliance/privacy protection
        100 = Perfect (no risks)
        0 = Critical issues
        
        Returns:
            Dictionary with overall score and category breakdowns
        """
        # Start with perfect score
        base_score = 100.0
        
        # Group risks by category
        category_risks = {cat: [] for cat in RiskCategory}
        for risk in risks:
            category_risks[risk.category].append(risk)
        
        # Calculate deductions per category
        category_scores = {}
        total_deduction = 0.0
        
        for category, cat_risks in category_risks.items():
            if not cat_risks:
                category_scores[category.value] = 100.0
                continue
            
            # Calculate raw deduction for this category
            raw_deduction = sum(r.score_impact for r in cat_risks)
            
            # Apply category weight
            weighted_deduction = raw_deduction * self.category_weights[category]
            total_deduction += weighted_deduction
            
            # Category-specific score (inverse of deduction)
            category_score = max(0, 100 - raw_deduction)
            category_scores[category.value] = round(category_score, 1)
        
        # Final compliance score
        final_score = max(0, min(100, base_score - total_deduction))
        
        return {
            "overall_score": round(final_score, 1),
            "category_scores": category_scores,
            "total_risks": len(risks),
            "risk_breakdown": self._get_risk_breakdown(risks),
            "grade": self._get_compliance_grade(final_score)
        }
    
    def calculate_safety_rank(self, compliance_score: float, risks: List[Risk]) -> Dict[str, Any]:
        """
        Calculate safety rank (0-10) based on compliance score and risk severity.
        
        10 = Very Safe
        0 = Very Risky
        
        Returns:
            Dictionary with rank and explanation
        """
        # Base rank from compliance score (0-100 → 0-10)
        base_rank = compliance_score / 10.0
        
        # Adjust for critical/high severity risks
        critical_count = sum(1 for r in risks if r.severity == Severity.CRITICAL)
        high_count = sum(1 for r in risks if r.severity == Severity.HIGH)
        
        # Penalty for severity
        severity_penalty = (critical_count * 2.0) + (high_count * 0.5)
        
        # Final rank
        final_rank = max(0, min(10, base_rank - severity_penalty))
        
        # Determine rank label
        if final_rank >= 9:
            label = "Excellent"
            emoji = "🟢"
        elif final_rank >= 7:
            label = "Good"
            emoji = "🟢"
        elif final_rank >= 5:
            label = "Fair"
            emoji = "🟡"
        elif final_rank >= 3:
            label = "Poor"
            emoji = "🟠"
        else:
            label = "Critical"
            emoji = "[CRITICAL]"
        
        return {
            "rank": round(final_rank, 1),
            "out_of": 10,
            "label": label,
            "emoji": emoji,
            "critical_risks": critical_count,
            "high_risks": high_count,
            "explanation": self._get_rank_explanation(final_rank, critical_count, high_count)
        }
    
    def _get_risk_breakdown(self, risks: List[Risk]) -> Dict[str, int]:
        """Get count of risks by severity."""
        return {
            "CRITICAL": sum(1 for r in risks if r.severity == Severity.CRITICAL),
            "HIGH": sum(1 for r in risks if r.severity == Severity.HIGH),
            "MEDIUM": sum(1 for r in risks if r.severity == Severity.MEDIUM),
            "LOW": sum(1 for r in risks if r.severity == Severity.LOW)
        }
    
    def _get_compliance_grade(self, score: float) -> str:
        """Convert score to letter grade."""
        if score >= 90:
            return "A (Excellent)"
        elif score >= 80:
            return "B (Good)"
        elif score >= 70:
            return "C (Fair)"
        elif score >= 60:
            return "D (Poor)"
        else:
            return "F (Failing)"
    
    def _get_recommendation(self, category: RiskCategory, severity: Severity) -> str:
        """Get user-facing recommendation based on risk."""
        recommendations = {
            RiskCategory.DATA_COLLECTION: "Review what data is collected and consider limiting permissions",
            RiskCategory.THIRD_PARTY_SHARING: "Check privacy settings to limit data sharing with third parties",
            RiskCategory.DATA_RETENTION: "Request data deletion or account closure when no longer using the service",
            RiskCategory.USER_RIGHTS: "Exercise your data rights (access, deletion, portability) if available",
            RiskCategory.CONSENT: "Review consent settings and opt out where possible",
            RiskCategory.TRACKING: "Use privacy-focused browsers and disable cross-site tracking",
            RiskCategory.SECURITY: "Enable two-factor authentication and monitor for breach notifications",
            RiskCategory.CHILDREN: "Ensure parental controls are enabled if children use the service",
            RiskCategory.CROSS_BORDER: "Understand where your data is stored and transferred",
            RiskCategory.TRANSPARENCY: "Request clarification from the company on vague terms",
            RiskCategory.BIOMETRIC: "Avoid providing biometric data unless absolutely necessary",
            RiskCategory.SENSITIVE_DATA: "Be extremely cautious when sharing sensitive personal information"
        }
        return recommendations.get(category, "Review privacy settings carefully")
    
    def _get_rank_explanation(self, rank: float, critical: int, high: int) -> str:
        """Generate explanation for safety rank."""
        if rank >= 9:
            return "This privacy policy demonstrates strong privacy protections with minimal risks."
        elif rank >= 7:
            return "This policy has good privacy practices but some areas for improvement."
        elif rank >= 5:
            return f"Moderate privacy concerns detected. {critical + high} significant risks identified."
        elif rank >= 3:
            return f"Serious privacy concerns. {critical} critical and {high} high-severity risks found."
        else:
            return f"Critical privacy risks detected ({critical} critical issues). Recommend extreme caution."


# Test the scorer
def test_risk_scorer():
    """Test the risk scoring system."""
    print("="*70)
    print("RISK SCORING SYSTEM TEST")
    print("="*70 + "\n")
    
    scorer = PrivacyRiskScorer()
    
    # Test text with various risks
    test_text = """
    We collect all data from your device including location, contacts, and browsing history.
    We may share your information with third-party advertising partners and affiliates.
    We retain your data indefinitely for business purposes.
    By using our service, you consent to all data collection practices.
    We track your activity across websites and apps for personalized advertising.
    We cannot guarantee the security of your data.
    Your data may be transferred to other countries without adequate safeguards.
    """
    
    # Analyze risks
    print("[DATA] Analyzing test privacy policy text...\n")
    risks = scorer.analyze_text(test_text, chunk_id="test_001", company="Test Corp")
    
    print(f"[SEARCH] Detected Risks: {len(risks)}\n")
    
    # Display risks by severity
    for severity in [Severity.CRITICAL, Severity.HIGH, Severity.MEDIUM, Severity.LOW]:
        severity_risks = [r for r in risks if r.severity == severity]
        if severity_risks:
            print(f"\n{severity.value} Severity Risks ({len(severity_risks)}):")
            print("-" * 70)
            for risk in severity_risks:
                print(f"  [WARNING]  {risk.category.value}")
                print(f"      {risk.description}")
                print(f"      Evidence: ...{risk.evidence[:80]}...")
                print(f"      Impact: {risk.score_impact}")
                print()
    
    # Calculate compliance score
    print("\n" + "="*70)
    print("COMPLIANCE SCORING")
    print("="*70)
    compliance = scorer.calculate_compliance_score(risks)
    
    print(f"\n🎯 Overall Compliance Score: {compliance['overall_score']}/100")
    print(f"[NOTE] Grade: {compliance['grade']}")
    print(f"[WARNING]  Total Risks: {compliance['total_risks']}")
    
    print(f"\n[DATA] Risk Breakdown by Severity:")
    for sev, count in compliance['risk_breakdown'].items():
        print(f"   {sev}: {count}")
    
    print(f"\n📋 Category Scores:")
    for category, score in compliance['category_scores'].items():
        if score < 100:  # Only show categories with issues
            print(f"   {category}: {score}/100")
    
    # Calculate safety rank
    print("\n" + "="*70)
    print("SAFETY RANKING")
    print("="*70)
    safety = scorer.calculate_safety_rank(compliance['overall_score'], risks)
    
    print(f"\n{safety['emoji']} Safety Rank: {safety['rank']}/{safety['out_of']}")
    print(f"[DATA] Label: {safety['label']}")
    print(f"[WARNING]  Critical Risks: {safety['critical_risks']}")
    print(f"[WARNING]  High Risks: {safety['high_risks']}")
    print(f"\n[TIP] Explanation: {safety['explanation']}")
    
    print("\n" + "="*70)
    print("[OK] Risk scoring system test complete!")
    print("="*70)

if __name__ == "__main__":
    test_risk_scorer()