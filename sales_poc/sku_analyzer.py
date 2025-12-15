import pandas as pd
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
import numpy as np

class SKUAnalyzer:
    """Analyzes SKU-level data for product recommendations and sales forecasting"""
    
    def __init__(self):
        self.steel_categories = {
            'Carbon Steel': ['Hot Rolled', 'Cold Rolled', 'Galvanized', 'Structural'],
            'Stainless Steel': ['304 Grade', '316 Grade', '201 Grade', '430 Grade'],
            'Alloy Steel': ['4140', '4340', '8620', 'A36'],
            'Tool Steel': ['D2', 'M2', 'H13', 'A2'],
            'Specialty Steel': ['Weathering', 'AR400', 'AR500', 'Corten']
        }
    
    def load_sku_data(self) -> pd.DataFrame:
        """Load SKU-level sales data"""
        # Generate comprehensive SKU data
        skus = []
        
        # Carbon Steel SKUs
        for category, products in self.steel_categories.items():
            for product in products:
                        for thickness in ['0.125"', '0.25"', '0.5"', '1"', '2"']:
                            for width in ['48"', '60"', '72"', '96"']:
                                # Remove quotes from thickness and width for SKU code
                                thickness_clean = thickness.replace('"', '')
                                width_clean = width.replace('"', '')
                                sku_code = f"{category[:3].upper()}-{product[:3].upper()}-{thickness_clean}-{width_clean}"
                        
                        # Base pricing and demand
                        base_price = np.random.uniform(0.50, 3.50)  # $/lb
                        monthly_demand = np.random.uniform(5000, 50000)  # lbs
                        
                        skus.append({
                            'sku_code': sku_code,
                            'category': category,
                            'product': product,
                            'thickness': thickness,
                            'width': width,
                            'base_price_per_lb': round(base_price, 2),
                            'avg_monthly_demand_lbs': round(monthly_demand, 0),
                            'margin_pct': round(np.random.uniform(15, 35), 1),
                            'inventory_turns': round(np.random.uniform(4, 12), 1)
                        })
        
        return pd.DataFrame(skus)
    
    def get_customer_sku_purchases(self, customer_name: str, sku_df: pd.DataFrame) -> pd.DataFrame:
        """Get SKU purchase history for a specific customer"""
        # Simulate customer purchases - some customers buy specific categories
        np.random.seed(hash(customer_name) % 1000)
        
        # Select relevant SKUs based on customer (some bias toward certain categories)
        customer_skus = sku_df.sample(n=min(50, len(sku_df)), random_state=hash(customer_name) % 1000)
        
        purchases = []
        for _, sku in customer_skus.iterrows():
            # Historical purchases (last 12 months)
            for month_offset in range(12, 0, -1):
                month_date = datetime.now() - timedelta(days=30 * month_offset)
                
                # Some months have no purchases (churn indicator)
                if np.random.random() > 0.3:  # 70% chance of purchase
                    quantity = np.random.uniform(1000, 10000)  # lbs
                    price = sku['base_price_per_lb'] * np.random.uniform(0.95, 1.05)
                    
                    purchases.append({
                        'customer_name': customer_name,
                        'sku_code': sku['sku_code'],
                        'category': sku['category'],
                        'product': sku['product'],
                        'purchase_date': month_date.strftime('%Y-%m-%d'),
                        'quantity_lbs': round(quantity, 0),
                        'price_per_lb': round(price, 2),
                        'total_value': round(quantity * price, 2),
                        'month': month_date.strftime('%Y-%m')
                    })
        
        return pd.DataFrame(purchases)
    
    def analyze_product_recommendations(
        self, 
        customer_name: str, 
        customer_purchases: pd.DataFrame,
        all_skus: pd.DataFrame,
        churn_probability: float
    ) -> List[Dict]:
        """Generate product-level recommendations for a customer"""
        recommendations = []
        
        if len(customer_purchases) == 0:
            return recommendations
        
        # Analyze purchase patterns
        category_purchases = customer_purchases.groupby('category').agg({
            'total_value': 'sum',
            'quantity_lbs': 'sum',
            'purchase_date': 'max'
        }).reset_index()
        
        # Find categories customer buys but could buy more
        for _, cat_purchase in category_purchases.iterrows():
            category = cat_purchase['category']
            
            # Get all SKUs in this category customer hasn't bought
            customer_skus = set(customer_purchases['sku_code'].unique())
            category_skus = all_skus[all_skus['category'] == category]
            available_skus = category_skus[~category_skus['sku_code'].isin(customer_skus)]
            
            if len(available_skus) > 0:
                # Recommend top SKUs by demand and margin
                top_skus = available_skus.nlargest(3, 'avg_monthly_demand_lbs')
                
                for _, sku in top_skus.iterrows():
                    potential_value = sku['avg_monthly_demand_lbs'] * sku['base_price_per_lb'] * 12
                    
                    recommendations.append({
                        'sku_code': sku['sku_code'],
                        'category': category,
                        'product': sku['product'],
                        'recommendation_type': 'Upsell - Same Category',
                        'potential_annual_value': round(potential_value, 2),
                        'reason': f"Customer buys {category} but hasn't purchased this high-demand SKU",
                        'priority': 'High' if potential_value > 50000 else 'Medium'
                    })
        
        # Cross-category recommendations
        top_categories = category_purchases.nlargest(2, 'total_value')['category'].tolist()
        
        for category in list(self.steel_categories.keys()):
            if category not in top_categories:
                # Find complementary categories
                category_skus = all_skus[all_skus['category'] == category]
                if len(category_skus) > 0:
                    top_sku = category_skus.nlargest(1, 'avg_monthly_demand_lbs').iloc[0]
                    potential_value = top_sku['avg_monthly_demand_lbs'] * top_sku['base_price_per_lb'] * 12
                    
                    recommendations.append({
                        'sku_code': top_sku['sku_code'],
                        'category': category,
                        'product': top_sku['product'],
                        'recommendation_type': 'Cross-Sell - New Category',
                        'potential_annual_value': round(potential_value, 2),
                        'reason': f"Expand into {category} category - high demand product",
                        'priority': 'Medium'
                    })
        
        # Sort by potential value
        recommendations.sort(key=lambda x: x['potential_annual_value'], reverse=True)
        
        return recommendations[:10]  # Top 10 recommendations
    
    def calculate_forecast_impact(
        self,
        customers_data: List[Dict],
        customer_purchases: Dict[str, pd.DataFrame],
        all_skus: pd.DataFrame
    ) -> Dict:
        """Calculate sales forecast impact from churn predictions"""
        
        # Aggregate all purchases by category and SKU
        category_forecast = {}
        sku_forecast = {}
        
        for customer in customers_data:
            customer_name = customer['company_name']
            churn_prob = customer.get('renewal_probability', 0.5)
            risk_level = 'High' if churn_prob < 0.4 else 'Medium' if churn_prob < 0.7 else 'Low'
            
            if customer_name in customer_purchases:
                purchases = customer_purchases[customer_name]
                
                # Calculate annual value by category
                annual_by_category = purchases.groupby('category')['total_value'].sum() * 12
                annual_by_sku = purchases.groupby('sku_code')['total_value'].sum() * 12
                
                for category, value in annual_by_category.items():
                    if category not in category_forecast:
                        category_forecast[category] = {
                            'baseline_annual': 0,
                            'at_risk_annual': 0,
                            'high_risk_customers': [],
                            'medium_risk_customers': []
                        }
                    
                    category_forecast[category]['baseline_annual'] += value
                    
                    if risk_level == 'High':
                        category_forecast[category]['at_risk_annual'] += value * (1 - churn_prob)
                        category_forecast[category]['high_risk_customers'].append({
                            'customer': customer_name,
                            'annual_value': value,
                            'churn_prob': churn_prob
                        })
                    elif risk_level == 'Medium':
                        category_forecast[category]['at_risk_annual'] += value * (1 - churn_prob)
                        category_forecast[category]['medium_risk_customers'].append({
                            'customer': customer_name,
                            'annual_value': value,
                            'churn_prob': churn_prob
                        })
                
                for sku_code, value in annual_by_sku.items():
                    if sku_code not in sku_forecast:
                        sku_forecast[sku_code] = {
                            'baseline_annual': 0,
                            'at_risk_annual': 0,
                            'category': purchases[purchases['sku_code'] == sku_code]['category'].iloc[0],
                            'at_risk_customers': []
                        }
                    
                    sku_forecast[sku_code]['baseline_annual'] += value
                    sku_forecast[sku_code]['at_risk_annual'] += value * (1 - churn_prob)
                    
                    if risk_level in ['High', 'Medium']:
                        sku_forecast[sku_code]['at_risk_customers'].append({
                            'customer': customer_name,
                            'annual_value': value,
                            'churn_prob': churn_prob
                        })
        
        # Calculate impact metrics
        for category in category_forecast:
            forecast = category_forecast[category]
            forecast['impact_amount'] = forecast['baseline_annual'] - forecast['at_risk_annual']
            forecast['impact_pct'] = (forecast['impact_amount'] / forecast['baseline_annual'] * 100) if forecast['baseline_annual'] > 0 else 0
        
        for sku_code in sku_forecast:
            forecast = sku_forecast[sku_code]
            forecast['impact_amount'] = forecast['baseline_annual'] - forecast['at_risk_annual']
            forecast['impact_pct'] = (forecast['impact_amount'] / forecast['baseline_annual'] * 100) if forecast['baseline_annual'] > 0 else 0
        
        return {
            'category_forecast': category_forecast,
            'sku_forecast': sku_forecast
        }
    
    def identify_growth_opportunities(
        self,
        forecast_data: Dict,
        all_skus: pd.DataFrame,
        min_customers: int = 3
    ) -> List[Dict]:
        """Identify opportunities to grow categories through multiple customers"""
        opportunities = []
        
        category_forecast = forecast_data['category_forecast']
        
        for category, forecast in category_forecast.items():
            # Find categories with positive trend but at-risk customers
            if forecast['baseline_annual'] > 0:
                # Count how many customers could be targeted
                high_risk_count = len(forecast['high_risk_customers'])
                medium_risk_count = len(forecast['medium_risk_customers'])
                total_at_risk = high_risk_count + medium_risk_count
                
                if total_at_risk >= min_customers:
                    # Calculate recovery potential
                    recovery_potential = forecast['impact_amount'] * 0.8  # Assume 80% recovery possible
                    
                    # Get top SKUs in this category for recommendations
                    category_skus = all_skus[all_skus['category'] == category]
                    top_skus = category_skus.nlargest(5, 'avg_monthly_demand_lbs')
                    
                    opportunities.append({
                        'category': category,
                        'trend': 'Growing' if forecast['baseline_annual'] > 100000 else 'Stable',
                        'baseline_annual': forecast['baseline_annual'],
                        'at_risk_amount': forecast['impact_amount'],
                        'at_risk_pct': forecast['impact_pct'],
                        'at_risk_customers': total_at_risk,
                        'high_risk_customers': high_risk_count,
                        'recovery_potential': round(recovery_potential, 2),
                        'recommended_skus': top_skus[['sku_code', 'product', 'avg_monthly_demand_lbs']].to_dict('records'),
                        'action': f"Focus retention efforts on {total_at_risk} at-risk customers to preserve ${forecast['impact_amount']:,.0f} in annual revenue"
                    })
        
        # Sort by impact amount
        opportunities.sort(key=lambda x: x['at_risk_amount'], reverse=True)
        
        return opportunities

