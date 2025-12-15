import streamlit as st
import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
import random
from typing import Dict, List, Optional
import openai
from io import StringIO

# Import config first
from config import PRODUCT_INFO, SALES_REP_SCENARIOS

# Import modules
from churn_risk import ChurnRiskAnalyzer
from opportunity_prioritizer import OpportunityPrioritizer
from email_generator import EmailGenerator
from sku_analyzer import SKUAnalyzer

# Page configuration
st.set_page_config(
    page_title="Sales Assistant Pro",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'companies_data' not in st.session_state:
    st.session_state.companies_data = None
# Product info is now native - loaded from config
if 'product_info' not in st.session_state:
    st.session_state.product_info = PRODUCT_INFO
if 'rep_name' not in st.session_state:
    st.session_state.rep_name = ""
if 'rep_email' not in st.session_state:
    st.session_state.rep_email = ""

# Custom CSS for better UI - Sales Rep Optimized
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #666;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .action-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 0.75rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .priority-high {
        background-color: #fee;
        border-left: 4px solid #d62728;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
    }
    .priority-medium {
        background-color: #fff4e6;
        border-left: 4px solid #ff7f0e;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
    }
    .priority-low {
        background-color: #f0f9ff;
        border-left: 4px solid #2ca02c;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
    }
    .risk-high {
        color: #d62728;
        font-weight: bold;
    }
    .risk-medium {
        color: #ff7f0e;
        font-weight: bold;
    }
    .risk-low {
        color: #2ca02c;
        font-weight: bold;
    }
    .scenario-card {
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 0.5rem;
        padding: 1rem;
        margin-bottom: 1rem;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    .scenario-card:hover {
        background-color: #e9ecef;
        border-color: #1f77b4;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .value-badge {
        background-color: #28a745;
        color: white;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-size: 0.85rem;
        margin-left: 0.5rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 0.5rem;
        font-weight: 600;
    }
    </style>
""", unsafe_allow_html=True)

def load_sample_data():
    """Load sample company data - Steel industry customers"""
    return [
        {
            "company_name": "Midwest Fabrication Works",
            "industry": "Steel Fabrication",
            "revenue": 45000000,
            "employees": 280,
            "contract_value": 0,
            "contract_start": "2022-08-01",
            "contract_end": "2025-07-31",
            "last_contact": "2024-09-20",
            "engagement_score": 68,
            "support_tickets": 8,
            "product_usage": 62,
            "renewal_probability": 0.72,
            "location": "Cleveland, OH",
            "annual_purchase_value": 1850000,
            "customer_type": "Steel Fabricator"
        },
        {
            "company_name": "Great Lakes Construction Supply",
            "industry": "Construction Materials",
            "revenue": 32000000,
            "employees": 195,
            "contract_value": 0,
            "contract_start": "2023-02-15",
            "contract_end": "2024-12-31",
            "last_contact": "2024-07-10",
            "engagement_score": 45,
            "support_tickets": 21,
            "product_usage": 35,
            "renewal_probability": 0.28,
            "location": "Milwaukee, WI",
            "annual_purchase_value": 1250000,
            "customer_type": "Construction Supplier"
        },
        {
            "company_name": "Precision Machine & Tool",
            "industry": "Manufacturing",
            "revenue": 68000000,
            "employees": 420,
            "contract_value": 0,
            "contract_start": "2021-11-01",
            "contract_end": "2024-11-30",
            "last_contact": "2024-08-05",
            "engagement_score": 52,
            "support_tickets": 16,
            "product_usage": 48,
            "renewal_probability": 0.42,
            "location": "Grand Rapids, MI",
            "annual_purchase_value": 2650000,
            "customer_type": "Manufacturer"
        },
        {
            "company_name": "Atlantic Bridge Builders",
            "industry": "Infrastructure Construction",
            "revenue": 125000000,
            "employees": 650,
            "contract_value": 0,
            "contract_start": "2023-05-01",
            "contract_end": "2025-04-30",
            "last_contact": "2024-10-28",
            "engagement_score": 78,
            "support_tickets": 5,
            "product_usage": 72,
            "renewal_probability": 0.81,
            "location": "Philadelphia, PA",
            "annual_purchase_value": 4200000,
            "customer_type": "Construction Company"
        },
        {
            "company_name": "Rust Belt Welding Co",
            "industry": "Steel Fabrication",
            "revenue": 28000000,
            "employees": 165,
            "contract_value": 0,
            "contract_start": "2023-09-15",
            "contract_end": "2024-12-15",
            "last_contact": "2024-06-22",
            "engagement_score": 38,
            "support_tickets": 18,
            "product_usage": 32,
            "renewal_probability": 0.25,
            "location": "Pittsburgh, PA",
            "annual_purchase_value": 980000,
            "customer_type": "Steel Fabricator"
        },
        {
            "company_name": "Pacific Shipyard Services",
            "industry": "Marine Construction",
            "revenue": 95000000,
            "employees": 480,
            "contract_value": 0,
            "contract_start": "2022-03-01",
            "contract_end": "2025-02-28",
            "last_contact": "2024-11-08",
            "engagement_score": 85,
            "support_tickets": 3,
            "product_usage": 78,
            "renewal_probability": 0.88,
            "location": "Portland, OR",
            "annual_purchase_value": 3800000,
            "customer_type": "Marine Construction"
        },
        {
            "company_name": "AutoFrame Manufacturing",
            "industry": "Automotive Manufacturing",
            "revenue": 145000000,
            "employees": 750,
            "contract_value": 0,
            "contract_start": "2023-01-10",
            "contract_end": "2024-11-30",
            "last_contact": "2024-05-18",
            "engagement_score": 58,
            "support_tickets": 12,
            "product_usage": 52,
            "renewal_probability": 0.48,
            "location": "Detroit, MI",
            "annual_purchase_value": 3200000,
            "customer_type": "Manufacturer"
        },
        {
            "company_name": "Mountain State Steel Erectors",
            "industry": "Steel Erection",
            "revenue": 22000000,
            "employees": 135,
            "contract_value": 0,
            "contract_start": "2024-01-15",
            "contract_end": "2025-06-30",
            "last_contact": "2024-11-12",
            "engagement_score": 72,
            "support_tickets": 6,
            "product_usage": 68,
            "renewal_probability": 0.75,
            "location": "Denver, CO",
            "annual_purchase_value": 1150000,
            "customer_type": "Steel Erector"
        },
        {
            "company_name": "Heavy Equipment Manufacturing Corp",
            "industry": "Heavy Equipment Manufacturing",
            "revenue": 85000000,
            "employees": 320,
            "contract_value": 0,
            "contract_start": "2022-01-01",
            "contract_end": "2025-12-31",
            "last_contact": "2024-09-15",
            "engagement_score": 58,
            "support_tickets": 22,
            "product_usage": 52,
            "renewal_probability": 0.48,
            "location": "Pittsburgh, PA",
            "annual_purchase_value": 2800000,
            "customer_type": "Manufacturer"
        },
        {
            "company_name": "Great Plains Infrastructure Group",
            "industry": "Infrastructure Construction",
            "revenue": 120000000,
            "employees": 450,
            "contract_value": 0,
            "contract_start": "2021-06-01",
            "contract_end": "2025-08-31",
            "last_contact": "2024-10-25",
            "engagement_score": 78,
            "support_tickets": 6,
            "product_usage": 68,
            "renewal_probability": 0.75,
            "location": "Kansas City, MO",
            "annual_purchase_value": 4200000,
            "customer_type": "Construction Company"
        },
        {
            "company_name": "Chicago Metal Works",
            "industry": "Steel Fabrication",
            "revenue": 65000000,
            "employees": 280,
            "contract_value": 0,
            "contract_start": "2023-03-15",
            "contract_end": "2024-12-31",
            "last_contact": "2024-07-20",
            "engagement_score": 45,
            "support_tickets": 18,
            "product_usage": 38,
            "renewal_probability": 0.32,
            "location": "Chicago, IL",
            "annual_purchase_value": 1950000,
            "customer_type": "Steel Fabricator"
        }
    ]

def main():
    st.markdown('<p class="main-header">📊 Sales Assistant Pro</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Your AI-Powered Sales Intelligence Platform</p>', unsafe_allow_html=True)
    
    # Sidebar - Sales Rep Personas & Configuration
    with st.sidebar:
        st.header("👤 Demo Scenarios")
        st.caption("Select a sales rep persona to see how the platform drives value")
        
        # Sales Rep Persona Selector
        selected_scenario = st.radio(
            "Choose a scenario:",
            options=[s["name"] for s in SALES_REP_SCENARIOS],
            key="scenario_selector"
        )
        
        # Display selected scenario details
        scenario = next(s for s in SALES_REP_SCENARIOS if s["name"] == selected_scenario)
        
        with st.expander(f"📋 {scenario['scenario']}", expanded=True):
            st.write(f"**Role:** {scenario['role']}")
            st.write(f"**Scenario:** {scenario['scenario']}")
            st.write(f"**Description:** {scenario['description']}")
            
            st.markdown("**💡 Value Drivers:**")
            for driver in scenario['value_drivers']:
                st.write(f"• {driver}")
        
        st.divider()
        
        st.header("⚙️ Settings")
        st.session_state.rep_name = st.text_input("Your Name", value=st.session_state.rep_name or scenario['name'].split(' - ')[0])
        st.session_state.rep_email = st.text_input("Your Email", value=st.session_state.rep_email or f"{scenario['name'].split(' - ')[0].lower().replace(' ', '.')}@company.com")
        
        st.divider()
        
        st.subheader("🔑 OpenAI API Key")
        st.caption("Required for AI-powered email generation")
        api_key = st.text_input("Enter API Key", type="password", help="Required for email generation", key="api_key_input")
        if api_key:
            openai.api_key = api_key
            st.session_state.openai_key = api_key
            st.success("✓ API key configured")
        else:
            st.info("💡 Enter API key to enable AI email generation")
        
        st.divider()
        
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.session_state.companies_data = load_sample_data()
            st.rerun()
    
    # Main navigation
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🏠 Dashboard", "⚠️ Churn Risk", "🎯 Opportunities", "📦 Product Intelligence", "✉️ Email Generator"])
    
    # Load data if not already loaded
    if st.session_state.companies_data is None:
        st.session_state.companies_data = load_sample_data()
    
    # Dashboard Tab - Action-Oriented Sales Rep View
    with tab1:
        companies_df = pd.DataFrame(st.session_state.companies_data)
        
        # Action-Oriented Header
        st.markdown("### 🎯 What Needs Your Attention Today?")
        st.caption("Prioritized actions to maximize your impact")
        
        # Quick Stats Row
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            high_risk = len(companies_df[companies_df['renewal_probability'] < 0.4])
            st.metric("🚨 High Risk", high_risk, delta=f"{high_risk} need attention", delta_color="inverse")
        
        with col2:
            # Handle NaN values properly
            total_value = companies_df.apply(
                lambda x: x.get('annual_purchase_value', 0) if pd.notna(x.get('annual_purchase_value')) and x.get('annual_purchase_value', 0) > 0 
                         else (x.get('contract_value', 0) if pd.notna(x.get('contract_value')) else 0),
                axis=1
            ).sum()
            st.metric("💰 Total Value", f"${total_value:,.0f}")
        
        with col3:
            opportunities = len(companies_df[companies_df['renewal_probability'] >= 0.6])
            st.metric("✨ Opportunities", opportunities, delta=f"{opportunities} expansion ready")
        
        with col4:
            avg_engagement = companies_df['engagement_score'].mean()
            st.metric("📊 Avg Engagement", f"{avg_engagement:.0f}/100")
        
        st.divider()
        
        # Priority Actions Section
        st.subheader("⚡ Priority Actions")
        
        # Analyze churn risk for prioritization
        analyzer = ChurnRiskAnalyzer()
        risk_analysis = analyzer.analyze_churn_risk(companies_df)
        high_risk_accounts = risk_analysis[risk_analysis['risk_level'] == 'High'].sort_values('risk_score', ascending=False)
        
        if len(high_risk_accounts) > 0:
            st.markdown("#### 🔴 High Priority - Immediate Action Required")
            for idx, row in high_risk_accounts.head(5).iterrows():
                with st.container():
                    col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                    
                    with col1:
                        st.write(f"**{row['company_name']}**")
                        st.caption(f"{row['industry']} • Risk Score: {row['risk_score']:.1f}/100")
                    
                    with col2:
                        # Handle both annual_purchase_value and contract_value, with proper NaN handling
                        value = 0
                        if pd.notna(row.get('annual_purchase_value')) and row.get('annual_purchase_value', 0) > 0:
                            value = row.get('annual_purchase_value', 0)
                        elif pd.notna(row.get('contract_value')) and row.get('contract_value', 0) > 0:
                            value = row.get('contract_value', 0)
                        if value > 0:
                            st.metric("Annual Value", f"${value:,.0f}")
                        else:
                            st.metric("Annual Value", "N/A")
                    
                    with col3:
                        st.write(f"**Risk Factors:** {len(row['risk_factors'])} identified")
                        if row['risk_factors']:
                            st.caption(row['risk_factors'][0][:50] + "...")
                    
                    with col4:
                        if st.button("📧 Email", key=f"email_{row['company_name']}", use_container_width=True):
                            st.session_state.action_company = row['company_name']
                            st.session_state.action_email_type = "Churn Prevention"  # Auto-select for high-risk
                            st.session_state.action_from_churn = True
                            st.session_state.auto_generate_needed = True
                            st.session_state.go_to_email = True
                            st.success(f"📧 Ready to email {row['company_name']}. Go to Email Generator tab!")
                    
                    st.divider()
        
        # Opportunities Section
        st.subheader("✨ Top Opportunities")
        prioritizer = OpportunityPrioritizer()
        opportunities = prioritizer.prioritize_opportunities(companies_df, st.session_state.product_info)
        
        for idx, opp in enumerate(opportunities[:5], 1):
            with st.container():
                col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                
                with col1:
                    st.write(f"**#{idx} {opp['company_name']}**")
                    st.caption(f"{opp['industry']} • Score: {opp['priority_score']:.1f}/100")
                
                with col2:
                    st.metric("Potential Value", f"${opp['potential_value']:,.0f}")
                    st.caption(f"{opp['conversion_likelihood']:.1f}% conversion likelihood")
                
                with col3:
                    st.write("**Why:**")
                    if opp['opportunity_reasons']:
                        st.caption(opp['opportunity_reasons'][0][:60] + "...")
                
                with col4:
                    if st.button("📧 Email", key=f"opp_email_{opp['company_name']}", use_container_width=True):
                        st.session_state.action_company = opp['company_name']
                        st.session_state.action_email_type = "Cold Outreach"  # Auto-select for opportunities
                        st.session_state.action_from_churn = False
                        st.session_state.auto_generate_needed = True
                        st.session_state.go_to_email = True
                        st.success(f"📧 Ready to email {opp['company_name']}. Go to Email Generator tab!")
                
                st.divider()
        
        # Account Overview (Collapsible)
        with st.expander("📋 Full Account Overview"):
            display_df = companies_df[['company_name', 'industry', 'contract_value', 'engagement_score', 'renewal_probability', 'last_contact']].copy()
            # Handle annual_purchase_value for steel customers
            if 'annual_purchase_value' in companies_df.columns:
                display_df['value'] = companies_df.apply(
                    lambda x: x.get('annual_purchase_value', 0) if x.get('annual_purchase_value', 0) > 0 else x.get('contract_value', 0),
                    axis=1
                )
                display_df = display_df.drop('contract_value', axis=1)
                display_df = display_df.rename(columns={'value': 'Annual Value'})
            else:
                display_df = display_df.rename(columns={'contract_value': 'Annual Value'})
            
            display_df['renewal_probability'] = display_df['renewal_probability'].apply(lambda x: f"{x*100:.0f}%")
            display_df.columns = ['Company', 'Industry', 'Annual Value', 'Engagement', 'Renewal Prob', 'Last Contact']
            st.dataframe(display_df, use_container_width=True, hide_index=True)
    
    # Churn Risk Tab - Action-Oriented
    with tab2:
        st.header("⚠️ Churn Risk Analysis")
        st.caption("Identify and act on at-risk accounts before it's too late")
        
        analyzer = ChurnRiskAnalyzer()
        companies_df = pd.DataFrame(st.session_state.companies_data)
        
        # Analyze churn risk
        risk_analysis = analyzer.analyze_churn_risk(companies_df)
        
        # Display high-risk accounts
        high_risk = risk_analysis[risk_analysis['risk_level'] == 'High'].sort_values('risk_score', ascending=False)
        medium_risk = risk_analysis[risk_analysis['risk_level'] == 'Medium']
        low_risk = risk_analysis[risk_analysis['risk_level'] == 'Low']
        
        # Risk Summary Metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            total_at_risk_value = high_risk.apply(
                lambda x: x.get('annual_purchase_value', 0) if pd.notna(x.get('annual_purchase_value')) and x.get('annual_purchase_value', 0) > 0 
                         else (x.get('contract_value', 0) if pd.notna(x.get('contract_value')) else 0),
                axis=1
            ).sum()
            st.metric("🚨 High Risk", len(high_risk), delta=f"${total_at_risk_value:,.0f} at risk", delta_color="inverse")
        with col2:
            st.metric("🟡 Medium Risk", len(medium_risk))
        with col3:
            st.metric("🟢 Low Risk", len(low_risk))
        with col4:
            total_value = risk_analysis.apply(
                lambda x: x.get('annual_purchase_value', 0) if pd.notna(x.get('annual_purchase_value')) and x.get('annual_purchase_value', 0) > 0 
                         else (x.get('contract_value', 0) if pd.notna(x.get('contract_value')) else 0),
                axis=1
            ).sum()
            st.metric("💰 Total Portfolio", f"${total_value:,.0f}")
        
        st.divider()
        
        # High Risk Accounts - Action Required
        if len(high_risk) > 0:
            st.subheader("🔴 High Risk Accounts - Immediate Action Required")
            st.caption("These accounts need your attention today")
            
            for idx, row in high_risk.iterrows():
                # Handle NaN values properly
                value = 0
                if pd.notna(row.get('annual_purchase_value')) and row.get('annual_purchase_value', 0) > 0:
                    value = row.get('annual_purchase_value', 0)
                elif pd.notna(row.get('contract_value')) and row.get('contract_value', 0) > 0:
                    value = row.get('contract_value', 0)
                
                with st.container():
                    col1, col2, col3 = st.columns([3, 2, 1])
                    
                    with col1:
                        st.write(f"**{row['company_name']}**")
                        st.caption(f"{row['industry']} • Risk Score: {row['risk_score']:.1f}/100")
                        if value > 0:
                            st.metric("Annual Value", f"${value:,.0f}")
                        else:
                            st.metric("Annual Value", "N/A")
                    
                    with col2:
                        st.write("**Top Risk Factors:**")
                        for factor in row['risk_factors'][:3]:
                            st.caption(f"• {factor}")
                    
                    with col3:
                        if st.button("📧 Email", key=f"churn_email_{row['company_name']}", use_container_width=True):
                            st.session_state.action_company = row['company_name']
                            st.session_state.action_email_type = "Churn Prevention"  # Auto-select for churn risk
                            st.session_state.action_from_churn = True
                            st.session_state.auto_generate_needed = True
                            st.session_state.go_to_email = True
                            st.success(f"📧 Ready to email {row['company_name']}. Go to Email Generator tab!")
                    
                    with st.expander("📋 Full Details & Actions"):
                        col_a, col_b = st.columns(2)
                        with col_a:
                            st.write("**All Risk Factors:**")
                            for factor in row['risk_factors']:
                                st.write(f"- {factor}")
                        with col_b:
                            st.write("**Recommended Actions:**")
                            for action in row['recommended_actions']:
                                st.write(f"- {action}")
                    
                    st.divider()
        else:
            st.success("✅ No high-risk accounts identified. Great job!")
        
        # Medium Risk Accounts
        if len(medium_risk) > 0:
            with st.expander(f"🟡 Medium Risk Accounts ({len(medium_risk)})"):
                display_medium = medium_risk[['company_name', 'industry', 'risk_score']].copy()
                display_medium['value'] = medium_risk.apply(
                    lambda x: x.get('annual_purchase_value', 0) if x.get('annual_purchase_value', 0) > 0 else x.get('contract_value', 0),
                    axis=1
                )
                display_medium.columns = ['Company', 'Industry', 'Risk Score', 'Annual Value']
                st.dataframe(display_medium, use_container_width=True, hide_index=True)
        
        # Low Risk Accounts
        if len(low_risk) > 0:
            with st.expander(f"🟢 Low Risk Accounts ({len(low_risk)})"):
                display_low = low_risk[['company_name', 'industry', 'risk_score']].copy()
                display_low['value'] = low_risk.apply(
                    lambda x: x.get('annual_purchase_value', 0) if x.get('annual_purchase_value', 0) > 0 else x.get('contract_value', 0),
                    axis=1
                )
                display_low.columns = ['Company', 'Industry', 'Risk Score', 'Annual Value']
                st.dataframe(display_low, use_container_width=True, hide_index=True)
    
    # Opportunities Tab
    with tab3:
        st.header("🎯 Sales Opportunities")
        
        prioritizer = OpportunityPrioritizer()
        companies_df = pd.DataFrame(st.session_state.companies_data)
        
        # Prioritize opportunities
        opportunities = prioritizer.prioritize_opportunities(
            companies_df,
            st.session_state.product_info
        )
        
        st.subheader("Prioritized Opportunities")
        st.write("Opportunities ranked by fit score, potential value, and likelihood to convert")
        
        # Display top opportunities
        for idx, opp in enumerate(opportunities[:10], 1):
            with st.expander(f"#{idx} {opp['company_name']} - Score: {opp['priority_score']:.1f}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Industry:** {opp['industry']}")
                    st.write(f"**Location:** {opp['location']}")
                    st.write(f"**Company Size:** {opp['employees']} employees")
                    st.write(f"**Revenue:** ${opp['revenue']:,.0f}")
                with col2:
                    st.write(f"**Fit Score:** {opp['fit_score']:.1f}/100")
                    st.write(f"**Potential Value:** ${opp['potential_value']:,.0f}")
                    st.write(f"**Conversion Likelihood:** {opp['conversion_likelihood']:.1f}%")
                
                st.write("**Why this opportunity:**")
                for reason in opp['opportunity_reasons']:
                    st.write(f"- {reason}")
                
                st.write("**Recommended Approach:**")
                st.write(opp['recommended_approach'])
    
    # Product Intelligence Tab
    with tab4:
        st.header("📦 Product Intelligence & SKU Analysis")
        
        sku_analyzer = SKUAnalyzer()
        companies_df = pd.DataFrame(st.session_state.companies_data)
        
        # Initialize SKU data
        if 'sku_data' not in st.session_state:
            with st.spinner("Loading SKU data..."):
                st.session_state.sku_data = sku_analyzer.load_sku_data()
                st.session_state.customer_purchases = {}
                # Generate purchase data for all steel industry customers
                # Include all customers that have annual_purchase_value (steel customers)
                steel_customers = companies_df[companies_df.get('annual_purchase_value', 0) > 0]
                for _, customer in steel_customers.iterrows():
                    st.session_state.customer_purchases[customer['company_name']] = \
                        sku_analyzer.get_customer_sku_purchases(customer['company_name'], st.session_state.sku_data)
        
        # Calculate forecast impact
        forecast_data = sku_analyzer.calculate_forecast_impact(
            st.session_state.companies_data,
            st.session_state.customer_purchases,
            st.session_state.sku_data
        )
        
        # Category Forecast Overview
        st.subheader("📊 Category Sales Forecast Impact")
        st.write("Impact of customer churn on category-level sales forecasts")
        
        category_forecast = forecast_data['category_forecast']
        if category_forecast:
            # Create summary table
            forecast_summary = []
            for category, forecast in category_forecast.items():
                if forecast['baseline_annual'] > 0:
                    forecast_summary.append({
                        'Category': category,
                        'Baseline Annual ($)': f"${forecast['baseline_annual']:,.0f}",
                        'At Risk ($)': f"${forecast['impact_amount']:,.0f}",
                        'Impact %': f"{forecast['impact_pct']:.1f}%",
                        'High Risk Customers': len(forecast['high_risk_customers']),
                        'Medium Risk Customers': len(forecast['medium_risk_customers'])
                    })
            
            if forecast_summary:
                forecast_df = pd.DataFrame(forecast_summary)
                st.dataframe(forecast_df, use_container_width=True, hide_index=True)
                
                # Visualize impact with interactive charts
                st.subheader("Category Forecast Visualization")
                
                categories = [f['Category'] for f in forecast_summary]
                
                # Category selector - shared for both charts
                category_options = ['All Categories'] + categories
                selected_category_display = st.selectbox(
                    "Select Category to View",
                    category_options,
                    index=0,
                    key="category_selector"
                )
                
                # Handle "All Categories" selection
                if selected_category_display == 'All Categories':
                    selected_category = None  # Will aggregate all
                    st.session_state.selected_category = None
                else:
                    selected_category = selected_category_display
                    st.session_state.selected_category = selected_category
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Bar chart - filterable
                    if selected_category:
                        # Show single category
                        baseline_val = category_forecast[selected_category]['baseline_annual']
                        at_risk_val = category_forecast[selected_category]['at_risk_annual']
                        chart_data = pd.DataFrame({
                            'Category': [selected_category],
                            'Baseline Forecast': [baseline_val],
                            'At-Risk Forecast': [at_risk_val]
                        })
                    else:
                        # Show all categories
                        baseline_values = [category_forecast[cat]['baseline_annual'] for cat in categories]
                        at_risk_values = [category_forecast[cat]['at_risk_annual'] for cat in categories]
                        chart_data = pd.DataFrame({
                            'Category': categories,
                            'Baseline Forecast': baseline_values,
                            'At-Risk Forecast': at_risk_values
                        })
                    
                    # Use plotly for interactive bar chart
                    try:
                        import plotly.graph_objects as go
                        import plotly.express as px
                        
                        fig_bar = go.Figure()
                        
                        fig_bar.add_trace(go.Bar(
                            x=chart_data['Category'],
                            y=chart_data['Baseline Forecast'],
                            name='Baseline Forecast',
                            marker_color='#1f77b4'
                        ))
                        
                        fig_bar.add_trace(go.Bar(
                            x=chart_data['Category'],
                            y=chart_data['At-Risk Forecast'],
                            name='At-Risk Forecast',
                            marker_color='#ff7f0e'
                        ))
                        
                        fig_bar.update_layout(
                            title='Category Sales Forecast Comparison',
                            xaxis_title='Category',
                            yaxis_title='Annual Sales ($)',
                            barmode='group',
                            height=400,
                            hovermode='x unified',
                            yaxis=dict(tickformat='$,.0f')
                        )
                        
                        st.plotly_chart(fig_bar, use_container_width=True, key="bar_chart")
                    except ImportError:
                        st.bar_chart(chart_data.set_index('Category'))
                
                with col2:
                    # Time series forecast chart with confidence intervals
                    st.write("**18-Month Forecast Trend**")
                    
                    # Handle "All Categories" - aggregate data
                    if selected_category and selected_category in category_forecast:
                        # Single category
                        forecast = category_forecast[selected_category]
                        baseline_monthly = forecast['baseline_annual'] / 12
                        at_risk_monthly = forecast['at_risk_annual'] / 12
                        impact_pct = forecast['impact_pct']
                        category_title = selected_category
                    else:
                        # Aggregate all categories
                        total_baseline = sum(category_forecast[cat]['baseline_annual'] for cat in categories)
                        total_at_risk = sum(category_forecast[cat]['at_risk_annual'] for cat in categories)
                        baseline_monthly = total_baseline / 12
                        at_risk_monthly = total_at_risk / 12
                        impact_pct = ((total_baseline - total_at_risk) / total_baseline * 100) if total_baseline > 0 else 0
                        category_title = "All Categories"
                    
                    if baseline_monthly > 0:
                        # Generate time series data - 12 months historical + 6 months forecast
                        months = pd.date_range(start='2024-01-01', periods=18, freq='M')
                        
                        # Historical data (first 12 months) - create realistic trend
                        # Start from baseline and show some growth/decline pattern
                        seed_value = hash(category_title) % 1000
                        np.random.seed(seed_value)
                        historical = []
                        base_trend = baseline_monthly
                        
                        # Create historical with realistic variation around baseline
                        for i in range(12):
                            # Realistic monthly variation (no strong trend, just noise)
                            variation = np.random.uniform(0.92, 1.08)  # ±8% monthly variation
                            monthly_value = base_trend * variation
                            historical.append(monthly_value)
                        
                        # Calculate moving average and trend from historical data
                        # Use last 3 months for short-term trend
                        recent_avg = np.mean(historical[-3:])
                        # Use all 12 months for overall average
                        overall_avg = np.mean(historical)
                        # Simple trend: compare last 6 months to first 6 months
                        first_half_avg = np.mean(historical[:6])
                        second_half_avg = np.mean(historical[6:])
                        trend_factor = (second_half_avg / first_half_avg) if first_half_avg > 0 else 1.0
                        
                        # Base forecast: ARIMA-style moving average with slight trend continuation
                        # Use recent average as starting point, apply minimal trend
                        base_forecast_value = recent_avg * (trend_factor ** (1/12))  # Annualize trend
                        
                        # Calculate recovery potential from growth opportunities
                        growth_opps = sku_analyzer.identify_growth_opportunities(
                            forecast_data, st.session_state.sku_data, min_customers=1
                        )
                        if selected_category:
                            category_opp = next((opp for opp in growth_opps if opp['category'] == selected_category), None)
                            recovery_potential_monthly = category_opp['recovery_potential'] / 12 if category_opp else 0
                        else:
                            # Aggregate recovery potential for all categories
                            recovery_potential_monthly = sum(opp['recovery_potential'] for opp in growth_opps) / 12
                        
                        # Calculate churn impact as monthly risk
                        churn_risk_monthly = (impact_pct / 100) * baseline_monthly / 12  # Monthly churn impact
                        
                        # Forecast data (next 6 months) - continuous from historical
                        forecast_values = []
                        forecast_upper = []  # Upside scenario (retention + opportunities)
                        forecast_lower = []  # Downside scenario (churn)
                        
                        last_historical = historical[-1]
                        
                        for i in range(6):
                            # Base forecast: ARIMA-style - continues historical average with minimal trend
                            # Start from last historical, then stabilize around moving average
                            # Blend between last value and moving average (smoothing)
                            smoothing_factor = min(1.0, (i + 1) / 3)  # Smooth transition over 3 months
                            base_forecast = last_historical * (1 - smoothing_factor) + base_forecast_value * smoothing_factor
                            
                            # Apply minimal trend continuation (very small)
                            trend_continuation = (trend_factor ** ((i + 1) / 12))  # Very gradual
                            base_forecast = base_forecast * trend_continuation
                            
                            forecast_values.append(base_forecast)
                            
                            # Upside: base + growth opportunities (gradual realization)
                            opportunity_realization = min(1.0, (i + 1) / 6)  # Opportunities realize over 6 months
                            upside = base_forecast + recovery_potential_monthly * opportunity_realization
                            forecast_upper.append(upside)
                            
                            # Downside: base - churn impact (gradual realization)
                            churn_realization = min(1.0, (i + 1) / 6)  # Churn happens gradually
                            downside = base_forecast - churn_risk_monthly * churn_realization
                            # Ensure downside doesn't go below reasonable minimum
                            downside = max(downside, base_forecast * 0.7)  # Max 30% decline
                            forecast_lower.append(downside)
                        
                        # Create interactive chart using plotly
                        try:
                            import plotly.graph_objects as go
                            
                            fig = go.Figure()
                            
                            # Historical data - solid line
                            fig.add_trace(go.Scatter(
                                x=months[:12],
                                y=historical,
                                mode='lines+markers',
                                name='Historical Sales',
                                line=dict(color='#1f77b4', width=3),
                                marker=dict(size=7, color='#1f77b4')
                            ))
                            
                            # Connect historical to forecast with a smooth transition
                            # Add the last historical point to forecast for continuity
                            forecast_x = list(months[11:12]) + list(months[12:])
                            forecast_y = [historical[-1]] + forecast_values
                            
                            # Forecast line (dashed) - continuous from historical
                            fig.add_trace(go.Scatter(
                                x=forecast_x,
                                y=forecast_y,
                                mode='lines+markers',
                                name='Forecast (Base)',
                                line=dict(color='#ff7f0e', width=3, dash='dash'),
                                marker=dict(size=7, color='#ff7f0e', symbol='diamond')
                            ))
                            
                            # Confidence interval fill (shaded area)
                            # Create continuous boundaries from last historical point
                            upper_boundary = [historical[-1] * 1.1] + forecast_upper
                            lower_boundary = [historical[-1] * 0.9] + forecast_lower
                            boundary_x = list(months[11:12]) + list(months[12:])
                            
                            fig.add_trace(go.Scatter(
                                x=boundary_x + list(reversed(boundary_x)),
                                y=upper_boundary + list(reversed(lower_boundary)),
                                fill='toself',
                                fillcolor='rgba(255, 165, 0, 0.15)',
                                line=dict(color='rgba(255,255,255,0)'),
                                name='Forecast Range',
                                showlegend=True,
                                hoverinfo='skip'
                            ))
                            
                            # Upside boundary (opportunities + retention)
                            fig.add_trace(go.Scatter(
                                x=boundary_x,
                                y=upper_boundary,
                                mode='lines',
                                name='Upside Scenario',
                                line=dict(color='#2ca02c', width=2, dash='dot'),
                                showlegend=True
                            ))
                            
                            # Downside boundary (churn risk)
                            fig.add_trace(go.Scatter(
                                x=boundary_x,
                                y=lower_boundary,
                                mode='lines',
                                name='Downside Scenario',
                                line=dict(color='#d62728', width=2, dash='dot'),
                                showlegend=True
                            ))
                            
                            fig.update_layout(
                                title=dict(
                                    text=f"{category_title} - 18-Month Sales Forecast",
                                    font=dict(size=16, color='#1f77b4')
                                ),
                                xaxis=dict(
                                    title="Month",
                                    showgrid=True,
                                    gridcolor='rgba(128,128,128,0.2)',
                                    tickformat='%b %Y'
                                ),
                                yaxis=dict(
                                    title="Monthly Sales ($)",
                                    showgrid=True,
                                    gridcolor='rgba(128,128,128,0.2)',
                                    tickformat='$,.0f'
                                ),
                                hovermode='x unified',
                                height=450,
                                showlegend=True,
                                legend=dict(
                                    orientation="h",
                                    yanchor="bottom",
                                    y=1.02,
                                    xanchor="right",
                                    x=1,
                                    font=dict(size=10)
                                ),
                                plot_bgcolor='white',
                                paper_bgcolor='white',
                                # Add vertical line to separate historical from forecast
                                shapes=[{
                                    'type': 'line',
                                    'x0': months[11],
                                    'x1': months[11],
                                    'y0': min(historical + forecast_lower) * 0.8,
                                    'y1': max(historical + forecast_upper) * 1.2,
                                    'line': dict(color='gray', width=1, dash='dot'),
                                }],
                                annotations=[{
                                    'x': months[11],
                                    'y': max(historical + forecast_upper) * 1.15,
                                    'text': 'Current',
                                    'showarrow': False,
                                    'font': dict(size=10, color='gray')
                                }]
                            )
                            
                            st.plotly_chart(fig, use_container_width=True, key="forecast_chart")
                            st.caption("💡 Click on the chart or select a category above to filter the lists below")
                            
                        except ImportError:
                            # Fallback to simple line chart if plotly not available
                            ts_data = pd.DataFrame({
                                'Month': months,
                                'Historical': historical + [None] * 6,
                                'Forecast': [None] * 12 + forecast_values,
                                'Forecast Upper': [None] * 12 + forecast_upper,
                                'Forecast Lower': [None] * 12 + forecast_lower
                            })
                            st.line_chart(ts_data.set_index('Month')[['Historical', 'Forecast']])
                            st.caption("💡 Install plotly for interactive charts with confidence intervals")
        
        st.divider()
        
        # Growth Opportunities - Filter by selected category if chart was clicked
        st.subheader("🚀 Growth Opportunities by Category")
        growth_opps = sku_analyzer.identify_growth_opportunities(
            forecast_data,
            st.session_state.sku_data,
            min_customers=1  # Lower threshold to show more opportunities
        )
        
        # Filter by selected category if one is selected
        selected_category = st.session_state.get('selected_category', None)
        if selected_category:
            growth_opps = [opp for opp in growth_opps if opp['category'] == selected_category]
            if growth_opps:
                st.info(f"📊 Showing opportunities for **{selected_category}** (click chart to filter)")
        
        if growth_opps:
            for opp in growth_opps[:5]:  # Top 5 opportunities
                with st.expander(f"**{opp['category']}** - ${opp['at_risk_amount']:,.0f} at risk"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.metric("Baseline Annual Revenue", f"${opp['baseline_annual']:,.0f}")
                        st.metric("At Risk Amount", f"${opp['at_risk_amount']:,.0f}", 
                                 delta=f"-{opp['at_risk_pct']:.1f}%")
                        st.metric("Recovery Potential", f"${opp['recovery_potential']:,.0f}")
                    
                    with col2:
                        st.metric("At-Risk Customers", opp['at_risk_customers'])
                        st.metric("High Risk Customers", opp['high_risk_customers'])
                        st.write(f"**Trend:** {opp['trend']}")
                    
                    st.write("**Recommended Action:**")
                    st.info(opp['action'])
                    
                    st.write("**Top SKUs to Focus On:**")
                    for sku in opp['recommended_skus'][:3]:
                        st.write(f"- **{sku['sku_code']}** ({sku['product']}): "
                               f"Avg monthly demand: {sku['avg_monthly_demand_lbs']:,.0f} lbs")
        else:
            st.info("No significant growth opportunities identified at this time.")
        
        st.divider()
        
        # Product Recommendations by Customer
        st.subheader("💡 Product Recommendations by Customer")
        
        # Get all customers with purchase history (steel industry customers)
        steel_customers = companies_df[companies_df.get('annual_purchase_value', 0) > 0]
        if len(steel_customers) > 0:
            selected_customer = st.selectbox(
                "Select Customer for Product Recommendations",
                [''] + list(steel_customers['company_name'].tolist())
            )
            
            if selected_customer:
                customer_data = steel_customers[steel_customers['company_name'] == selected_customer].iloc[0]
                customer_purchases = st.session_state.customer_purchases.get(selected_customer, pd.DataFrame())
                
                if len(customer_purchases) > 0:
                    churn_prob = customer_data.get('renewal_probability', 0.5)
                    
                    recommendations = sku_analyzer.analyze_product_recommendations(
                        selected_customer,
                        customer_purchases,
                        st.session_state.sku_data,
                        churn_prob
                    )
                    
                    if recommendations:
                        st.write(f"**Customer:** {selected_customer}")
                        st.write(f"**Churn Risk:** {churn_prob*100:.0f}% | "
                               f"**Engagement:** {customer_data.get('engagement_score', 0)}/100")
                        
                        for rec in recommendations[:5]:  # Top 5 recommendations
                            with st.expander(f"**{rec['sku_code']}** - {rec['category']} | "
                                           f"Potential: ${rec['potential_annual_value']:,.0f}"):
                                col1, col2 = st.columns(2)
                                
                                with col1:
                                    st.write(f"**Product:** {rec['product']}")
                                    st.write(f"**Category:** {rec['category']}")
                                    st.write(f"**Type:** {rec['recommendation_type']}")
                                    st.write(f"**Priority:** {rec['priority']}")
                                
                                with col2:
                                    st.metric("Potential Annual Value", 
                                             f"${rec['potential_annual_value']:,.0f}")
                                
                                st.write("**Reason:**")
                                st.write(rec['reason'])
                    else:
                        st.info("No specific product recommendations available for this customer.")
                else:
                    st.warning(f"No purchase history found for {selected_customer}.")
        else:
            st.info("No steel distribution customers found in the data.")
        
        st.divider()
        
        # Top At-Risk SKUs - Filter by selected category if chart was clicked
        st.subheader("⚠️ Top At-Risk SKUs")
        sku_forecast = forecast_data['sku_forecast']
        
        if sku_forecast:
            at_risk_skus = []
            for sku_code, forecast in sku_forecast.items():
                if forecast['impact_amount'] > 10000:  # Only show significant impacts
                    at_risk_skus.append({
                        'SKU Code': sku_code,
                        'Category': forecast['category'],
                        'Baseline Annual ($)': forecast['baseline_annual'],
                        'At Risk ($)': forecast['impact_amount'],
                        'Impact %': f"{forecast['impact_pct']:.1f}%",
                        'At-Risk Customers': len(forecast['at_risk_customers'])
                    })
            
            if at_risk_skus:
                at_risk_df = pd.DataFrame(at_risk_skus)
                
                # Filter by selected category if one is selected
                selected_category = st.session_state.get('selected_category', None)
                if selected_category:
                    at_risk_df = at_risk_df[at_risk_df['Category'] == selected_category]
                    if len(at_risk_df) > 0:
                        st.info(f"📊 Showing SKUs for **{selected_category}** (filtered by chart selection)")
                
                at_risk_df = at_risk_df.sort_values('At Risk ($)', ascending=False)
                st.dataframe(at_risk_df.head(20), use_container_width=True, hide_index=True)
            else:
                st.info("No SKUs with significant at-risk amounts identified.")
    
    # Email Generator Tab - Quick Action Center
    with tab5:
        st.header("✉️ Email Generator")
        st.caption("Generate personalized emails for your accounts")
        
        has_api_key = 'openai_key' in st.session_state and st.session_state.openai_key
        
        if not has_api_key:
            st.info("💡 **Tip:** Enter your OpenAI API key in the sidebar for AI-powered email generation. The app will use template-based emails without a key.")
        
        # Initialize email generator (will use fallback if no API key)
        api_key = st.session_state.openai_key if has_api_key else "dummy_key"
        email_gen = EmailGenerator(api_key=api_key)
        if not has_api_key:
            # Override to force fallback
            email_gen.api_key = None
        
        companies_df = pd.DataFrame(st.session_state.companies_data)
        
        # Pre-select company if coming from dashboard action
        default_company = st.session_state.get('action_company', '')
        auto_email_type = st.session_state.get('action_email_type', '')
        from_churn = st.session_state.get('action_from_churn', False)
        should_auto_generate = st.session_state.get('auto_generate_needed', False)
        
        if default_company:
            st.success(f"📧 Ready to email: **{default_company}**")
            if st.session_state.get('go_to_email'):
                st.info("💡 This company was selected from another tab. Email will be auto-generated below!")
                st.session_state.go_to_email = False  # Clear the flag
                # auto_generate_needed should already be set from the button click
        
        # Select company
        company_names = [''] + list(companies_df['company_name'].unique())
        selected_index = company_names.index(default_company) if default_company in company_names else 0
        selected_company = st.selectbox("Select Company", company_names, index=selected_index)
        
        # Clear action state after using it (but keep it if user hasn't selected yet)
        if 'action_company' in st.session_state and selected_company and selected_company != default_company:
            st.session_state.action_company = None
            st.session_state.action_email_type = None
            st.session_state.action_from_churn = False
            st.session_state.auto_generate_needed = False
        
        if selected_company:
            company_data = companies_df[companies_df['company_name'] == selected_company].iloc[0]
            
            col1, col2 = st.columns(2)
            
            # Auto-select email type if coming from action
            email_types = ["Cold Outreach", "Follow-up", "Churn Prevention", "Upsell Opportunity"]
            default_email_type_index = email_types.index(auto_email_type) if auto_email_type in email_types else 0
            
            with col1:
                email_type = st.radio(
                    "Email Type",
                    email_types,
                    index=default_email_type_index
                )
            
            with col2:
                tone = st.selectbox(
                    "Tone",
                    ["Professional", "Friendly", "Direct", "Consultative"],
                    index=0  # Default to Professional
                )
            
            # Auto-generate email if coming from churn risk action
            if should_auto_generate and selected_company == default_company and from_churn:
                if 'generated_email' not in st.session_state or st.session_state.get('selected_company') != selected_company:
                    with st.spinner("🔄 Auto-generating personalized email..."):
                        try:
                            if not has_api_key:
                                email = email_gen._generate_fallback_email(
                                    company_name=company_data['company_name'],
                                    industry=company_data['industry'],
                                    email_type=email_type,
                                    tone=tone,
                                    rep_name=st.session_state.rep_name,
                                    rep_email=st.session_state.rep_email
                                )
                            else:
                                email = email_gen.generate_email(
                                    company_name=company_data['company_name'],
                                    industry=company_data['industry'],
                                    company_info={
                                        'revenue': company_data['revenue'],
                                        'employees': company_data['employees'],
                                        'location': company_data.get('location', 'N/A')
                                    },
                                    product_info=st.session_state.product_info,
                                    email_type=email_type,
                                    tone=tone,
                                    rep_name=st.session_state.rep_name,
                                    rep_email=st.session_state.rep_email
                                )
                            
                            st.session_state.generated_email = email
                            st.session_state.selected_company = selected_company
                            st.session_state.auto_generate_needed = False
                            st.session_state.action_from_churn = False  # Clear flag
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error generating email: {str(e)}")
                            email = email_gen._generate_fallback_email(
                                company_name=company_data['company_name'],
                                industry=company_data['industry'],
                                email_type=email_type,
                                tone=tone,
                                rep_name=st.session_state.rep_name,
                                rep_email=st.session_state.rep_email
                            )
                            st.session_state.generated_email = email
                            st.session_state.selected_company = selected_company
                            st.session_state.auto_generate_needed = False
            
            # Manual generate email button
            if st.button("Generate Email", type="primary", use_container_width=True):
                with st.spinner("Generating personalized email..."):
                    try:
                        if not has_api_key:
                            # Use fallback directly
                            email = email_gen._generate_fallback_email(
                                company_name=company_data['company_name'],
                                industry=company_data['industry'],
                                email_type=email_type,
                                tone=tone,
                                rep_name=st.session_state.rep_name,
                                rep_email=st.session_state.rep_email
                            )
                        else:
                            email = email_gen.generate_email(
                                company_name=company_data['company_name'],
                                industry=company_data['industry'],
                                company_info={
                                    'revenue': company_data['revenue'],
                                    'employees': company_data['employees'],
                                    'location': company_data.get('location', 'N/A')
                                },
                                product_info=st.session_state.product_info,
                                email_type=email_type,
                                tone=tone,
                                rep_name=st.session_state.rep_name,
                                rep_email=st.session_state.rep_email
                            )
                        
                        st.session_state.generated_email = email
                        st.session_state.selected_company = selected_company
                        st.success("Email generated successfully!")
                    except Exception as e:
                        st.error(f"Error generating email: {str(e)}")
                        # Use fallback on error
                        email = email_gen._generate_fallback_email(
                            company_name=company_data['company_name'],
                            industry=company_data['industry'],
                            email_type=email_type,
                            tone=tone,
                            rep_name=st.session_state.rep_name,
                            rep_email=st.session_state.rep_email
                        )
                        st.session_state.generated_email = email
                        st.session_state.selected_company = selected_company
            
            # Display generated email
            if 'generated_email' in st.session_state and st.session_state.selected_company == selected_company:
                st.divider()
                st.subheader("Generated Email")
                
                if not has_api_key:
                    st.caption("📝 Template-based email (enter API key for AI-generated emails)")
                
                # Email preview
                st.text_area(
                    "Email Content",
                    value=st.session_state.generated_email,
                    height=400,
                    key="email_display"
                )
                
                # Copy button
                st.download_button(
                    label="📋 Copy Email",
                    data=st.session_state.generated_email,
                    file_name=f"email_{selected_company.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.txt",
                    mime="text/plain"
                )
                
                # Regenerate button
                if st.button("🔄 Regenerate", use_container_width=True):
                    st.session_state.generated_email = None
                    st.rerun()

if __name__ == "__main__":
    main()

