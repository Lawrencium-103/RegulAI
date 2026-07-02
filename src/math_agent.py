import json
import re
from src.llm_engine import get_llm

def extract_parameters(query: str) -> dict:
    llm = get_llm()
    
    # USE THE OFFICIAL CHAT COMPLETION METHOD
    response = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": "Extract numbers. Return ONLY raw JSON: {\"amount\": float, \"tax_type\": string}"},
            {"role": "user", "content": query}
        ],
        max_tokens=50,
        temperature=0.0
    )
    raw_text = response["choices"][0]["message"]["content"].strip()
    
    match = re.search(r'\{.*\}', raw_text, re.DOTALL)
    if match:
        raw_text = match.group(0)
        
    try:
        return json.loads(raw_text)
    except (json.JSONDecodeError, TypeError):
        return {}

def calculate_vat(amount: float) -> dict:
    return {
        "Revenue": amount, 
        "VAT_Liability": round(amount * 0.075, 2), 
        "Total_Inclusive": round(amount * 1.075, 2)
    }

def math_agent(user_query: str) -> str:
    params = extract_parameters(user_query)
    
    if not params or "amount" not in params:
        return "Error: Could not extract a valid numerical amount."
    
    try:
        amount = float(params["amount"])
    except (ValueError, TypeError):
        return "Error: Extracted parameter is not a number."

    tax_type = str(params.get("tax_type", "")).lower()
    if "vat" in tax_type or "vat" in user_query.lower():
        result = calculate_vat(amount)
        return (
            f"**VAT Calculation Results:**\n"
            f"- Base Amount: ₦{result['Revenue']:,.2f}\n"
            f"- VAT Liability (7.5%): ₦{result['VAT_Liability']:,.2f}\n"
            f"- Total Invoice Value: ₦{result['Total_Inclusive']:,.2f}"
        )
    
    return "Error: Calculation type not currently supported."