import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any

import pandas as pd
from sqlalchemy.orm import Session

from backend.app.db.models.property import Property as PropertyModel
from backend.app.db.models.unit import Unit as UnitModel
from backend.app.db.models.actor import Actor as ActorModel
from backend.app.db.models.thread import Thread as ThreadModel
from backend.app.db.models.message import Message as MessageModel
from backend.app.db.models.document import Document as DocumentModel
from backend.app.db.repositories.property import PropertyRepository
from backend.app.db.repositories.unit import UnitRepository
from backend.app.db.repositories.actor import ActorRepository
from backend.app.db.repositories.thread import ThreadRepository
from backend.app.db.repositories.message import MessageRepository
from backend.app.db.repositories.document import DocumentRepository
from backend.app.domain.enums import ActorType, IngestionStatus

# Map recipient addresses or managers to property external IDs
PROPERTY_EMAIL_MAP = {
    "citynorth@manageco.ie": "prop_001",
    "sarah.brennan@manageco.ie": "prop_001",
    "redsworks@manageco.ie": "prop_002",
    "james.oconnor@manageco.ie": "prop_002",
    "graylings@manageco.ie": "prop_003",
    "aisling.murphy@manageco.ie": "prop_003",
    "ilah@manageco.ie": "prop_004",
    "ronan.omara@manageco.ie": "prop_004",
    "thornbury@manageco.ie": "prop_005",
    "claire.holland@manageco.ie": "prop_005",
}

class DatasetImporter:
    def __init__(self, db: Session):
        self.db = db
        self.prop_repo = PropertyRepository(db)
        self.unit_repo = UnitRepository(db)
        self.actor_repo = ActorRepository(db)
        self.thread_repo = ThreadRepository(db)
        self.message_repo = MessageRepository(db)
        self.doc_repo = DocumentRepository(db)
        self.prop_ext_to_uuid = {}

    def import_from_file(self, file_path: str):
        with open(file_path, "r") as f:
            data = json.load(f)

        # 1. Import Metadata Properties
        metadata = data.get("metadata", {})
        self._import_properties(metadata.get("properties", []))

        # 2. Preprocess Emails using pandas
        emails = data.get("emails", [])
        if not emails:
            return

        df_emails = pd.DataFrame(emails)
        # Replace NaN with None for database compatibility
        df_emails = df_emails.where(pd.notnull(df_emails), None)
        
        # 3. Import Threads and Messages
        self._import_emails_df(df_emails)

    def _import_properties(self, properties_data: List[dict]):
        for prop_data in properties_data:
            external_id = prop_data.get("id")
            existing = self.prop_repo.get_by_external_id(external_id)
            if not existing:
                prop = self.prop_repo.create(obj_in={
                    "external_id": external_id,
                    "name": prop_data.get("name"),
                    "property_type": prop_data.get("type"),
                    "manager_name": prop_data.get("manager"),
                    "unit_count": prop_data.get("units"),
                    "metadata_json": prop_data
                })
            else:
                prop = self.prop_repo.update(db_obj=existing, obj_in={
                    "name": prop_data.get("name"),
                    "property_type": prop_data.get("type"),
                    "manager_name": prop_data.get("manager"),
                    "unit_count": prop_data.get("units"),
                    "metadata_json": prop_data
                })
            self.prop_ext_to_uuid[external_id] = prop.id

    def _import_emails_df(self, df_emails: pd.DataFrame):
        # Sort by timestamp to ensure threads are created with correct latest_message_at
        df_emails['sent_at'] = pd.to_datetime(df_emails['timestamp'])
        df_emails = df_emails.sort_values('sent_at')

        for _, row in df_emails.iterrows():
            email_data = row.to_dict()
            
            # a. Resolve Property ID
            property_ext_id = self._infer_property_ext_id(email_data)
            property_uuid = self.prop_ext_to_uuid.get(property_ext_id)

            # b. Ensure Thread
            external_thread_id = email_data.get("thread_id")
            thread = self.thread_repo.get_by_external_id(external_thread_id)
            if not thread:
                thread = self.thread_repo.create(obj_in={
                    "external_thread_id": external_thread_id,
                    "property_id": property_uuid,
                    "current_status": "active"
                })
            elif property_uuid and not thread.property_id:
                # Update thread with property_id if it was missing
                self.thread_repo.update(db_obj=thread, obj_in={"property_id": property_uuid})

            # c. Ensure Actor (Sender)
            sender_data = email_data.get("from", {})
            sender = self._get_or_create_actor(sender_data, property_uuid)

            # d. Ensure Message
            external_id = email_data.get("id")
            sent_at = row['sent_at'].to_pydatetime()
            if sent_at.tzinfo is None:
                sent_at = sent_at.replace(tzinfo=timezone.utc)
            
            # Create a serializable version for raw_payload_json
            serializable_payload = email_data.copy()
            for key, value in serializable_payload.items():
                if isinstance(value, (pd.Timestamp, datetime)):
                    serializable_payload[key] = value.isoformat()
                elif isinstance(value, float) and pd.isna(value):
                    serializable_payload[key] = None

            existing_msg = self.message_repo.get_by_external_id(external_id)
            if not existing_msg:
                to_list = self._clean_list(email_data.get("to"))
                cc_list = self._clean_list(email_data.get("cc"))
                attachments = self._clean_list(email_data.get("attachments"))

                msg = self.message_repo.create(obj_in={
                    "external_id": external_id,
                    "property_id": property_uuid,
                    "thread_id": thread.id,
                    "thread_position": email_data.get("thread_position"),
                    "sent_at": sent_at,
                    "sender_actor_id": sender.id,
                    "to_recipients_json": to_list,
                    "cc_recipients_json": cc_list,
                    "subject": email_data.get("subject"),
                    "body": email_data.get("body"),
                    "attachments_json": attachments,
                    "read": email_data.get("read", False),
                    "raw_payload_json": serializable_payload
                })
                # e. Handle Attachments
                self._create_documents(attachments, msg)
            
            # f. Update Thread latest_message_at
            if not thread.latest_message_at or sent_at > thread.latest_message_at.replace(tzinfo=timezone.utc):
                self.thread_repo.update(db_obj=thread, obj_in={"latest_message_at": sent_at})

    def _clean_list(self, val: Any) -> List[Any]:
        if val is None or (isinstance(val, float) and pd.isna(val)):
            return []
        if isinstance(val, str):
            return [val]
        if isinstance(val, list):
            return [v for v in val if not (isinstance(v, float) and pd.isna(v))]
        return []

    def _infer_property_ext_id(self, email_data: dict) -> Optional[str]:
        # 1. Check sender's property_id
        sender_data = email_data.get("from", {})
        if sender_data.get("property_id"):
            return sender_data.get("property_id")
        
        # 2. Check TO/CC against map
        to_addr = email_data.get("to")
        cc_addr = email_data.get("cc")
        
        if isinstance(to_addr, str) and to_addr in PROPERTY_EMAIL_MAP:
            return PROPERTY_EMAIL_MAP[to_addr]
        
        if isinstance(cc_addr, str) and cc_addr in PROPERTY_EMAIL_MAP:
            return PROPERTY_EMAIL_MAP[cc_addr]
        
        # 3. Check list of TO/CC if they are lists
        if isinstance(to_addr, list):
            for addr in to_addr:
                if addr in PROPERTY_EMAIL_MAP:
                    return PROPERTY_EMAIL_MAP[addr]
        
        if isinstance(cc_addr, list):
            for addr in cc_addr:
                if addr in PROPERTY_EMAIL_MAP:
                    return PROPERTY_EMAIL_MAP[addr]
                    
        return None

    def _get_or_create_actor(self, sender_data: dict, current_property_uuid: Optional[uuid.UUID]) -> ActorModel:
        email = sender_data.get("email")
        name = sender_data.get("name")
        actor_type_str = sender_data.get("type", "unknown").lower()
        
        # Resolve Property from sender data if specified, otherwise use current
        property_id = current_property_uuid
        if sender_data.get("property_id"):
            prop_ext_id = sender_data.get("property_id")
            if prop_ext_id in self.prop_ext_to_uuid:
                property_id = self.prop_ext_to_uuid[prop_ext_id]
            else:
                # Try repository directly if not in our cache
                prop = self.prop_repo.get_by_external_id(prop_ext_id)
                if prop:
                    property_id = prop.id
                    self.prop_ext_to_uuid[prop_ext_id] = prop.id

        # Try finding by email and property
        actor = None
        if email:
            actor = self.actor_repo.get_by_email(email, property_id)
            
        if not actor:
            # Map type to enum
            try:
                actor_type = ActorType(actor_type_str)
            except ValueError:
                actor_type = ActorType.UNKNOWN

            # Resolve Unit if available
            unit_id = None
            if property_id and sender_data.get("unit"):
                unit_label = sender_data.get("unit")
                unit = self.unit_repo.get_by_label_and_property(unit_label, property_id)
                if not unit:
                    unit = self.unit_repo.create(obj_in={
                        "property_id": property_id,
                        "unit_label": unit_label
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

    def _create_documents(self, attachments: List[str], message: MessageModel):
        for file_name in attachments:
            self.doc_repo.create(obj_in={
                "entity_type": "message",
                "entity_id": message.id,
                "source_message_id": message.id,
                "file_name": file_name,
                "mime_type": None,
                "storage_path": f"attachments/{message.id}/{file_name}",
                "ingestion_status": IngestionStatus.PENDING
            })


def import_dataset(file_path: str, db: Session):
    importer = DatasetImporter(db)
    importer.import_from_file(file_path)
