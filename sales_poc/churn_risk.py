import pandas as pd
from datetime import datetime
from typing import Dict, List

class ChurnRiskAnalyzer:
    """Analyzes churn risk for existing customers"""
    
    def __init__(self):
        self.risk_weights = {
            'engagement_score': 0.25,
            'renewal_probability': 0.30,
            'support_tickets': 0.15,
            'product_usage': 0.15,
            'days_since_contact': 0.15
        }
    
    def calculate_days_since_contact(self, last_contact: str) -> int:
        """Calculate days since last contact"""
        try:
            last_contact_date = pd.to_datetime(last_contact)
            days_since = (datetime.now() - last_contact_date).days
            return days_since
        except:
            return 90  # Default if date parsing fails
    
    def normalize_score(self, value: float, min_val: float, max_val: float, reverse: bool = False) -> float:
        """Normalize a value to 0-100 scale"""
        if max_val == min_val:
            return 50.0
        
        normalized = ((value - min_val) / (max_val - min_val)) * 100
        
        if reverse:
            normalized = 100 - normalized
        
        return max(0, min(100, normalized))
    
    def calculate_risk_score(self, row: pd.Series, df: pd.DataFrame) -> float:
        """Calculate overall churn risk score (0-100, higher = more risk)"""
        
        # Normalize each factor
        engagement_risk = 100 - row['engagement_score']  # Low engagement = high risk
        
        renewal_risk = (1 - row['renewal_probability']) * 100  # Low renewal prob = high risk
        
        # Support tickets (more tickets = higher risk, but normalize)
        max_tickets = df['support_tickets'].max()
        ticket_risk = self.normalize_score(row['support_tickets'], 0, max_tickets if max_tickets > 0 else 1)
        
        # Product usage (low usage = high risk)
        usage_risk = 100 - row['product_usage']
        
        # Days since contact (more days = higher risk)
        days_since = self.calculate_days_since_contact(row['last_contact'])
        contact_risk = min(100, (days_since / 90) * 100)  # 90 days = 100% risk
        
        # Weighted risk score
        risk_score = (
            engagement_risk * self.risk_weights['engagement_score'] +
            renewal_risk * self.risk_weights['renewal_probability'] +
            ticket_risk * self.risk_weights['support_tickets'] +
            usage_risk * self.risk_weights['product_usage'] +
            contact_risk * self.risk_weights['days_since_contact']
        )
        
        return round(risk_score, 2)
    
    def identify_risk_factors(self, row: pd.Series, df: pd.DataFrame) -> List[str]:
        """Identify specific risk factors for a company"""
        factors = []
        
        if row['engagement_score'] < 50:
            factors.append(f"Low engagement score ({row['engagement_score']}/100)")
        
        if row['renewal_probability'] < 0.4:
            factors.append(f"Low renewal probability ({row['renewal_probability']*100:.0f}%)")
        
        if row['support_tickets'] > df['support_tickets'].quantile(0.75):
            factors.append(f"High number of support tickets ({row['support_tickets']})")
        
        if row['product_usage'] < 40:
            factors.append(f"Low product usage ({row['product_usage']}%)")
        
        days_since = self.calculate_days_since_contact(row['last_contact'])
        if days_since > 60:
            factors.append(f"No contact in {days_since} days")
        
        # Check contract expiration
        try:
            contract_end = pd.to_datetime(row.get('contract_end', ''))
            days_to_expiry = (contract_end - datetime.now()).days
            if 0 < days_to_expiry < 90:
                factors.append(f"Contract expiring in {days_to_expiry} days")
        except:
            pass
        
        return factors if factors else ["No significant risk factors identified"]
    
    def get_recommended_actions(self, row: pd.Series, risk_factors: List[str]) -> List[str]:
        """Get recommended actions based on risk factors"""
        actions = []
        
        if row['engagement_score'] < 50:
            actions.append("Schedule a check-in call to understand their needs and challenges")
            actions.append("Offer a product training session or best practices webinar")
        
        if row['renewal_probability'] < 0.4:
            actions.append("Initiate renewal conversation early - offer incentives for early renewal")
            actions.append("Identify key stakeholders and decision makers for renewal")
        
        if row['support_tickets'] > 10:
            actions.append("Review support tickets and address root causes")
            actions.append("Assign a dedicated success manager to improve experience")
        
        if row['product_usage'] < 40:
            actions.append("Conduct a usage analysis and identify underutilized features")
            actions.append("Provide case studies showing ROI from similar companies")
        
        days_since = self.calculate_days_since_contact(row['last_contact'])
        if days_since > 60:
            actions.append("Reach out immediately - send personalized email and schedule a call")
            actions.append("Share relevant industry insights or product updates")
        
        # Default actions if no specific factors
        if not actions:
            actions.append("Maintain regular check-ins")
            actions.append("Continue monitoring engagement metrics")
        
        return actions
    
    def categorize_risk_level(self, risk_score: float) -> str:
        """Categorize risk level based on score"""
        if risk_score >= 70:
            return "High"
        elif risk_score >= 40:
            return "Medium"
        else:
            return "Low"
    
    def analyze_churn_risk(self, df: pd.DataFrame) -> pd.DataFrame:
        """Main method to analyze churn risk for all companies"""
        results = []
        
        for idx, row in df.iterrows():
            risk_score = self.calculate_risk_score(row, df)
            risk_factors = self.identify_risk_factors(row, df)
            recommended_actions = self.get_recommended_actions(row, risk_factors)
            risk_level = self.categorize_risk_level(risk_score)
            
            result = row.to_dict()
            result['risk_score'] = risk_score
            result['risk_level'] = risk_level
            result['risk_factors'] = risk_factors
            result['recommended_actions'] = recommended_actions
            
            results.append(result)
        
        return pd.DataFrame(results)

