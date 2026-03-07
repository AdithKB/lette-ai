import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any

from sqlalchemy.orm import Session

from backend.app.db.models.property import Property
from backend.app.db.models.unit import Unit
from backend.app.db.models.actor import Actor
from backend.app.db.models.thread import Thread
from backend.app.db.models.message import Message
from backend.app.db.models.document import Document
from backend.app.db.repositories.property import PropertyRepository
from backend.app.db.repositories.unit import UnitRepository
from backend.app.db.repositories.actor import ActorRepository
from backend.app.db.repositories.thread import ThreadRepository
from backend.app.db.repositories.message import MessageRepository
from backend.app.db.repositories.document import DocumentRepository
from backend.app.domain.enums import ActorType, IngestionStatus


class DatasetImporter:
    def __init__(self, db: Session):
        self.db = db
        self.prop_repo = PropertyRepository(db)
        self.unit_repo = UnitRepository(db)
        self.actor_repo = ActorRepository(db)
        self.thread_repo = ThreadRepository(db)
        self.message_repo = MessageRepository(db)
        self.doc_repo = DocumentRepository(db)

    def import_from_file(self, file_path: str):
        with open(file_path, "r") as f:
            data = json.load(f)

        # 1. Import Metadata Properties
        metadata = data.get("metadata", {})
        self._import_properties(metadata.get("properties", []))

        # 2. Import Emails (Threads and Messages)
        emails = data.get("emails", [])
        self._import_emails(emails)

    def _import_properties(self, properties_data: List[dict]):
        for prop_data in properties_data:
            external_id = prop_data.get("id")
            existing = self.prop_repo.get_by_external_id(external_id)
            if not existing:
                self.prop_repo.create(obj_in={
                    "external_id": external_id,
                    "name": prop_data.get("name"),
                    "property_type": prop_data.get("type"),
                    "manager_name": prop_data.get("manager"),
                    "unit_count": prop_data.get("units"),
                    "metadata_json": prop_data
                })
            else:
                self.prop_repo.update(db_obj=existing, obj_in={
                    "name": prop_data.get("name"),
                    "property_type": prop_data.get("type"),
                    "manager_name": prop_data.get("manager"),
                    "unit_count": prop_data.get("units"),
                    "metadata_json": prop_data
                })

    def _import_emails(self, emails_data: List[dict]):
        for email_data in emails_data:
            # a. Ensure Thread
            external_thread_id = email_data.get("thread_id")
            thread = self.thread_repo.get_by_external_id(external_thread_id)
            if not thread:
                thread = self.thread_repo.create(obj_in={
                    "external_thread_id": external_thread_id,
                    "current_status": "active"
                })

            # b. Ensure Actor (Sender)
            sender_data = email_data.get("from", {})
            sender = self._get_or_create_actor(sender_data)

            # c. Ensure Message
            external_id = email_data.get("id")
            sent_at = datetime.fromisoformat(email_data.get("timestamp").replace("Z", "+00:00"))
            
            existing_msg = self.message_repo.get_by_external_id(external_id)
            if not existing_msg:
                msg = self.message_repo.create(obj_in={
                    "external_id": external_id,
                    "thread_id": thread.id,
                    "thread_position": email_data.get("thread_position"),
                    "sent_at": sent_at,
                    "sender_actor_id": sender.id,
                    "to_recipients_json": [email_data.get("to")] if isinstance(email_data.get("to"), str) else email_data.get("to", []),
                    "cc_recipients_json": [email_data.get("cc")] if isinstance(email_data.get("cc"), str) else email_data.get("cc", []),
                    "subject": email_data.get("subject"),
                    "body": email_data.get("body"),
                    "attachments_json": email_data.get("attachments", []),
                    "read": email_data.get("read", False),
                    "raw_payload_json": email_data
                })
                # d. Handle Attachments
                self._create_documents(email_data.get("attachments", []), msg)
            
            # e. Update Thread latest_message_at
            if not thread.latest_message_at or sent_at > thread.latest_message_at.replace(tzinfo=timezone.utc):
                self.thread_repo.update(db_obj=thread, obj_in={"latest_message_at": sent_at})

    def _get_or_create_actor(self, sender_data: dict) -> Actor:
        email = sender_data.get("email")
        name = sender_data.get("name")
        actor_type_str = sender_data.get("type", "unknown").lower()
        
        # Try finding by email first
        actor = None
        if email:
            actor = self.actor_repo.get_by_email(email)
            
        if not actor:
            # Map type to enum
            try:
                actor_type = ActorType(actor_type_str)
            except ValueError:
                actor_type = ActorType.UNKNOWN

            # Resolve Property and Unit if available
            property_id = None
            unit_id = None
            
            if sender_data.get("property_id"):
                prop = self.prop_repo.get_by_external_id(sender_data.get("property_id"))
                if prop:
                    property_id = prop.id
                    
                    if sender_data.get("unit"):
                        unit = self.unit_repo.get_by_label_and_property(sender_data.get("unit"), prop.id)
                        if not unit:
                            unit = self.unit_repo.create(obj_in={
                                "property_id": prop.id,
                                "unit_label": sender_data.get("unit")
                            })
                        unit_id = unit.id

            actor = self.actor_repo.create(obj_in={
                "display_name": name,
                "email": email,
                "actor_type": actor_type,
                "organization_name": sender_data.get("company"),
                "role_title": sender_data.get("role"),
                "property_id": property_id,
                "unit_id": unit_id,
                "metadata_json": sender_data
            })
        return actor

    def _create_documents(self, attachments: List[str], message: Message):
        for file_name in attachments:
            self.doc_repo.create(obj_in={
                "entity_type": "message",
                "entity_id": message.id,
                "source_message_id": message.id,
                "file_name": file_name,
                "mime_type": None, # Could infer but not in dataset
                "storage_path": f"attachments/{message.id}/{file_name}",
                "ingestion_status": IngestionStatus.PENDING
            })


def import_dataset(file_path: str, db: Session):
    importer = DatasetImporter(db)
    importer.import_from_file(file_path)
