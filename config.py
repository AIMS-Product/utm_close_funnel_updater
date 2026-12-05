"""Configuration: Close custom field IDs, sheet/tab names, and behavior tunables."""
import os

# -----------------------------------------------------------------------------
# Close CRM custom field IDs
# -----------------------------------------------------------------------------
# Note: "Funnel Name Deal (Opp)" is despite its name a LEAD-level custom field.
# UTM fields all live on the CONTACT object.
CLOSE_FIELDS = {
    "lead": {
        "funnel_name": "cf_xqDQE8fkPsWa0RNEve7hcaxKblCe6489XeZGRDzyPdX",
        "setter_name": "cf_vz6kNiu4ItFxRA8Y9HKlWIoQMq3TsdaQqKekQ2YuxVk",
        "resource_tag": "cf_PWAGlTAxZ62ybFh01xcEzVl0RHw6KUXHp4g4YFb2PgT",
        "btc_business_line": "cf_aJlNlilQZIgLLuhcymNN8fiOzewnFxrbWjLZFPmsucO",
    },
    "contact": {
        "utm_source":   "cf_HA1ayKpXNvIKtmfTfLKWTZoEdBrpq5M35d19GinU5on",
        "utm_medium":   "cf_3csfRoal7yTIJBIBTZf0wJOVTypxE7nMyx6mq9Y0x5f",
        "utm_campaign": "cf_jnbd0xzUY3tuxzxiGxBs2hONuExeXMvAoTUM2R64Lq3",
        "utm_content":  "cf_R7o66i0XPycLQHlxOLbIqk6c6j3oB8CzxF3e3apI1hn",
        "utm_term":     "cf_xmkvth6khfF5h4PS6NYUYSeVfKR1UlSN9ssGTw3xHfj",
    },
}

# -----------------------------------------------------------------------------
# Master sheet config
# -----------------------------------------------------------------------------
SHEET_ID      = os.environ.get("MASTER_SHEET_ID", "")
# Tabs to read for sheet-driven funnels. Each tab needs a 'Funnel Name'
# column plus utm_source/medium/campaign/content. Order doesn't matter.
# NOTE: Webinar/Meta/VSL are intentionally NOT read — those tabs contain
# rows describing TRAFFIC SOURCES for those funnels (e.g. utm_source=
# 'instagram' mapped to 'VSL'), which would override our channel-level
# mappings and cause spurious conflicts. They're handled by
# SIMPLE_SOURCE_MAPPINGS below until we work out the disambiguation.
SOURCE_TABS   = ["YouTube"]
MISSING_TAB   = "_Missing Funnels"
CONFLICTS_TAB = "_Conflicts"
RUN_LOG_TAB   = "_Run Log"

# The column header in the source tabs that carries the funnel name to write
# to Close. The fallback exists so we don't break if the YouTube tab still
# uses the old longer header name — remove the fallback once all tabs are
# renamed.
FUNNEL_NAME_HEADER          = "Funnel Name"
FUNNEL_NAME_HEADER_FALLBACK = "Funnel Name for Close"

# Required column headers in every source tab. Script aborts on any tab
# missing these. Both FUNNEL_NAME_HEADER variants are acceptable; the read
# code picks whichever is present.
REQUIRED_HEADERS = ["utm_source", "utm_medium", "utm_campaign", "utm_content"]

# -----------------------------------------------------------------------------
# Behavior
# -----------------------------------------------------------------------------
# Only process contacts updated within this many days.
# 7 is sufficient given typical booking windows of 2–5 days.
LOOKBACK_DAYS = 7

# BTC Business Line values to EXCLUDE from all Close searches. Used to keep
# unrelated bulk imports (other product lines, cold outreach lists) from
# flooding the utm_source and Resource Tag scans — Close's search is fuzzy
# and returns matches on tokenized substrings across the whole contact
# record, so a 15k contact import can produce thousands of false positives
# even without any utm_source set.
#
# Applied as a negation clause on the CONTACT search using the lead-level
# BTC Business Line custom field: `-lead.custom.cf_XXX:"value"`.
#
# Exact string match (case-sensitive). Leave empty to disable filtering.
EXCLUDE_BTC_BUSINESS_LINES = [
    "The Land Geek (TLG)",
]

# Abort the run if the source tab's row count drops by more than this fraction
# compared to the most recent successful run (catches broken IMPORTRANGE).
ROW_DROP_ABORT_THRESHOLD = 0.30

# DRY_RUN=true skips all Close writes; reads/reports still happen.
DRY_RUN = os.environ.get("DRY_RUN", "false").lower() == "true"

# Timezone used for all timestamps written to reports and the Python log
# output. Defaults to Pacific so it matches the GitHub Actions UI for the
# Eugene-based author. Override via REPORT_TIMEZONE env var if needed.
TIMEZONE = os.environ.get("REPORT_TIMEZONE", "America/Los_Angeles")

# Cell values that indicate the sheet didn't load properly.
INTEGRITY_FAIL_VALUES = {"#REF!", "#ERROR!", "#N/A", "Loading...", "#NAME?", "#VALUE!"}

# -----------------------------------------------------------------------------
# Simple source → funnel mappings (channels without per-campaign rules)
# -----------------------------------------------------------------------------
# For channels where every contact with this utm_source should get the same
# funnel name regardless of campaign. Sheet-driven channels (YouTube, later
# Webinar/Meta/VSL/Paid) override these if the same key appears in both.
# Keys MUST be lowercase. Values are the exact funnel name written to Close.
SIMPLE_SOURCE_MAPPINGS = {
    "instagram":        "Instagram",
    "facebook":         "Facebook",
    "x":                "X",
    "twitter":          "X",
    "x-twitter":        "X",
    "linkedin":         "Linkedin",
    "li":               "Linkedin",
    "internal-webinar": "Internal Webinar",
    "meta":             "Meta Ads",
    "newsletter":       "Mike Newsletter",
    "tiktok":           "TikTok",
    "ak-ig":            "Anthony IG",
    "anthony-ig":       "Anthony IG",
    "anthony-x":        "Anthony X",
    "anthony-li":       "Linkedin",
    "anthony-tt":       "TikTok",
    "ltf":              "LTF - In-House",
    "mike-ig":          "Instagram",
    "mike instagram":   "Instagram",
    "mike li":          "Linkedin",
    "mike-x":           "X",
    "chatbot":          "Website",
    "ghl":              "GoHighLevel",
    "google":           "Google Ads",
    "instantly":        "Reactivation Email",
    "activecampaign":   "Reactivation Email",
}

# Some integrations stuff the entire UTM query string into the utm_source
# field, e.g. "linkedin&utm_medium=Kara&utm_campaign=vp_setter&...".
# We classify these by the part before the first '&' or '?'. Applies to every
# channel where we've observed the pattern.
MALFORMED_SOURCE_PREFIXES = {
    "youtube":          "YouTube",
    "instagram":        "Instagram",
    "facebook":         "Facebook",
    "linkedin":         "Linkedin",
    "twitter":          "X",
    "x-twitter":        "X",
    "internal-webinar": "Internal Webinar",
    "meta":             "Meta Ads",
    "newsletter":       "Mike Newsletter",
    "tiktok":           "TikTok",
    "ak-ig":            "Anthony IG",
    "anthony-ig":       "Anthony IG",
    "anthony-x":        "Anthony X",
    "anthony-li":       "Linkedin",
    "anthony-tt":       "TikTok",
    "ltf":              "LTF - In-House",
    "mike-ig":          "Instagram",
    "mike instagram":   "Instagram",
    "mike li":          "Linkedin",
    "mike-x":           "X",
    "chatbot":          "Website",
    "ghl":              "GoHighLevel",
    "google":           "Google Ads",
    "instantly":        "Reactivation Email",
    "activecampaign":   "Reactivation Email",
}

# -----------------------------------------------------------------------------
# Source + medium overrides
# -----------------------------------------------------------------------------
# Some channels split into "owned" vs "agency-managed" based on utm_medium.
# If a contact's utm_source matches an outer key AND utm_medium matches an
# inner key, the inner value wins over SIMPLE_SOURCE_MAPPINGS. Falls back to
# the regular source mapping if no medium override matches.
#
# Both keys are case-insensitive (normalized to lowercase + stripped).
SOURCE_MEDIUM_OVERRIDES = {
    "facebook": dict.fromkeys(
        (
            "cpc", "ppc", "paid", "paidsearch", "paid-search", "paid_search",
            "paid search", "paidsocial", "paid-social", "paid_social",
            "paid social", "socialpaid", "social-paid", "social_paid",
            "social paid", "display", "pmax",
        ),
        "Meta Ads",
    ),
    "instagram": {
        "organic-social": "Anthony IG",
    },
}

# -----------------------------------------------------------------------------
# UTM source → setter name attribution
# -----------------------------------------------------------------------------
# When a contact comes in via one of these utm_sources, the funnel write
# ALSO writes this value to the lead's "Reactivation - Setter Name" field.
# Fill-only — an existing setter name is never overwritten. Only fires
# on the same passes where we'd write the funnel (not on already_set /
# conflict leads).
#
# The setter-name field is a Close choice field, so the values here MUST
# match exactly one of that field's configured choices in Close.
# Keys MUST be lowercase.
UTM_SOURCE_TO_SETTER = {
    "mike-ig":    "Pearl Sathekge",
    "mike-x":     "Mariam Olufumi",
    "anthony-x":  "Mariam Olufumi",
    "anthony-li": "Mariam Olufumi",
    # anthony-ig and anthony-tt intentionally omitted — funnel writes still
    # happen for these utm_sources, but no setter name is written.
}

# For utm_sources where the SETTER identity is carried in utm_medium instead
# of being implicit in the source (currently just GHL booking redirects,
# where each setter has their own redirect with a hardcoded utm_medium),
# nest the mapping by source: {utm_source: {utm_medium: setter_name}}.
#
# Only fires when the source is in this dict AND the contact's utm_medium
# matches one of the inner keys. Same fill-only + race-protected rules
# as UTM_SOURCE_TO_SETTER. If a source appears in both dicts, the flat
# UTM_SOURCE_TO_SETTER wins.
#
# Both key levels are case-insensitive.
UTM_MEDIUM_TO_SETTER = {
    "ghl": {
        "pearl": "Pearl Sathekge",
    },
}

# -----------------------------------------------------------------------------
# Resource Tag → funnel (lead-level fallback when no UTMs are present)
# -----------------------------------------------------------------------------
# Some leads (notably from the website application form) come through with
# no utm_source on any contact. For those, we fall back to the lead-level
# "Resource Tag" custom field. If a lead's Resource Tag matches a KEY below
# AND every contact on the lead has an empty utm_source, we write the VALUE
# as the funnel name.
#
# Runs as its own pass AFTER the utm_source scan. Any lead already picked up
# by the utm_source pass is skipped here — utm_source always wins.
#
# Keys are compared exactly (case-sensitive) since Resource Tag is a text
# field, not a choices field.
RESOURCE_TAG_TO_FUNNEL = {
    "website-application": "Website",
    "newsletter":          "Mike Newsletter",
}

# -----------------------------------------------------------------------------
# Overwrite policy
# -----------------------------------------------------------------------------
# Normally the script is fill-only: if the funnel field is already set we
# don't overwrite, we log a conflict. The two sets below introduce a narrow
# exception:
#
#   - If the lead's CURRENT funnel is in OVERRIDABLE_CURRENT_FUNNELS, we
#     are willing to overwrite it...
#   - ...UNLESS the funnel we're about to WRITE is in
#     NON_OVERRIDING_TARGET_FUNNELS, in which case it's treated as a
#     conflict (these are weak/ambient attribution signals that shouldn't
#     stomp on stronger ones).
#
# Exact string match, case-sensitive. Add / remove freely.
OVERRIDABLE_CURRENT_FUNNELS = {
    "Reactivation Email",
}

NON_OVERRIDING_TARGET_FUNNELS = {
    "Low Ticket Funnel",
    "LTF - Quiz Funnel",
}

# -----------------------------------------------------------------------------
# Direct funnel rewrites
# -----------------------------------------------------------------------------
# {current_funnel: target_funnel}
# Any lead whose current funnel matches a KEY gets its funnel updated to the
# VALUE, regardless of utm_source. Runs as its own pass BEFORE the utm_source
# scan, so a rewritten lead already has its new value by the time contact
# processing starts. Use for consolidation / renaming / retiring old funnels.
#
# Exact string match, case-sensitive.
FUNNEL_REWRITES = {
    "Low Ticket Funnel": "LTF - In-House",
}
