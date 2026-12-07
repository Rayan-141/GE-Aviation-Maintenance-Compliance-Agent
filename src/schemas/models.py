from datetime import date, datetime
from enum import StrEnum
from pydantic import BaseModel, ConfigDict, Field


class ComplianceStatus(StrEnum):
    COMPLIANT = "COMPLIANT"
    OPEN = "OPEN"
    OVERDUE = "OVERDUE"
    UNKNOWN = "UNKNOWN"


class Aircraft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    aircraft_id: str
    aircraft_model: str
    registration: str
    engine_ids: list[str] = Field(default_factory=list)


class Bulletin(BaseModel):
    model_config = ConfigDict(extra="forbid")
    bulletin_id: str
    document_type: str = Field(pattern="^(SB|AD)$")
    issuer: str
    revision: str
    affected_engine_models: list[str] = Field(default_factory=list)
    affected_parts: list[str] = Field(default_factory=list)
    affected_serial_numbers: list[str] = Field(default_factory=list)
    mandatory: bool
    safety_critical: bool
    source_file: str
    source_section: str
    regulation_citation: str = "14 CFR 39.13"
    source_url: str | None = None
    due_date: date | None = None
    effective_date: date | None = None
    due_cycles_since_new: int | None = None
    action_summary: str


class ComplianceReport(BaseModel):
    model_config = ConfigDict(extra="forbid")
    scan_id: str
    aircraft_id: str
    scanned_at: datetime
    compliance_status: ComplianceStatus
    applicable_bulletins: list[str]
    completed_items: list[str]
    open_items: list[str]
    overdue_items: list[str]
    unknown_items: list[str]
    escalation_flags: list[str]
    citations: list[str]
    review_status: str = Field(default="PENDING", pattern="^(PENDING|APPROVED|REJECTED)$")
    review_note: str | None = None
    review_by: str | None = None
    summary: str
    finding_details: list[str] = Field(default_factory=list)
