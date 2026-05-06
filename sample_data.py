"""
sample_data.py — Pre-built demo tickets covering all classification scenarios.

Each entry maps a display label to a dict with:
  - input_type: "form" or "email"
  - fields: form fields (name, email, subject, body) OR raw_email text
"""

SAMPLE_TICKETS = {
    "💳 Payment Fraud — Critical": {
        "input_type": "email",
        "raw_email": """From: john.doe@gmail.com
To: support@shopmart.com
Subject: UNAUTHORIZED CHARGES ON MY ACCOUNT — I WILL SUE

I am absolutely FURIOUS. Three unauthorized charges appeared on my credit card \
ending in 4821 totaling $847.50 from your platform. I did NOT make these purchases. \
My email is john.doe@gmail.com and my phone is +1-555-234-5678.

I have already contacted my bank and filed a chargeback. If this is not resolved \
within 24 hours I will be contacting my attorney and filing a complaint with the \
Better Business Bureau. This is fraud and I expect an IMMEDIATE response.

— John Doe""",
    },

    "📦 Missing Package — High": {
        "input_type": "form",
        "name": "Sarah Mitchell",
        "email": "sarah.m@example.com",
        "subject": "My order hasn't arrived — it's been 2 weeks",
        "body": (
            "Hi, I placed order #ORD-99281 on April 22nd and the tracking page has shown "
            "'Out for Delivery' for the past 10 days with no update. The estimated delivery "
            "was April 28th. I've checked with my neighbors and no package was left. "
            "This was a birthday gift and I'm really frustrated. Can you please help me "
            "locate the package or issue a replacement? Order value was $189."
        ),
    },

    "⭐ Defective Product — Medium": {
        "input_type": "form",
        "name": "Raj Sharma",
        "email": "raj.sharma@email.com",
        "subject": "Received broken Bluetooth speaker",
        "body": (
            "Hello, I received my order (Order ID: ORD-77543) yesterday and one of the items, "
            "a Bluetooth speaker, arrived with a cracked casing and won't power on. "
            "The packaging looked fine from outside so this seems like a manufacturing defect. "
            "I'd like a replacement or a full refund. Please advise on how to return the item. "
            "I have photos if needed."
        ),
    },

    "🔐 Account Locked — Critical": {
        "input_type": "form",
        "name": "Emily Chen",
        "email": "emily.chen@gmail.com",
        "subject": "Cannot log in — account suspended without reason",
        "body": (
            "I have been trying to access my account for the past 3 days but keep getting "
            "'Account temporarily suspended' message. I tried the password reset option but the "
            "email never arrives even in spam. I have pending orders worth $340 that I need to "
            "track and my subscription auto-renews tomorrow charging my card. This is extremely "
            "urgent. Please unlock my account immediately or help me verify my identity another way."
        ),
    },

    "↩️ Refund Request — Medium": {
        "input_type": "email",
        "raw_email": """From: priya.k@outlook.com
To: support@shopmart.com
Subject: Refund request for order ORD-56210

Hi Support Team,

I returned my order ORD-56210 (a set of kitchen knives) on April 30th using your prepaid return label. \
The tracking shows the package was delivered to your warehouse on May 2nd.

It has now been 4 business days and I still haven't received my refund of $74.99. \
Your policy states refunds are processed within 3-5 business days, so I'm getting concerned.

Could you please check the status and confirm when I can expect to see the refund? \
Thank you for your help.

Best,
Priya K.""",
    },

    "🐛 Technical Bug — Medium": {
        "input_type": "form",
        "name": "Marcus Johnson",
        "email": "marcus.j@techmail.com",
        "subject": "App crashes when trying to checkout",
        "body": (
            "Your mobile app (iOS version 3.2.1) crashes every time I try to proceed "
            "past the payment step at checkout. I've tried uninstalling and reinstalling "
            "the app twice but the issue persists. My cart has 3 items worth $156 and I "
            "can't complete my purchase. The crash happens right after I tap 'Place Order'. "
            "I'm using iPhone 14 with iOS 17.4. Is there a known fix or workaround?"
        ),
    },

    "🏷️ Promo Code Issue — Low": {
        "input_type": "form",
        "name": "Tom Wilson",
        "email": "tom.w@gmail.com",
        "subject": "Discount code SAVE20 not working",
        "body": (
            "Hi there, I received a promotional email saying I could use code SAVE20 for 20% off "
            "my next purchase. I've tried entering it at checkout but it says 'Invalid or expired code'. "
            "The email says the offer is valid until May 31st 2026. There's no rush, I just want "
            "to use it before it expires. Could you check what's going on? Thanks!"
        ),
    },

    "🌐 Non-English — Order Issue": {
        "input_type": "email",
        "raw_email": """From: carlos.g@correo.es
To: support@shopmart.com
Subject: Problema con mi pedido - Order ORD-44532

Hola, compré un artículo hace una semana y todavía no he recibido ninguna \
confirmación de envío. Mi número de pedido es ORD-44532. El importe fue de €89,50. \
¿Pueden ayudarme a saber cuándo llegará? Estoy un poco preocupado porque \
la fecha estimada de entrega ya pasó hace dos días.

Gracias,
Carlos G.""",
    },
}
