"""Pydantic schemas for strict API request/response validation."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ProjectCreateRequest(BaseModel):
    name: Optional[str] = Field(default=None, max_length=200)
    brief: str = Field(..., min_length=5, max_length=30000)
    preferred_language: Optional[str] = Field(default=None, pattern="^(en|ta|tanglish)$")
    source_document_id: Optional[str] = None


class ProjectUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, max_length=200)
    original_brief: Optional[str] = None
    preferred_language: Optional[str] = Field(default=None, pattern="^(en|ta|tanglish)$")
    objective: Optional[str] = None
    problem_statement: Optional[str] = None
    target_users: Optional[List[str]] = None
    deliverables: Optional[List[Dict[str, Any]]] = None
    tech_constraints: Optional[List[str]] = None
    budget: Optional[str] = None
    timeline: Optional[str] = None
    responsibilities: Optional[List[str]] = None
    acceptance_criteria: Optional[List[str]] = None
    dependencies: Optional[List[str]] = None


class ReanalyzeRequest(BaseModel):
    brief: str = Field(..., min_length=5, max_length=30000)
    label: Optional[str] = "Scope update"
    preferred_language: Optional[str] = Field(default=None, pattern="^(en|ta|tanglish)$")


class RequirementCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=250)
    description: str = ""
    category: str = "functional"
    status: str = Field(default="cleared", pattern="^(cleared|unclear|missing)$")
    source_sentence: str = ""
    classification_reason: str = ""
    evidence_quality: str = "medium"
    clarification_needed: str = ""
    approval_state: str = Field(
        default="user_approved",
        pattern="^(user_fact|user_approved|ai_suggestion|unresolved_assumption)$",
    )
    priority: str = Field(default="medium", pattern="^(high|medium|low)$")
    is_critical: bool = False


class RequirementUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, max_length=250)
    description: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = Field(default=None, pattern="^(cleared|unclear|missing)$")
    source_sentence: Optional[str] = None
    classification_reason: Optional[str] = None
    evidence_quality: Optional[str] = None
    clarification_needed: Optional[str] = None
    approval_state: Optional[str] = Field(
        default=None,
        pattern="^(user_fact|user_approved|ai_suggestion|unresolved_assumption)$",
    )
    priority: Optional[str] = Field(default=None, pattern="^(high|medium|low)$")
    is_critical: Optional[bool] = None


class AnswerQuestionRequest(BaseModel):
    answer: str = Field(default="", max_length=5000)
    mark_unknown: bool = False
    skip: bool = False
    confirm_override: bool = False
    is_edit: bool = False
    language: Optional[str] = Field(default=None, pattern="^(en|ta|tanglish)$")


class ChatSendRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=10000)
    thread_id: str = "default"
    language: Optional[str] = Field(default=None, pattern="^(en|ta|tanglish)$")


class ConflictResolveRequest(BaseModel):
    status: str = Field(..., pattern="^(resolved|dismissed|open)$")
    resolution_note: str = ""


class GuideGenerateRequest(BaseModel):
    proceed_with_unresolved: bool = True
    language: Optional[str] = Field(default=None, pattern="^(en|ta|tanglish)$")


class GuideUpdateRequest(BaseModel):
    sections: Dict[str, Any]


class ResearchSearchRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=300)
    max_results: int = Field(default=6, ge=1, le=15)
    source: str = Field(default="all", pattern="^(all|arxiv|semantic_scholar)$")


class RequirementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str
    title: str
    description: str
    category: str
    status: str
    source_sentence: str
    classification_reason: str
    evidence_quality: str
    clarification_needed: str
    approval_state: str
    priority: str = "medium"
    is_critical: bool
    created_at: datetime
    updated_at: datetime


class QuestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str
    requirement_id: Optional[str]
    question_key: str
    question_text: str
    language: str
    priority: str
    priority_reason: str
    impact_area: str
    suggested_options: List[str]
    input_type: str = "choice"
    status: str
    answer_text: str
    answered_at: Optional[datetime]
    updated_at: Optional[datetime] = None
    created_at: datetime


class ChatMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str
    thread_id: str
    role: str
    content: str
    language: str
    retrieved_context_ids: List[str]
    meta: Dict[str, Any]
    created_at: datetime


class MemoryItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str
    memory_type: str
    title: str
    content: str
    source_ref: str
    approval_state: str
    keywords: List[str]
    importance: float
    created_at: datetime


class DecisionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str
    topic: str
    decision_value: str
    rationale: str
    source: str
    approved_by_user: bool
    superseded_by: Optional[str]
    created_at: datetime


class ConflictOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str
    title: str
    description: str
    statement_a: str
    statement_b: str
    severity: str
    status: str
    resolution_note: str
    created_at: datetime


class VersionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str
    version_number: int
    label: str
    change_summary: str
    added_items: List[Any]
    modified_items: List[Any]
    removed_items: List[Any]
    impact_analysis: str
    snapshot: Dict[str, Any]
    created_at: datetime


class GuideOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str
    version: int
    generation_mode: str
    readiness_at_generation: Dict[str, Any]
    has_unresolved_items: bool
    sections: Dict[str, Any]
    diagrams: Dict[str, Any]
    created_at: datetime
    updated_at: datetime


class ProjectSummaryOut(BaseModel):
    id: str
    name: str
    original_brief: str
    detected_language: str
    preferred_language: str
    domain: str
    summary: str
    analysis_mode: str
    current_version: int
    cleared_count: int = 0
    unclear_count: int = 0
    missing_count: int = 0
    pending_questions_count: int = 0
    open_conflicts_count: int = 0
    created_at: datetime
    updated_at: datetime
