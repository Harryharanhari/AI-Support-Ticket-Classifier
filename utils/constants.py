"""
utils/constants.py — All application-wide constants, enumerations, and UI mapping dictionaries.
"""

# ── App Metadata ─────────────────────────────────────────────────────────────

APP_TITLE = "AI Support Ticket Classifier"
APP_SUBTITLE = "E-Commerce Customer Intelligence Engine"
APP_VERSION = "2.0.0"

# ── Groq Model Options ───────────────────────────────────────────────────────

GROQ_MODELS = {
    "LLaMA 3.3 70B (Versatile)": "llama-3.3-70b-versatile",
    "LLaMA 3.1 8B (Instant)": "llama-3.1-8b-instant",
    "LLaMA 3 70B": "llama3-70b-8192",
    "Mixtral 8x7B": "mixtral-8x7b-32768",
}

DEFAULT_MODEL_LABEL = "LLaMA 3.3 70B (Versatile)"

# ── Classification Enumerations ──────────────────────────────────────────────

ISSUE_CATEGORIES = [
    "Payment Issue",
    "Refund Request",
    "Delivery Delay",
    "Product Defect",
    "Login Problem",
    "Account Suspension",
    "Technical Bug",
    "Order Cancellation",
    "Wrong Product",
    "General Inquiry",
]

ASSIGNED_TEAMS = [
    "Billing Team",
    "Delivery Team",
    "Tech Support",
    "Customer Service",
    "Fraud Team",
    "Inventory Team",
]

PRIORITIES = ["Low", "Medium", "High", "Critical"]
SENTIMENTS = ["Positive", "Neutral", "Negative", "Angry"]

# ── UI Color Mapping ─────────────────────────────────────────────────────────

PRIORITY_COLORS = {
    "Critical": "#FF4B4B",
    "High":     "#FF8C00",
    "Medium":   "#FFD700",
    "Low":      "#00C853",
}

PRIORITY_BG = {
    "Critical": "rgba(255,75,75,0.15)",
    "High":     "rgba(255,140,0,0.15)",
    "Medium":   "rgba(255,215,0,0.12)",
    "Low":      "rgba(0,200,83,0.15)",
}

SENTIMENT_STYLES = {
    "Angry":    ("🔴 Angry",    "#FF4B4B"),
    "Negative": ("🟠 Negative", "#FF8C00"),
    "Neutral":  ("⚪ Neutral",  "#8b949e"),
    "Positive": ("🟢 Positive", "#00C853"),
}

TEAM_EMOJI = {
    "Billing Team":    "💳 Billing Team",
    "Delivery Team":   "🚚 Delivery Team",
    "Tech Support":    "🛠️ Tech Support",
    "Customer Service":"🤝 Customer Service",
    "Fraud Team":      "🔍 Fraud Team",
    "Inventory Team":  "📦 Inventory Team",
}

CATEGORY_EMOJI = {
    "Payment Issue":     "💳 Payment Issue",
    "Refund Request":    "↩️ Refund Request",
    "Delivery Delay":    "📦 Delivery Delay",
    "Product Defect":    "⭐ Product Defect",
    "Login Problem":     "🔑 Login Problem",
    "Account Suspension":"🔒 Account Suspension",
    "Technical Bug":     "🐛 Technical Bug",
    "Order Cancellation":"❌ Order Cancellation",
    "Wrong Product":     "🔄 Wrong Product",
    "General Inquiry":   "❓ General Inquiry",
}

# ── LLM Configuration ────────────────────────────────────────────────────────

GENERATION_TEMPERATURE = 0.2    # Low temp for deterministic, reliable classification
MAX_OUTPUT_TOKENS = 1024
REQUEST_TIMEOUT = 30            # seconds
