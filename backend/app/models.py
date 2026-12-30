"""SQLAlchemy ORM models with strict per-project isolation via project_id foreign keys."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def new_id(prefix: str = "") -> str:
    uid = uuid.uuid4().hex[:12]
    return f"{prefix}_{uid}" if prefix else uid


class Project(Base):
    __tablename__ = "projects"

    id = Column(String(40), primary_key=True, default=lambda: new_id("prj"))
    name = Column(String(200), nullable=False)
    original_brief = Column(Text, nullable=False)
    detected_language = Column(String(20), default="en")  # en | ta | tanglish | mixed
    preferred_language = Column(String(20), default="en")  # en | ta | tanglish
    domain = Column(String(100), default="general")
    summary = Column(Text, default="")
    objective = Column(Text, default="")
    problem_statement = Column(Text, default="")
    target_users = Column(JSON, default=list)
    deliverables = Column(JSON, default=list)
    tech_constraints = Column(JSON, default=list)
    budget = Column(String(200), default="")
    timeline = Column(String(200), default="")
    responsibilities = Column(JSON, default=list)
    acceptance_criteria = Column(JSON, default=list)
    dependencies = Column(JSON, default=list)
    analysis_mode = Column(String(40), default="deterministic_nlp")  # llm_api | deterministic_nlp
    analysis_notes = Column(Text, default="")
    current_version = Column(Integer, default=1)
    needs_ml = Column(Boolean, default=False)
    ml_justification = Column(Text, default="")
    guide_outdated = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    requirements = relationship("Requirement", back_populates="project", cascade="all, delete-orphan")
    questions = relationship("ClarificationQuestion", back_populates="project", cascade="all, delete-orphan")
    messages = relationship("ChatMessage", back_populates="project", cascade="all, delete-orphan")
    memory_items = relationship("MemoryItem", back_populates="project", cascade="all, delete-orphan")
    decisions = relationship("Decision", back_populates="project", cascade="all, delete-orphan")
    versions = relationship("ProjectVersion", back_populates="project", cascade="all, delete-orphan")
    conflicts = relationship("ConflictItem", back_populates="project", cascade="all, delete-orphan")
    guides = relationship("ProjectGuide", back_populates="project", cascade="all, delete-orphan")
    uploads = relationship("DocumentUpload", back_populates="project", cascade="all, delete-orphan")


class Requirement(Base):
    __tablename__ = "requirements"

    id = Column(String(40), primary_key=True, default=lambda: new_id("req"))
    project_id = Column(String(40), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(250), nullable=False)
    description = Column(Text, default="")
    category = Column(String(50), default="functional")
    # functional | non_functional | feature | deliverable | constraint | timeline | budget | dependency | acceptance | objective | user_role
    status = Column(String(20), nullable=False, default="unclear")  # cleared | unclear | missing
    source_sentence = Column(Text, default="")  # Verbatim quote from user input or clarification
    classification_reason = Column(Text, default="")
    evidence_quality = Column(String(20), default="medium")  # high | medium | low | none
    clarification_needed = Column(Text, default="")
    approval_state = Column(String(30), default="user_fact")
    # Assumption Firewall labels: user_fact | user_approved | ai_suggestion | unresolved_assumption
    priority = Column(String(12), default="medium")  # high | medium | low
    is_critical = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    project = relationship("Project", back_populates="requirements")


class ClarificationQuestion(Base):
    __tablename__ = "clarification_questions"

    id = Column(String(40), primary_key=True, default=lambda: new_id("qst"))
    project_id = Column(String(40), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    requirement_id = Column(String(40), ForeignKey("requirements.id", ondelete="SET NULL"), nullable=True)
    question_key = Column(String(120), nullable=False, index=True)  # Used for duplicate prevention
    question_text = Column(Text, nullable=False)
    language = Column(String(20), default="en")
    priority = Column(String(10), default="medium")  # high | medium | low
    priority_reason = Column(Text, default="")
    impact_area = Column(String(80), default="scope")
    suggested_options = Column(JSON, default=list)  # Marked strictly as AI suggestions
    input_type = Column(String(20), default="choice")  # choice | date | text
    status = Column(String(20), default="pending")  # pending | answered | unknown | skipped
    answer_text = Column(Text, default="")
    answered_at = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    project = relationship("Project", back_populates="questions")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(String(40), primary_key=True, default=lambda: new_id("msg"))
    project_id = Column(String(40), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    thread_id = Column(String(40), default="default", index=True)
    role = Column(String(20), nullable=False)  # user | assistant | system
    content = Column(Text, nullable=False)
    language = Column(String(20), default="en")
    # Stores list of memory/message IDs retrieved for context transparency
    retrieved_context_ids = Column(JSON, default=list)
    meta = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    project = relationship("Project", back_populates="messages")


class MemoryItem(Base):
    __tablename__ = "memory_items"

    id = Column(String(40), primary_key=True, default=lambda: new_id("mem"))
    project_id = Column(String(40), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    memory_type = Column(String(40), default="fact")
    # summary | fact | decision | feature | constraint | pending_question | preference | change
    title = Column(String(200), default="")
    content = Column(Text, nullable=False)
    source_ref = Column(String(120), default="")  # message id / requirement id / brief
    approval_state = Column(String(30), default="user_fact")
    keywords = Column(JSON, default=list)
    importance = Column(Float, default=0.7)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    project = relationship("Project", back_populates="memory_items")


class Decision(Base):
    __tablename__ = "decisions"

    id = Column(String(40), primary_key=True, default=lambda: new_id("dec"))
    project_id = Column(String(40), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    topic = Column(String(180), nullable=False)
    decision_value = Column(Text, nullable=False)
    rationale = Column(Text, default="")
    source = Column(String(100), default="clarification")
    approved_by_user = Column(Boolean, default=True)
    superseded_by = Column(String(40), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    project = relationship("Project", back_populates="decisions")


class ProjectVersion(Base):
    __tablename__ = "project_versions"

    id = Column(String(40), primary_key=True, default=lambda: new_id("ver"))
    project_id = Column(String(40), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    version_number = Column(Integer, nullable=False)
    label = Column(String(200), default="")
    change_summary = Column(Text, default="")
    added_items = Column(JSON, default=list)
    modified_items = Column(JSON, default=list)
    removed_items = Column(JSON, default=list)
    impact_analysis = Column(Text, default="")
    snapshot = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    project = relationship("Project", back_populates="versions")


class ConflictItem(Base):
    __tablename__ = "conflict_items"

    id = Column(String(40), primary_key=True, default=lambda: new_id("cnf"))
    project_id = Column(String(40), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    statement_a = Column(Text, default="")
    statement_b = Column(Text, default="")
    severity = Column(String(20), default="high")  # high | medium | low
    status = Column(String(20), default="open")  # open | resolved | dismissed
    resolution_note = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    project = relationship("Project", back_populates="conflicts")


class ProjectGuide(Base):
    __tablename__ = "project_guides"

    id = Column(String(40), primary_key=True, default=lambda: new_id("gde"))
    project_id = Column(String(40), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    version = Column(Integer, default=1)
    generation_mode = Column(String(40), default="deterministic_structured")
    readiness_at_generation = Column(JSON, default=dict)
    has_unresolved_items = Column(Boolean, default=True)
    sections = Column(JSON, default=dict)  # Full structured 25-section guide
    diagrams = Column(JSON, default=dict)  # Mermaid diagrams (architecture, workflow, er)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    project = relationship("Project", back_populates="guides")


class DocumentUpload(Base):
    __tablename__ = "document_uploads"

    id = Column(String(40), primary_key=True, default=lambda: new_id("doc"))
    project_id = Column(String(40), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True)
    filename = Column(String(255), nullable=False)
    file_ext = Column(String(20), nullable=False)
    size_bytes = Column(Integer, default=0)
    extraction_method = Column(String(60), default="")
    extracted_text = Column(Text, default="")
    notes = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    project = relationship("Project", back_populates="uploads")
