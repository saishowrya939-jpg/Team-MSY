from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import json
import requests
import os

app = Flask(__name__)
CORS(app)

# IBM Watson Configuration (replace with your actual credentials)
IBM_ASSISTANT_URL = "https://api.us-south.assistant.watson.cloud.ibm.com/instances/<your-instance-id>/v2/assistants/<assistant-id>/sessions"
IBM_API_KEY = "<your-ibm-api-key>"

def get_watson_response(user_message, user_profile="professional"):
    """
    Send a message to IBM Watson Assistant and get the AI-generated response.
    For demo purposes, this returns a mock response when IBM credentials aren't configured.
    """
    # Check if IBM credentials are properly configured
    if IBM_API_KEY == "<your-ibm-api-key>" or "<your-instance-id>" in IBM_ASSISTANT_URL:
        # Return mock response for demo purposes with profile-specific advice
        profile_responses = {
            "student": {
                "save": "As a student, focus on building good habits early. Save from part-time jobs or allowances. Aim for 10-15% of income. Use student discounts and avoid unnecessary expenses.",
                "budget": "Student budget: 40% for education/accommodation, 30% for food, 15% for transport, 15% for savings/entertainment. Track expenses with free apps.",
                "invest": "Start small with mutual funds or ETFs. Consider long-term goals like education funds. Learn about investing through free online courses.",
                "debt": "Avoid high-interest debt like credit cards. If you have education loans, focus on understanding repayment terms and interest rates.",
                "default": "As a student, focus on building financial literacy! Ask about budgeting, saving from allowances, or managing education expenses."
            },
            "professional": {
                "save": "As a professional, aim for 20-30% savings rate. Build emergency fund (6 months salary), invest in retirement accounts, and plan for major goals.",
                "budget": "Professional budget: 30% housing, 15% food, 15% transport, 20% savings/investments, 10% entertainment, 10% miscellaneous. Maximize tax deductions.",
                "invest": "Diversify across stocks, bonds, and real estate. Consider 401(k)/PPF contributions, SIPs in mutual funds, and professional financial advice.",
                "debt": "Prioritize high-interest debt payoff. Consider debt consolidation for lower rates. Build credit score through responsible borrowing.",
                "default": "As a professional, focus on career growth and wealth building! Ask about salary planning, investments, or tax optimization."
            },
            "senior": {
                "save": "Focus on preserving capital and generating steady income. Maintain 12+ months emergency fund. Consider conservative investments with regular payouts.",
                "budget": "Senior budget: 25% healthcare, 25% housing, 20% food, 15% leisure, 10% family support, 5% savings. Plan for medical emergencies.",
                "invest": "Shift to conservative portfolio: 40% bonds, 30% dividend stocks, 20% FDs, 10% gold. Focus on capital preservation and regular income.",
                "debt": "Minimize debt exposure. Pay off any remaining loans. Consider reverse mortgage if needed, but understand the implications.",
                "default": "As a senior, focus on retirement income and healthcare planning! Ask about pension optimization or legacy planning."
            },
            "entrepreneur": {
                "save": "Maintain personal emergency fund separate from business. Save 20-30% of personal income. Plan for business downturns and personal financial security.",
                "budget": "Entrepreneur budget: Separate personal and business expenses. 30% business reinvestment, 25% personal living, 20% savings, 15% taxes, 10% personal development.",
                "invest": "Diversify personal investments from business risks. Consider angel investing, real estate, or peer-to-peer lending. Maintain liquidity for opportunities.",
                "debt": "Use business debt strategically for growth, but avoid personal guarantees when possible. Maintain good personal credit for business borrowing.",
                "default": "As an entrepreneur, balance business growth with personal financial security! Ask about business financing or personal wealth management."
            }
        }

        # Get profile-specific responses, fallback to professional
        responses = profile_responses.get(user_profile, profile_responses["professional"])

        message_lower = user_message.lower()
        if "save" in message_lower or "saving" in message_lower:
            response_text = responses["save"]
        elif "budget" in message_lower:
            response_text = responses["budget"]
        elif "invest" in message_lower:
            response_text = responses["invest"]
        elif "debt" in message_lower:
            response_text = responses["debt"]
        else:
            response_text = responses["default"]

        return {
            "output": {
                "generic": [{"text": response_text}]
            }
        }

    # Real IBM Watson implementation
    try:
        headers = {"Content-Type": "application/json"}
        auth = ("apikey", IBM_API_KEY)

        session_url = IBM_ASSISTANT_URL
        session_resp = requests.post(session_url, auth=auth)
        if session_resp.status_code != 200:
            raise Exception(f"Failed to create session: {session_resp.text}")

        session_id = session_resp.json()["session_id"]

        payload = {
            "input": {
                "message_type": "text",
                "text": user_message
            }
        }
        response = requests.post(f"{IBM_ASSISTANT_URL}/{session_id}/message",
                                json=payload, auth=auth)
        if response.status_code != 200:
            raise Exception(f"Failed to get AI response: {response.text}")
        return response.json()
    except Exception as e:
        print(f"Watson API error: {e}")
        return {"output": {"generic": [{"text": "I'm having trouble connecting to the AI service. Please try again later."}]}}

def generate_budget_summary(transactions):
    """
    Generate a budget summary from transactions.
    """
    if not transactions:
        return {
            "total_spent": 0,
            "category_breakdown": {},
            "insights": ["No transactions provided. Add some transactions to see your budget analysis."]
        }

    total_spent = sum(float(t["amount"]) for t in transactions)
    categories = {}
    for t in transactions:
        categories[t["category"]] = categories.get(t["category"], 0) + float(t["amount"])

    insights = []
    if categories.get("food", 0) > (0.3 * total_spent):
        insights.append("You're spending over 30% on food. Consider cooking at home more often.")
    if categories.get("entertainment", 0) > (0.15 * total_spent):
        insights.append("Entertainment spending is high. Look for free or low-cost activities.")
    if total_spent > 0:
        savings_rate = (categories.get("savings", 0) / total_spent) * 100
        if savings_rate < 10:
            insights.append("Try to save at least 10-20% of your income.")
        else:
            insights.append(f"Great job! You're saving {savings_rate:.1f}% of your spending.")

    return {
        "total_spent": total_spent,
        "category_breakdown": categories,
        "insights": insights if insights else ["Your spending looks balanced! Keep tracking to maintain good habits."]
    }

@app.route("/chat", methods=["POST"])
def chat():
    """
    Handle chat messages from the frontend.
    """
    data = request.get_json()
    user_message = data.get("message", "")
    user_profile = data.get("user_profile", "professional")

    if not user_message:
        return jsonify({
            "status": "error",
            "message": "No message provided"
        }), 400

    try:
        ai_response = get_watson_response(user_message, user_profile)
        bot_text = ai_response.get("output", {}).get("generic", [{}])[0].get("text", "No response available.")

        return jsonify({
            "status": "success",
            "user_message": user_message,
            "bot_response": bot_text
        })
    except Exception as e:
        print(f"Chat error: {e}")
        return jsonify({
            "status": "error",
            "message": "Sorry, I'm having trouble processing your request."
        }), 500

@app.route("/budget", methods=["POST"])
def budget():
    """
    Generate budget summary from transactions.
    """
    data = request.get_json()
    transactions = data.get("transactions", [])

    try:
        summary = generate_budget_summary(transactions)
        return jsonify({
            "status": "success",
            "summary": summary
        })
    except Exception as e:
        print(f"Budget error: {e}")
        return jsonify({
            "status": "error",
            "message": "Error processing budget data"
        }), 500

# Serve static files
@app.route("/")
def index():
    return send_file("index.html")

@app.route("/chat.html")
def chat_page():
    return send_file("chat.html")

@app.route("/budget.html")
def budget_page():
    return send_file("budget.html")

@app.route("/styles.css")
def styles():
    return send_file("styles.css")

@app.route("/chat.js")
def chat_js():
    return send_file("chat.js")

@app.route("/budget.js")
def budget_js():
    return send_file("budget.js")

if __name__ == "__main__":
    print("Starting Personal Finance Chatbot...")
    print("Visit http://localhost:5000 to access the application")
    app.run(debug=True, host='0.0.0.0', port=5000)