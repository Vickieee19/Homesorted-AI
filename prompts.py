
def build_text_prompt(category, complaint):

    return f"""
    Analyze this repair complaint for Indian local service market.

    Category:
    {category}

    Complaint:
    {complaint}

    IMPORTANT RULES:
    - Use Indian rupees only (₹)
    - Never use dollars ($)
    - Give realistic Indian repair pricing
    - Assume average Indian consumer electronics unless clearly premium
    - Severity must be:
      Low / Medium / High / Severe
    - Urgency must be:
      Low / Medium / High
    - Confidence must include % symbol
    - technician_required must be Yes or No
    - Return ONLY valid JSON
    - Do NOT return markdown

    Return JSON:

    {{
      "category":"",
      "possible_issue":"",
      "severity":"",
      "urgency":"",
      "estimated_cost":"",
      "confidence":"",
      "technician_required":""
    }}
    """


def build_image_prompt(category, complaint):

    return f"""
    Analyze this repair image for Indian repair market.

    Category:
    {category}

    Complaint:
    {complaint}

    IMPORTANT RULES:
    - Detect ONLY visible damage
    - Do NOT assume hidden/internal failures
    - Use Indian rupees only (₹)
    - Never use dollars ($)
    - Give realistic Indian repair pricing
    - Severity must be:
      Low / Medium / High / Severe
    - Confidence must include % symbol
    - Return ONLY valid JSON
    - Do NOT return markdown

    Return JSON:

    {{
      "visible_damage":"",
      "repair_type":"",
      "severity":"",
      "estimated_cost":"",
      "confidence":""
    }}
    """