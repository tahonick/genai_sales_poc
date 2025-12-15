import openai
from typing import Dict, Optional

class EmailGenerator:
    """Generates personalized emails for sales outreach"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        openai.api_key = api_key
    
    def generate_email(
        self,
        company_name: str,
        industry: str,
        company_info: Dict,
        product_info: str,
        email_type: str,
        tone: str,
        rep_name: str,
        rep_email: str,
        additional_context: Optional[str] = None
    ) -> str:
        """Generate a personalized email"""
        
        # Build context for the AI
        context = f"""
Company: {company_name}
Industry: {industry}
Company Size: {company_info.get('employees', 'N/A')} employees
Revenue: ${company_info.get('revenue', 0):,.0f}
Location: {company_info.get('location', 'N/A')}

Product/Service Description:
{product_info}

Sales Rep: {rep_name} ({rep_email})
Email Type: {email_type}
Tone: {tone}
"""
        
        if additional_context:
            context += f"\nAdditional Context: {additional_context}\n"
        
        # Create prompt based on email type
        if email_type == "Cold Outreach":
            prompt = self._create_cold_outreach_prompt(context, tone)
        elif email_type == "Follow-up":
            prompt = self._create_followup_prompt(context, tone)
        elif email_type == "Churn Prevention":
            prompt = self._create_churn_prevention_prompt(context, tone)
        elif email_type == "Upsell Opportunity":
            prompt = self._create_upsell_prompt(context, tone)
        else:
            prompt = self._create_cold_outreach_prompt(context, tone)
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a sales representative for a steel products distributor. Your company sources premium steel from major mills (carbon steel, stainless steel, alloy steel, tool steel, specialty steel) and provides value-added services including cutting, processing, and just-in-time delivery. Write professional, personalized, and compelling B2B sales emails about STEEL PRODUCTS (not software, not services, but physical steel materials). Emails should be concise (150-250 words) and action-oriented. Always frame from the perspective of selling steel products to manufacturers, fabricators, construction companies, and other industrial customers."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            email_content = response.choices[0].message.content.strip()
            
            # Format the email with headers
            formatted_email = self._format_email(email_content, rep_name, rep_email, company_name)
            
            return formatted_email
            
        except Exception as e:
            # Fallback email if API fails
            return self._generate_fallback_email(
                company_name, industry, email_type, tone, rep_name, rep_email
            )
    
    def _create_cold_outreach_prompt(self, context: str, tone: str) -> str:
        return f"""
Write a {tone.lower()} cold outreach email from a steel products distributor to a potential customer using the following information:

{context}

You are a sales representative for a steel products distributor. Your company sources premium steel from major mills and provides value-added services including cutting, processing, and just-in-time delivery.

Requirements:
- Subject line (keep it under 50 characters)
- Personalized opening that shows you researched the company and understand their steel needs
- Clear value proposition about how your steel products and services can help their business
- Mention specific steel products relevant to their industry (carbon steel, stainless, alloy, tool steel, etc.)
- Highlight your value-added services (cutting, processing, JIT delivery)
- Soft call-to-action (CTA) - offer to discuss their steel requirements
- Professional closing

Make it {tone.lower()} in tone, focus on being helpful and consultative, not pushy. Frame everything from the perspective of a steel distributor helping them with their material needs.
"""
    
    def _create_followup_prompt(self, context: str, tone: str) -> str:
        return f"""
Write a {tone.lower()} follow-up email from a steel products distributor to a potential or existing customer using the following information:

{context}

You are a sales representative for a steel products distributor following up on a previous conversation or inquiry.

Requirements:
- Reference previous interaction (quote request, conversation, inquiry about steel products)
- Provide additional value (market insights, product information, pricing updates, availability status)
- Gentle reminder of how your steel products and services can help them
- Clear next steps or call-to-action (provide quote, schedule delivery, discuss requirements)
- Professional and not pushy

Make it {tone.lower()} in tone and focus on being helpful. Frame everything from the perspective of a steel distributor ready to serve their material needs.
"""
    
    def _create_churn_prevention_prompt(self, context: str, tone: str) -> str:
        return f"""
Write a {tone.lower()} churn prevention email from a steel products distributor to an existing customer using the following information:

{context}

You are a sales representative for a steel products distributor. This customer has been purchasing steel from you but their engagement has decreased.

Requirements:
- Acknowledge their value as a customer and your long-term partnership
- Express concern about their reduced steel purchases or engagement
- Offer to help address any issues (pricing, delivery, product availability, quality concerns)
- Mention specific ways you can help (better pricing, faster delivery, technical support, product recommendations)
- Offer to review their steel needs and see if there are better product matches
- Request a conversation to understand their current requirements and challenges
- Professional and empathetic tone - you want to preserve the relationship

Make it {tone.lower()} in tone and focus on relationship preservation. Frame everything from the perspective of a steel distributor who wants to continue serving their material needs.
"""
    
    def _create_upsell_prompt(self, context: str, tone: str) -> str:
        return f"""
Write a {tone.lower()} upsell opportunity email from a steel products distributor to an existing customer using the following information:

{context}

You are a sales representative for a steel products distributor. This customer currently buys certain steel products from you, and you want to expand their purchases.

Requirements:
- Acknowledge their current steel purchases and partnership
- Introduce additional steel products or categories they could benefit from (e.g., if they buy carbon steel, suggest stainless or alloy steel for specific applications)
- Show how additional products could help their business (cost savings, better performance, expanded capabilities)
- Mention value-added services they might not be using (cutting, processing, custom sizes)
- Make it feel like a natural expansion of your partnership
- Clear call-to-action for next steps (discuss their needs, provide quotes, schedule a call)
- Professional and consultative

Make it {tone.lower()} in tone and focus on mutual benefit. Frame everything from the perspective of a steel distributor helping them expand their material options and capabilities.
"""
    
    def _format_email(self, content: str, rep_name: str, rep_email: str, company_name: str) -> str:
        """Format the email with proper structure"""
        lines = content.split('\n')
        
        # Extract subject if present
        subject = "Re: Your Business Growth Opportunity"
        email_body = []
        
        for line in lines:
            if line.lower().startswith('subject:'):
                subject = line.replace('Subject:', '').strip()
            elif line.lower().startswith('subject line:'):
                subject = line.replace('Subject Line:', '').strip()
            else:
                email_body.append(line)
        
        # Join email body lines (extract newline to avoid f-string backslash issue)
        newline = '\n'
        email_content = newline.join(email_body).strip()
        
        formatted = f"""Subject: {subject}

{email_content}

Best regards,
{rep_name}
{rep_email}
"""
        return formatted
    
    def _generate_fallback_email(
        self,
        company_name: str,
        industry: str,
        email_type: str,
        tone: str,
        rep_name: str,
        rep_email: str
    ) -> str:
        """Generate a fallback email if API fails - Steel products focused"""
        
        if email_type == "Cold Outreach":
            subject = f"Premium Steel Products for {company_name}"
            body = f"""Dear {company_name} Team,

I hope this message finds you well. I'm reaching out because I noticed that {company_name} operates in the {industry} industry, and I believe our steel products could be a great fit for your operations.

We're a leading steel products distributor specializing in carbon steel, stainless steel, alloy steel, tool steel, and specialty grades. We source premium materials directly from major mills and offer value-added services including precision cutting, processing, and just-in-time delivery to keep your production lines running smoothly.

Many companies in the {industry} sector rely on us for consistent quality, competitive pricing, and reliable delivery. I'd love to learn more about your steel requirements and see how we can support your business.

Would you be available for a brief 15-minute call this week to discuss your material needs?

Best regards,
{rep_name}
{rep_email}
"""
        elif email_type == "Follow-up":
            subject = f"Following up on your steel requirements - {company_name}"
            body = f"""Dear {company_name} Team,

I wanted to follow up on our previous conversation about your steel material needs.

I wanted to share that we currently have excellent inventory levels on carbon and stainless steel in various grades and sizes. If you're working on any upcoming projects, I'd be happy to provide updated pricing and availability.

Additionally, our value-added services team can help with cutting and processing to your exact specifications, which can save you time and reduce waste in your operations.

Would you be available for a quick call this week to discuss your current steel requirements?

Best regards,
{rep_name}
{rep_email}
"""
        elif email_type == "Churn Prevention":
            subject = f"Valued Partner: Let's Discuss Your Steel Needs - {company_name}"
            body = f"""Dear {company_name} Team,

I hope this message finds you well. As your account manager, I wanted to reach out because I've noticed a decrease in your recent steel orders, and I want to make sure we're meeting all your material needs.

Your business is important to us, and I want to ensure we're providing the best possible service. Whether it's pricing concerns, delivery timing, product availability, or quality questions - I'm here to help address any issues.

I'd appreciate the opportunity to discuss your current steel requirements and see how we can better serve you. Perhaps there are specific grades, sizes, or services we should be providing that we're not currently offering?

Would you be available for a brief call this week? Your feedback is invaluable in helping us serve you better.

Best regards,
{rep_name}
{rep_email}
"""
        elif email_type == "Upsell Opportunity":
            subject = f"Expanding Your Steel Product Options - {company_name}"
            body = f"""Dear {company_name} Team,

I hope you're doing well. I wanted to reach out because I think there might be some additional steel products and services that could benefit your operations.

Based on your current purchases, I believe you might find value in exploring our [stainless steel/alloy steel/tool steel] offerings for specific applications. Many of our customers in the {industry} industry have found that diversifying their steel sources helps with both cost optimization and material performance.

Additionally, our value-added services like precision cutting and custom processing can help streamline your operations and reduce material waste.

I'd love to schedule a brief call to discuss how we might expand our partnership. Are you available for a 20-minute conversation this week?

Best regards,
{rep_name}
{rep_email}
"""
        else:
            subject = f"Checking in on your steel needs - {company_name}"
            body = f"""Dear {company_name} Team,

I wanted to reach out and see how things are going with your current steel material requirements.

Is there anything we can do to better support your operations? Whether it's faster delivery, better pricing, or specific product grades - I'm here to help ensure you have the materials you need when you need them.

Please don't hesitate to reach out if you have any questions or upcoming projects we should be aware of.

Best regards,
{rep_name}
{rep_email}
"""
        
        return f"Subject: {subject}\n\n{body}"

