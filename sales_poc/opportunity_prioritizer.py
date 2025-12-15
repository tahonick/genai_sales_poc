import pandas as pd
from typing import Dict, List
import re

class OpportunityPrioritizer:
    """Prioritizes sales opportunities based on company fit and product alignment"""
    
    def __init__(self):
        self.industry_keywords = {
            'Technology': ['software', 'tech', 'saas', 'platform', 'digital', 'cloud', 'ai', 'automation'],
            'Data & Analytics': ['data', 'analytics', 'insights', 'business intelligence', 'reporting', 'metrics'],
            'Cybersecurity': ['security', 'cyber', 'protection', 'compliance', 'privacy', 'threat'],
            'Financial Services': ['finance', 'banking', 'payment', 'transaction', 'financial', 'accounting'],
            'Retail': ['retail', 'ecommerce', 'customer', 'sales', 'inventory', 'merchandise'],
            'Healthcare': ['health', 'medical', 'patient', 'clinical', 'healthcare', 'hospital'],
            'Manufacturing': ['manufacturing', 'production', 'supply chain', 'operations', 'factory'],
            'Education': ['education', 'learning', 'student', 'academic', 'school', 'university']
        }
    
    def calculate_fit_score(self, company_data: Dict, product_info: str) -> float:
        """Calculate how well the company fits with the product"""
        score = 0.0
        factors = []
        
        # Industry alignment (30 points)
        industry = company_data.get('industry', '').lower()
        product_lower = product_info.lower()
        
        industry_match = False
        for keyword in self.industry_keywords.get(company_data.get('industry', ''), []):
            if keyword in product_lower:
                industry_match = True
                break
        
        if industry_match:
            score += 30
            factors.append("Strong industry alignment")
        else:
            score += 15
            factors.append("Moderate industry alignment")
        
        # Company size fit (25 points)
        employees = company_data.get('employees', 0)
        revenue = company_data.get('revenue', 0)
        
        # Ideal size: 100-500 employees, $20M-$100M revenue
        if 100 <= employees <= 500 and 20000000 <= revenue <= 100000000:
            score += 25
            factors.append("Ideal company size")
        elif 50 <= employees <= 1000 and 10000000 <= revenue <= 200000000:
            score += 18
            factors.append("Good company size")
        else:
            score += 10
            factors.append("Acceptable company size")
        
        # Revenue potential (20 points)
        if revenue >= 50000000:
            score += 20
            factors.append("High revenue potential")
        elif revenue >= 20000000:
            score += 15
            factors.append("Moderate revenue potential")
        else:
            score += 8
            factors.append("Lower revenue potential")
        
        # Engagement indicators (15 points)
        engagement = company_data.get('engagement_score', 50)
        if engagement > 70:
            score += 15
            factors.append("High engagement potential")
        elif engagement > 50:
            score += 10
            factors.append("Moderate engagement potential")
        else:
            score += 5
            factors.append("Lower engagement potential")
        
        # Product usage alignment (10 points)
        # Check if product keywords match company needs
        product_keywords = ['analytics', 'automation', 'crm', 'workflow', 'integration', 'insights']
        keyword_matches = sum(1 for kw in product_keywords if kw in product_lower)
        score += min(10, keyword_matches * 2)
        
        return min(100, score)
    
    def estimate_potential_value(self, company_data: Dict) -> float:
        """Estimate potential contract value based on company size"""
        employees = company_data.get('employees', 0)
        revenue = company_data.get('revenue', 0)
        
        # Base value on employees and revenue
        base_value = revenue * 0.001  # 0.1% of revenue
        employee_value = employees * 200  # $200 per employee
        
        potential_value = (base_value + employee_value) / 2
        
        # Cap at reasonable ranges
        if potential_value < 20000:
            potential_value = 20000
        elif potential_value > 200000:
            potential_value = 200000
        
        return round(potential_value, 0)
    
    def calculate_conversion_likelihood(self, company_data: Dict, fit_score: float) -> float:
        """Estimate likelihood of conversion"""
        base_likelihood = fit_score * 0.5  # Base from fit score
        
        # Adjust based on company characteristics
        employees = company_data.get('employees', 0)
        if 100 <= employees <= 500:
            base_likelihood += 10  # Sweet spot
        
        revenue = company_data.get('revenue', 0)
        if 20000000 <= revenue <= 100000000:
            base_likelihood += 10
        
        # If existing customer, higher likelihood
        if company_data.get('contract_value', 0) > 0:
            base_likelihood += 15
        
        return min(95, max(5, base_likelihood))
    
    def identify_opportunity_reasons(self, company_data: Dict, product_info: str) -> List[str]:
        """Identify why this is a good opportunity"""
        reasons = []
        
        industry = company_data.get('industry', '')
        employees = company_data.get('employees', 0)
        revenue = company_data.get('revenue', 0)
        
        # Size-based reasons
        if 100 <= employees <= 500:
            reasons.append(f"Optimal company size ({employees} employees) for our solution")
        
        if revenue >= 50000000:
            reasons.append(f"Large revenue base (${revenue/1000000:.1f}M) indicates budget availability")
        
        # Industry reasons
        if industry:
            reasons.append(f"{industry} industry aligns with our target market")
        
        # Engagement reasons
        engagement = company_data.get('engagement_score', 50)
        if engagement > 60:
            reasons.append(f"High engagement potential ({engagement}/100)")
        elif engagement < 40:
            reasons.append("Opportunity to improve engagement with better solution")
        
        # Contract status
        if company_data.get('contract_value', 0) > 0:
            reasons.append("Existing customer - opportunity for expansion or renewal")
        else:
            reasons.append("New prospect - opportunity to establish relationship")
        
        return reasons
    
    def generate_recommended_approach(self, company_data: Dict, product_info: str) -> str:
        """Generate recommended sales approach"""
        industry = company_data.get('industry', '')
        employees = company_data.get('employees', 0)
        
        approach = f"Target {company_data.get('company_name', 'this company')} with a consultative approach. "
        
        if industry:
            approach += f"Focus on {industry}-specific use cases and ROI. "
        
        if employees >= 200:
            approach += "Engage with multiple stakeholders including C-level executives. "
        else:
            approach += "Focus on decision-makers and key influencers. "
        
        approach += "Highlight how our solution addresses their specific pain points and provides measurable value. "
        approach += "Consider offering a pilot program or demo tailored to their industry needs."
        
        return approach
    
    def prioritize_opportunities(self, df: pd.DataFrame, product_info: str) -> List[Dict]:
        """Main method to prioritize all opportunities"""
        opportunities = []
        
        for idx, row in df.iterrows():
            company_data = row.to_dict()
            
            fit_score = self.calculate_fit_score(company_data, product_info)
            potential_value = self.estimate_potential_value(company_data)
            conversion_likelihood = self.calculate_conversion_likelihood(company_data, fit_score)
            
            # Priority score combines all factors
            priority_score = (
                fit_score * 0.4 +
                (potential_value / 200000) * 100 * 0.3 +
                conversion_likelihood * 0.3
            )
            
            opportunity = {
                'company_name': company_data.get('company_name', ''),
                'industry': company_data.get('industry', ''),
                'location': company_data.get('location', 'N/A'),
                'employees': company_data.get('employees', 0),
                'revenue': company_data.get('revenue', 0),
                'fit_score': round(fit_score, 1),
                'potential_value': potential_value,
                'conversion_likelihood': round(conversion_likelihood, 1),
                'priority_score': round(priority_score, 1),
                'opportunity_reasons': self.identify_opportunity_reasons(company_data, product_info),
                'recommended_approach': self.generate_recommended_approach(company_data, product_info)
            }
            
            opportunities.append(opportunity)
        
        # Sort by priority score (descending)
        opportunities.sort(key=lambda x: x['priority_score'], reverse=True)
        
        return opportunities

