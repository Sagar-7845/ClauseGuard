"""
Privacy Policy Version Comparator
Compare before/after versions of privacy policies to track improvements.
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from .llm_scorer import LLMPrivacyScorer
from .explainer import PrivacyScoreExplainer
from .llm_handler import LLMHandler


class PolicyVersionComparator:
    """
    Compare two versions of a privacy policy and generate improvement reports.
    Useful for tracking policy changes and verification of recommendations.
    """
    
    def __init__(self, llmObj):
        """Initialize comparator with scorer and explainer."""
        print("Initializing Policy Version Comparator...")
        self.scorer = LLMPrivacyScorer(llmObj)
        self.explainer = PrivacyScoreExplainer(llmObj)
        self.llm = llmObj
        print("[OK] Comparator ready!\n")
    
    def compare_versions(
        self,
        before_chunks: List[Dict],
        after_chunks: List[Dict],
        company: str,
        version_labels: Optional[Tuple[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Compare two policy versions and generate comprehensive report.
        
        Args:
            before_chunks: Policy chunks from old version
            after_chunks: Policy chunks from new version
            company: Company name
            version_labels: Optional (before_label, after_label)
        
        Returns:
            Comprehensive comparison report
        """
        if version_labels is None:
            version_labels = ("Before", "After")
        
        before_label, after_label = version_labels
        
        print(f"[DATA] Comparing {company} policy versions: {before_label} vs {after_label}...")
        
        # Score both versions
        print(f"   Scoring {before_label} version...")
        before_score = self.scorer.score_policy_chunks(before_chunks)
        
        print(f"   Scoring {after_label} version...")
        after_score = self.scorer.score_policy_chunks(after_chunks)
        
        # Calculate improvements
        improvements = self._calculate_improvements(before_score, after_score)
        
        # Generate change summary
        change_summary = self._generate_change_summary(
            before_score,
            after_score,
            improvements,
            before_label,
            after_label
        )
        
        # Identify specific changes
        category_changes = self._analyze_category_changes(before_score, after_score)
        
        # Generate recommendations for remaining issues
        remaining_issues = self._identify_remaining_issues(after_score)
        
        # Create visualization data
        comparison_chart = self._create_comparison_data(before_score, after_score)
        
        print(f"   [OK] Comparison complete\n")
        
        return {
            "company": company,
            "version_labels": {
                "before": before_label,
                "after": after_label
            },
            "overall_improvement": improvements['overall'],
            "before_score": before_score['overall_score'],
            "after_score": after_score['overall_score'],
            "grade_change": f"{before_score['grade']} → {after_score['grade']}",
            "change_summary": change_summary,
            "category_improvements": category_changes,
            "remaining_issues": remaining_issues,
            "comparison_chart": comparison_chart,
            "detailed_scores": {
                "before": before_score,
                "after": after_score
            }
        }
    
    def track_recommendation_impact(
        self,
        original_score: Dict,
        updated_score: Dict,
        applied_recommendations: List[str]
    ) -> Dict[str, Any]:
        """
        Track impact of applied recommendations.
        
        Args:
            original_score: Score before recommendations
            updated_score: Score after applying recommendations
            applied_recommendations: List of recommendations that were applied
        
        Returns:
            Impact analysis report
        """
        print("📈 Tracking recommendation impact...")
        
        improvements = self._calculate_improvements(original_score, updated_score)
        
        # Analyze which categories improved most
        category_impacts = []
        for category in original_score.get('category_scores', {}).keys():
            before = original_score['category_scores'][category]['score']
            after = updated_score['category_scores'].get(category, {}).get('score', before)
            
            if after > before:
                category_impacts.append({
                    "category": category,
                    "before": before,
                    "after": after,
                    "improvement": round(after - before, 1),
                    "improvement_percentage": round(((after - before) / before) * 100, 1) if before > 0 else 0
                })
        
        # Sort by improvement
        category_impacts.sort(key=lambda x: x['improvement'], reverse=True)
        
        # Calculate ROI (Return on Investment) of recommendations
        roi_analysis = self._calculate_recommendation_roi(
            improvements['overall'],
            len(applied_recommendations),
            category_impacts
        )
        
        print(f"   [OK] Impact analysis complete\n")
        
        return {
            "overall_improvement": improvements['overall'],
            "recommendations_applied": len(applied_recommendations),
            "applied_recommendations": applied_recommendations,
            "category_impacts": category_impacts,
            "most_improved_category": category_impacts[0] if category_impacts else None,
            "roi_analysis": roi_analysis,
            "success_rate": self._calculate_success_rate(improvements['overall'])
        }
    
    def generate_improvement_report(
        self,
        comparison_result: Dict[str, Any]
    ) -> str:
        """
        Generate human-readable improvement report.
        
        Args:
            comparison_result: Result from compare_versions()
        
        Returns:
            Formatted report text
        """
        company = comparison_result['company']
        before_score = comparison_result['before_score']
        after_score = comparison_result['after_score']
        improvement = comparison_result['overall_improvement']
        
        report = f"""
╔══════════════════════════════════════════════════════════════════╗
║          PRIVACY POLICY IMPROVEMENT REPORT                       ║
║          {company:^52}║
╚══════════════════════════════════════════════════════════════════╝

OVERALL RESULTS
───────────────────────────────────────────────────────────────────
Before:  {before_score:.1f}/100  ({comparison_result['version_labels']['before']})
After:   {after_score:.1f}/100  ({comparison_result['version_labels']['after']})
Change:  {'+' if improvement['points'] > 0 else ''}{improvement['points']:.1f} points ({improvement['percentage']:.1f}%)
Grade:   {comparison_result['grade_change']}

{comparison_result['change_summary']}

CATEGORY IMPROVEMENTS
───────────────────────────────────────────────────────────────────
"""
        
        # Add category changes
        for change in comparison_result['category_improvements'][:5]:  # Top 5
            if change['change'] > 0:
                report += f"[OK] {change['category']:30} +{change['change']:.1f} points\n"
            elif change['change'] < 0:
                report += f"[WARNING]  {change['category']:30} {change['change']:.1f} points\n"
            else:
                report += f"   {change['category']:30} No change\n"
        
        # Add remaining issues
        if comparison_result['remaining_issues']:
            report += f"\nREMAINING ISSUES ({len(comparison_result['remaining_issues'])})\n"
            report += "───────────────────────────────────────────────────────────────────\n"
            for issue in comparison_result['remaining_issues'][:3]:  # Top 3
                report += f"[CRITICAL] {issue['category']}: {issue['score']:.0f}/100 ({issue['severity']})\n"
                report += f"   {issue['issue']}\n\n"
        
        report += """
═══════════════════════════════════════════════════════════════════
End of Report
═══════════════════════════════════════════════════════════════════
"""
        
        return report
    
    def _calculate_improvements(
        self,
        before: Dict,
        after: Dict
    ) -> Dict[str, Any]:
        """Calculate score improvements."""
        before_overall = before.get('overall_score', 0)
        after_overall = after.get('overall_score', 0)
        
        points_change = after_overall - before_overall
        percentage_change = (points_change / before_overall * 100) if before_overall > 0 else 0
        
        return {
            "overall": {
                "points": round(points_change, 1),
                "percentage": round(percentage_change, 1),
                "direction": "improved" if points_change > 0 else "declined" if points_change < 0 else "unchanged"
            },
            "category_changes": self._calculate_category_changes(before, after)
        }
    
    def _calculate_category_changes(
        self,
        before: Dict,
        after: Dict
    ) -> Dict[str, float]:
        """Calculate per-category score changes."""
        changes = {}
        
        before_cats = before.get('category_scores', {})
        after_cats = after.get('category_scores', {})
        
        for category in before_cats.keys():
            before_score = before_cats[category]['score']
            after_score = after_cats.get(category, {}).get('score', before_score)
            changes[category] = round(after_score - before_score, 1)
        
        return changes
    
    def _generate_change_summary(
        self,
        before: Dict,
        after: Dict,
        improvements: Dict,
        before_label: str,
        after_label: str
    ) -> str:
        """Generate textual summary of changes."""
        overall_change = improvements['overall']
        
        if overall_change['points'] > 20:
            tone = "significant improvements"
            emoji = "🎉"
        elif overall_change['points'] > 10:
            tone = "notable progress"
            emoji = "[OK]"
        elif overall_change['points'] > 0:
            tone = "modest gains"
            emoji = "📈"
        elif overall_change['points'] == 0:
            tone = "no meaningful changes"
            emoji = "➡️"
        else:
            tone = "concerning regressions"
            emoji = "[WARNING]"
        
        summary = f"{emoji} The updated policy shows {tone} compared to the previous version. "
        
        # Count improved vs declined categories
        cat_changes = improvements['category_changes']
        improved = sum(1 for v in cat_changes.values() if v > 0)
        declined = sum(1 for v in cat_changes.values() if v < 0)
        
        if improved > 0:
            summary += f"{improved} categories improved, "
        if declined > 0:
            summary += f"{declined} categories declined. "
        
        # Overall assessment
        after_score = after.get('overall_score', 0)
        if after_score >= 80:
            summary += "The policy now demonstrates strong privacy protections."
        elif after_score >= 60:
            summary += "While improved, additional enhancements are still recommended."
        else:
            summary += "Significant work remains to achieve adequate privacy protections."
        
        return summary
    
    def _analyze_category_changes(
        self,
        before: Dict,
        after: Dict
    ) -> List[Dict]:
        """Analyze changes in each category."""
        changes = []
        
        before_cats = before.get('category_scores', {})
        after_cats = after.get('category_scores', {})
        
        for category in before_cats.keys():
            before_data = before_cats[category]
            after_data = after_cats.get(category, before_data)
            
            change = {
                "category": category,
                "before_score": before_data['score'],
                "after_score": after_data['score'],
                "change": round(after_data['score'] - before_data['score'], 1),
                "before_severity": before_data.get('severity', 'UNKNOWN'),
                "after_severity": after_data.get('severity', 'UNKNOWN'),
                "status": self._get_change_status(
                    before_data['score'],
                    after_data['score']
                )
            }
            changes.append(change)
        
        # Sort by absolute change (biggest first)
        changes.sort(key=lambda x: abs(x['change']), reverse=True)
        
        return changes
    
    def _get_change_status(self, before: float, after: float) -> str:
        """Get status label for score change."""
        diff = after - before
        if diff > 15:
            return "Major Improvement"
        elif diff > 5:
            return "Improved"
        elif diff > -5:
            return "Stable"
        elif diff > -15:
            return "Declined"
        else:
            return "Major Decline"
    
    def _identify_remaining_issues(self, after_score: Dict) -> List[Dict]:
        """Identify issues that still need attention."""
        issues = []
        
        category_scores = after_score.get('category_scores', {})
        
        for category, score_data in category_scores.items():
            if score_data['score'] < 60 or score_data.get('severity') in ['CRITICAL', 'HIGH']:
                issues.append({
                    "category": category,
                    "score": score_data['score'],
                    "severity": score_data.get('severity', 'MEDIUM'),
                    "issue": score_data['reasoning'],
                    "priority": "HIGH" if score_data['score'] < 40 else "MEDIUM"
                })
        
        # Sort by score (lowest first)
        issues.sort(key=lambda x: x['score'])
        
        return issues
    
    def _create_comparison_data(
        self,
        before: Dict,
        after: Dict
    ) -> Dict[str, Any]:
        """Create data for visualization charts."""
        categories = []
        before_scores = []
        after_scores = []
        
        before_cats = before.get('category_scores', {})
        after_cats = after.get('category_scores', {})
        
        for category in before_cats.keys():
            categories.append(category)
            before_scores.append(before_cats[category]['score'])
            after_scores.append(after_cats.get(category, before_cats[category])['score'])
        
        return {
            "categories": categories,
            "before_scores": before_scores,
            "after_scores": after_scores,
            "improvements": [
                after_scores[i] - before_scores[i]
                for i in range(len(categories))
            ]
        }
    
    def _calculate_recommendation_roi(
        self,
        overall_improvement: Dict,
        num_recommendations: int,
        category_impacts: List[Dict]
    ) -> Dict[str, Any]:
        """Calculate ROI of applied recommendations."""
        
        points_per_rec = overall_improvement['points'] / num_recommendations if num_recommendations > 0 else 0
        
        # Estimate effort (simplified)
        effort_estimate = num_recommendations * 5  # 5 hours per recommendation
        
        return {
            "points_gained": overall_improvement['points'],
            "recommendations_applied": num_recommendations,
            "points_per_recommendation": round(points_per_rec, 2),
            "estimated_effort_hours": effort_estimate,
            "efficiency": "High" if points_per_rec > 5 else "Medium" if points_per_rec > 2 else "Low",
            "categories_improved": len([c for c in category_impacts if c['improvement'] > 0])
        }
    
    def _calculate_success_rate(self, improvement: Dict) -> Dict[str, Any]:
        """Calculate success rate of improvements."""
        points = improvement['points']
        
        if points >= 30:
            status = "Excellent"
            emoji = "🎉"
        elif points >= 20:
            status = "Very Good"
            emoji = "[OK]"
        elif points >= 10:
            status = "Good"
            emoji = "👍"
        elif points >= 5:
            status = "Fair"
            emoji = "📈"
        else:
            status = "Limited"
            emoji = "[WARNING]"
        
        return {
            "status": status,
            "emoji": emoji,
            "points_improved": points,
            "percentage": improvement['percentage']
        }


# Test
if __name__ == "__main__":
    print("="*70)
    print("COMPARATOR TEST")
    print("="*70 + "\n")
    
    llmObj = LLMHandler(llm_type="ollama")
    comparator = PolicyVersionComparator(llmObj)
    
    # Mock data
    before = [{
        'text': 'We collect your data and share with partners.'
    }]
    
    after = [{
        'text': 'We collect only necessary data. You control sharing. You can delete anytime.'
    }]
    
    result = comparator.compare_versions(before, after, "TestCo", ("v1.0", "v2.0"))
    
    report = comparator.generate_improvement_report(result)
    print(report)
    print("="*70)