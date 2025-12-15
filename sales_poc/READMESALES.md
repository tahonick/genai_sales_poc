# Sales Assistant Pro - B2B Sales Intelligence Platform

A fully functional Streamlit POC that helps B2B sales reps:
1. **Identify Churn Risks** - Analyze existing customers for churn indicators
2. **Prioritize Sales Opportunities** - Rank prospects by fit, value, and conversion likelihood
3. **Generate Tailored Emails** - Create personalized cold outreach and follow-up emails

## Features

### 🏠 Dashboard
- Overview of all accounts with key metrics
- Quick view of engagement scores and renewal probabilities
- Total contract value and account status

### ⚠️ Churn Risk Analysis
- Automated risk scoring based on multiple factors:
  - Engagement scores
  - Renewal probability
  - Support ticket volume
  - Product usage
  - Days since last contact
- Risk categorization (High/Medium/Low)
- Specific risk factors identification
- Recommended actions for each at-risk account

### 🎯 Sales Opportunities
- Intelligent prioritization based on:
  - Company fit with your product
  - Potential contract value
  - Conversion likelihood
  - Industry alignment
- Detailed opportunity analysis with reasons and recommended approach

### ✉️ Email Generator
- Generate personalized emails for:
  - Cold outreach
  - Follow-ups
  - Churn prevention
  - Upsell opportunities
- Customizable tone (Professional, Friendly, Direct, Consultative)
- AI-powered using OpenAI GPT-3.5

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the Streamlit app:
```bash
streamlit run sales_assistant_app.py
```

3. The app will open in your browser at `http://localhost:8501`

## Configuration

### OpenAI API Key
To use the email generation feature, you'll need an OpenAI API key:
1. Get your API key from https://platform.openai.com/api-keys
2. Enter it in the sidebar when you run the app
3. The key is stored in session state (not persisted)

### Product Information
Update your product/service description in the sidebar to get better opportunity prioritization and email generation.

### Sample Data
The app comes with 8 sample companies across different industries. Click "Load Sample Data" in the sidebar to refresh the data.

## Usage Flow

1. **Start at Dashboard** - Get an overview of all accounts
2. **Check Churn Risk** - Identify accounts that need immediate attention
3. **Review Opportunities** - See prioritized list of prospects/accounts to target
4. **Generate Emails** - Create personalized outreach emails for selected companies

## File Structure

- `sales_assistant_app.py` - Main Streamlit application
- `churn_risk.py` - Churn risk analysis module
- `opportunity_prioritizer.py` - Opportunity prioritization engine
- `email_generator.py` - AI-powered email generation
- `requirements.txt` - Python dependencies

## Customization

### Adding Your Own Data
Replace the `load_sample_data()` function in `sales_assistant_app.py` with your own data source (CSV, database, API, etc.).

### Adjusting Risk Weights
Modify the `risk_weights` dictionary in `churn_risk.py` to adjust how different factors contribute to risk scores.

### Customizing Email Prompts
Edit the prompt templates in `email_generator.py` to match your company's voice and style.

## Notes

- This is a POC (Proof of Concept) - production use would require additional features like:
  - Database integration
  - User authentication
  - Data persistence
  - API rate limiting
  - Error handling improvements
  - Testing suite

## Support

For questions or issues, please refer to the code comments or modify as needed for your specific use case.

