"""In-memory knowledge base seeded from frontend mockData.ts."""

from backend.app.schemas.workflow.triage import KnowledgeBaseEntry

KNOWLEDGE_BASE: list[KnowledgeBaseEntry] = [
    # Citynorth Quarter (prop_001)
    KnowledgeBaseEntry(id="kb-001", property_id="prop_001", category="wifi", question="What is the WiFi password?", answer="citynorth2024 (network: CityNorth-Residents)"),
    KnowledgeBaseEntry(id="kb-002", property_id="prop_001", category="contacts", question="Emergency plumber?", answer="Dublin Maintenance Solutions — Barry, 01-555-0177"),
    KnowledgeBaseEntry(id="kb-003", property_id="prop_001", category="bin_collection", question="When is bin collection?", answer="Tuesday and Friday mornings, bins out by 7am"),
    KnowledgeBaseEntry(id="kb-004", property_id="prop_001", category="contacts", question="Security/Concierge?", answer="Donal, on-site 24/7, ext. 401"),
    KnowledgeBaseEntry(id="kb-005", property_id="prop_001", category="lease_terms", question="Notice period for early termination?", answer="30-day written notice required per lease clause 14.2"),
    KnowledgeBaseEntry(id="kb-006", property_id="prop_001", category="nearby", question="Nearest supermarket?", answer="Dunnes Stores — 200m east on Main Street"),
    KnowledgeBaseEntry(id="kb-007", property_id="prop_001", category="building_rules", question="Quiet hours?", answer="11pm to 7am. No music audible outside unit."),
    KnowledgeBaseEntry(id="kb-008", property_id="prop_001", category="parking", question="Visitor parking?", answer="Spaces P1-P6 in basement level 2. Max 4 hours, register at concierge."),
    # Reds Works (prop_002)
    KnowledgeBaseEntry(id="kb-101", property_id="prop_002", category="wifi", question="What is the WiFi password?", answer="redsworks2025 (network: RedsWorks-Res)"),
    KnowledgeBaseEntry(id="kb-102", property_id="prop_002", category="contacts", question="Emergency plumber?", answer="Aquafix Ireland — Niall, 01-555-0233"),
    KnowledgeBaseEntry(id="kb-103", property_id="prop_002", category="bin_collection", question="When is bin collection?", answer="Monday and Thursday mornings, bins out by 6:30am"),
    KnowledgeBaseEntry(id="kb-104", property_id="prop_002", category="lease_terms", question="RPZ status?", answer="Designated Rent Pressure Zone — max 2% annual increase"),
    KnowledgeBaseEntry(id="kb-105", property_id="prop_002", category="parking", question="Parking included?", answer="One space per 2-bed unit. Extra spaces 120 EUR/month."),
    KnowledgeBaseEntry(id="kb-106", property_id="prop_002", category="building_rules", question="Pet policy?", answer="Small pets allowed with written approval. Max 10kg. 200 EUR deposit."),
    # Graylings (prop_003)
    KnowledgeBaseEntry(id="kb-201", property_id="prop_003", category="wifi", question="What is the WiFi password?", answer="graylings_guest (network: Graylings-Common)"),
    KnowledgeBaseEntry(id="kb-202", property_id="prop_003", category="contacts", question="Emergency electrician?", answer="Crest Electrical — Mairead, 01-555-0188"),
    KnowledgeBaseEntry(id="kb-203", property_id="prop_003", category="bin_collection", question="When is bin collection?", answer="Wednesday and Saturday mornings"),
    KnowledgeBaseEntry(id="kb-204", property_id="prop_003", category="building_rules", question="Quiet hours?", answer="10pm to 8am. Formal noise complaints after 3 incidents."),
    KnowledgeBaseEntry(id="kb-205", property_id="prop_003", category="nearby", question="Nearest gym?", answer="FLYEfit — 5 min walk, discounted membership for residents"),
    # Ilah Residences (prop_004)
    KnowledgeBaseEntry(id="kb-301", property_id="prop_004", category="wifi", question="What is the WiFi password?", answer="ilah_res_2026 (network: Ilah-Residents)"),
    KnowledgeBaseEntry(id="kb-302", property_id="prop_004", category="contacts", question="Building manager?", answer="Cormac Daly — cormac.daly@manageco.ie, ext. 302"),
    KnowledgeBaseEntry(id="kb-303", property_id="prop_004", category="lease_terms", question="Deposit return timeline?", answer="Within 14 days of move-out inspection, less any deductions"),
    KnowledgeBaseEntry(id="kb-304", property_id="prop_004", category="lease_terms", question="Minimum lease term?", answer="12 months standard. 6-month corporate lets available."),
    KnowledgeBaseEntry(id="kb-305", property_id="prop_004", category="nearby", question="Nearest Luas stop?", answer="Spencer Dock — 3 min walk"),
    # Thornbury Village (prop_005)
    KnowledgeBaseEntry(id="kb-401", property_id="prop_005", category="wifi", question="What is the WiFi password?", answer="thornbury_village (network: Thornbury-Wifi)"),
    KnowledgeBaseEntry(id="kb-402", property_id="prop_005", category="contacts", question="Property manager?", answer="Orla Nolan — orla.nolan@manageco.ie, 01-555-0301"),
    KnowledgeBaseEntry(id="kb-403", property_id="prop_005", category="lease_terms", question="Rent payment method?", answer="Direct debit (AIB/BOI/PTSB). Revolut mandates accepted."),
    KnowledgeBaseEntry(id="kb-404", property_id="prop_005", category="bin_collection", question="When is bin collection?", answer="Wednesday mornings. Green/brown alternate weekly."),
    KnowledgeBaseEntry(id="kb-405", property_id="prop_005", category="parking", question="Parking allocation?", answer="One designated space per unit. No visitor parking on-site."),
]

PROPERTY_NAMES: dict[str, str] = {
    "prop_001": "Citynorth Quarter",
    "prop_002": "Reds Works",
    "prop_003": "Graylings",
    "prop_004": "Ilah Residences",
    "prop_005": "Thornbury Village",
}


def get_kb_entries(property_id: str) -> list[KnowledgeBaseEntry]:
    """Return all knowledge base entries for a given property."""
    return [e for e in KNOWLEDGE_BASE if e.property_id == property_id]


def format_kb_context(property_id: str) -> str:
    """Format KB entries as a text block for injection into the LLM prompt."""
    entries = get_kb_entries(property_id)
    if not entries:
        return "No knowledge base entries found for this property."
    property_name = PROPERTY_NAMES.get(property_id, property_id)
    lines = [f"Property: {property_name} ({property_id})", ""]
    for e in entries:
        lines.append(f"- [{e.category}] Q: {e.question} A: {e.answer}")
    return "\n".join(lines)
