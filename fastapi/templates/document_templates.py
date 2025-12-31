import random
from datetime import datetime, timedelta

# Advertisement templates
AD_TEMPLATES = {
    "weather": """
    Subject: Latest Weather Update : Stay Informed

    Dear {first_name} {last_name} ,

    Today's weather forecast at your region: {forecast}.
    Temperature: {temperature}°C
    Conditions: {conditions}

    Stay safe and enjoy your day!

    Regards,
    German Meteorological Service
    """,
    "sports": """
    Subject: Sports Update

    Dear Sports Enthusiast,

    Latest Update:
    {sports_event}: {outcome} ({team1} vs {team2})

    Thank you for staying up-to-date with us!

    Regards,
    German Sports Council
    """,
    "news": """
    Subject: National Updates from the German Government

    Dear Resident,

    Here's the latest:
    {headline}: {details}

    Stay informed!

    Regards,
    Federal Press Office
    """,
}

UTILITY_TEMPLATE = """
Subject: Your Utility Bill for {month}

Dear {first_name} {last_name},

Please find your utility bill details below:
Electricity Usage: {electricity_usage} kWh
Water Usage: {water_usage} liters
Gas Usage: {gas_usage} m³

Total Amount Due: €{total_amount}
Due Date: {due_date}

Thank you for your prompt payment.

Regards,
Local Utility Department
"""

LETTER_TEMPLATES = {
    "approval": """
    Subject: Approval for {application_type}

    Dear {first_name} {last_name},

    Your {application_type} has been approved. Please visit the local government office to collect your documents.

    Approval ID: {approval_id}
    Collection Date: {collection_date}

    Regards,
    {department_name}
    """,
    "tax_notice": """
    Subject: Tax Refund Notification

    Dear {first_name} {last_name},

    Your income tax return has been processed. The refund amount of €{refund_amount} will be credited to your account.

    If you have any questions, please contact your local tax office.

    Regards,
    Federal Tax Office
    """,
}


def generate_advertisements(users, houses):
    advertisements = []
    for user in users:
        house = next((h for h in houses if h["houseid"] == user.get("houseid")), None)
        city = house["city"] if house else "Unknown City"
        advertisements.append(
            AD_TEMPLATES["weather"].format(
                first_name=user["firstname"],
                last_name=user["lastname"],
                 
                forecast=random.choice(["Sunny", "Rainy", "Cloudy"]),
                temperature=random.randint(15, 30),
                conditions=random.choice(["Clear skies", "Light showers", "Overcast","Partly Cloudy","Fog","Heavy rain"]),
            )
        )
    return advertisements


# Generate utility bills dynamically
def generate_utility_bills(houses, users):
    utility_bills = {}
    
    # Get the current month and calculate the due date (next month)
    current_date = datetime.now()
    month = current_date.strftime("%B")  # Month name (e.g., "January")
    
    # Set due date to the end of the current month
    last_day_of_month = (current_date.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
    due_date = last_day_of_month.strftime("%Y-%m-%d")
    
    for house in houses:
        users_in_house = [user for user in users if user["houseid"] == house["houseid"]]
        for user in users_in_house:
            utility_bills[user["userid"]] = UTILITY_TEMPLATE.format(
                first_name=user["firstname"],
                last_name=user["lastname"],
                month=month,
                electricity_usage=random.randint(100, 300),
                water_usage=random.randint(1000, 3000),
                gas_usage=random.randint(50, 200),
                total_amount=round(random.uniform(50, 200), 2),
                due_date=due_date,
            )
    
    return utility_bills

# Generate weather reports for houses
def generate_weather(houses):
    return [
        AD_TEMPLATES["weather"].format(
            city=house["city"],
            forecast=random.choice(["Sunny", "Rainy", "Cloudy"]),
            temperature=random.randint(15, 30),
            conditions=random.choice(["Clear skies", "Light showers", "Overcast"])
        )
        for house in houses
    ]

# Generate government letters using LETTER_TEMPLATES
def generate_government_letters(houses, users, letter_type="approval"):
    """
    Generates government letters for each house based on the selected letter type.
    
    :param houses: List of houses with houseid and user data
    :param users: List of users with details like first name, last name, etc.
    :param letter_type: The type of letter to generate (default is 'approval')
    :return: Dictionary of generated letters by houseid
    """
    current_date = datetime.now().strftime("%Y-%m-%d")

    return {
        house["houseid"]: LETTER_TEMPLATES[letter_type].format(
            first_name=user["firstname"],
            last_name=user["lastname"],
            application_type="Building Permit" if letter_type == "approval" else "Income Tax Refund",
            approval_id=f"GOV{house['houseid'][:3].upper()}{current_date.replace('-', '')}",
            collection_date=current_date,  # Can be dynamically set or passed as an argument
            department_name="Urban Development Department" if letter_type == "approval" else "Federal Tax Office",
            refund_amount=round(random.uniform(100, 1000), 2) if letter_type == "tax_notice" else None
        )
        for house in houses
        for user in users if user["houseid"] == house["houseid"]
    }
 
