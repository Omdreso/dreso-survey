"""
Configuration file for Streamlit Survey App
Customize settings here to match your needs
"""

# ============================================================================
# FILE PATHS
# ============================================================================

QUESTIONS_CSV = "data/categorized/mmlu_pro_by_service.csv"
RESPONSES_DIR = "survey_responses"

# ============================================================================
# DOMAIN OPTIONS
# ============================================================================

DOMAINS = [
    "BP - Building Performance",
    "CM - Construction Management",
    "EngC - Engineering Consulting",
    "INFRA - Infrastructure",
    "IDS - Integrated Design",
    "PM - Project Management",
    "REC - Real Estate Consulting",
    "UX - User Experience",
    "Other (specify below)"
]

DOMAIN_DESCRIPTIONS = {
    "BP": "Energy efficiency, sustainability, building physics, green building, LEED/BREEAM",
    "CM": "Site management, quality control, safety, project supervision",
    "EngC": "MEP systems, commissioning, energy design, building systems",
    "INFRA": "Mobility, transportation, roads/bridges, urban planning",
    "IDS": "Architecture, BIM, structural engineering, facade systems",
    "PM": "Cost management, scheduling, risk management, budget control",
    "REC": "Asset strategy, portfolio management, property valuation, due diligence",
    "UX": "Workplace design, interior design, space planning, new work"
}

# ============================================================================
# UI SETTINGS
# ============================================================================

# App title and branding
APP_TITLE = "Domain Expert Survey - Drees & Sommer"
APP_ICON = "📋"
COMPANY_NAME = "Drees & Sommer"

# Number of questions per section (for progress tracking)
QUESTIONS_PER_SECTION = 20

# ============================================================================
# FEATURE FLAGS
# ============================================================================

# Enable/disable features
ENABLE_NOTES_FIELD = True  # Allow reviewers to add optional notes
ENABLE_SKIP_BUTTON = True  # Allow skipping questions
ENABLE_ADMIN_PANEL = True  # Enable admin panel (access via ?admin=true)
ENABLE_AUTO_SAVE = True    # Auto-save on every navigation

# ============================================================================
# EXPORT SETTINGS
# ============================================================================

# Export format options
EXPORT_FORMAT = "csv"  # Options: "csv", "excel", "json"
EXPORT_ENCODING = "utf-8-sig"  # Use utf-8-sig for Excel compatibility

# ============================================================================
# PROGRESS TRACKING
# ============================================================================

# Auto-save frequency (every N questions)
AUTOSAVE_FREQUENCY = 1  # Save after every question

# Show progress indicators
SHOW_PROGRESS_BAR = True
SHOW_COMPLETION_PERCENTAGE = True
SHOW_SECTION_NUMBER = True

# ============================================================================
# VALIDATION SETTINGS
# ============================================================================

# Require all fields to be filled before saving
REQUIRE_ALL_FIELDS = False  # Set to True to enforce completion

# Minimum rating value
MIN_RATING = 1
MAX_RATING = 5

# ============================================================================
# STYLING
# ============================================================================

# Color scheme (defined in .streamlit/config.toml)
PRIMARY_COLOR = "#FF4B4B"
BACKGROUND_COLOR = "#FFFFFF"
SECONDARY_BACKGROUND_COLOR = "#F0F2F6"
TEXT_COLOR = "#262730"

# ============================================================================
# DEPLOYMENT SETTINGS
# ============================================================================

# For cloud deployment (Streamlit Cloud, Heroku, etc.)
CLOUD_STORAGE = None  # Options: None, "s3", "gcs", "azure"

# Storage configuration (if using cloud storage)
STORAGE_CONFIG = {
    "bucket_name": "",
    "credentials_path": "",
}
