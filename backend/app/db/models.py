from sqlalchemy import Column, String, Integer, ForeignKey, Text, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    workspaces = relationship("Workspace", back_populates="owner")

class Workspace(Base):
    __tablename__ = "workspaces"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    name = Column(String, nullable=False)

    owner = relationship("User", back_populates="workspaces")
    debates = relationship("Debate", back_populates="workspace")

class Philosopher(Base):
    __tablename__ = "philosophers"

    id = Column(String, primary_key=True) # e.g., "socrates"
    name = Column(String, nullable=False)
    birth_year = Column(Integer)
    death_year = Column(Integer)
    system_prompt = Column(Text)
    personality_profile = Column(Text)

    documents = relationship("Document", back_populates="philosopher")
    participations = relationship("DebateParticipant", back_populates="philosopher")

class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    philosopher_id = Column(String, ForeignKey("philosophers.id"))
    title = Column(String, nullable=False)
    file_url = Column(String)
    status = Column(String) # e.g., "processing", "indexed"

    philosopher = relationship("Philosopher", back_populates="documents")

class Debate(Base):
    __tablename__ = "debates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"))
    topic = Column(String, nullable=False)
    format = Column(String) # e.g., "one-on-one", "round-table"
    moderator_mode = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    workspace = relationship("Workspace", back_populates="debates")
    participants = relationship("DebateParticipant", back_populates="debate")
    messages = relationship("Message", back_populates="debate")

class DebateParticipant(Base):
    __tablename__ = "debate_participants"

    debate_id = Column(UUID(as_uuid=True), ForeignKey("debates.id"), primary_key=True)
    philosopher_id = Column(String, ForeignKey("philosophers.id"), primary_key=True)

    debate = relationship("Debate", back_populates="participants")
    philosopher = relationship("Philosopher", back_populates="participations")

class Message(Base):
    __tablename__ = "messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    debate_id = Column(UUID(as_uuid=True), ForeignKey("debates.id"))
    sender_id = Column(String) # Could be user UUID or philosopher string ID
    content = Column(Text, nullable=False)
    citations = Column(JSON) # Store retrieved chunks metadata
    timestamp = Column(DateTime, default=datetime.utcnow)

    debate = relationship("Debate", back_populates="messages")
