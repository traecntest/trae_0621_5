from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from datetime import datetime
from utils.encryption import EncryptionUtil


@dataclass
class FamilyMember:
    id: Optional[int] = None
    name: str = ""
    relation: str = ""
    gender: str = ""
    birth_date: str = ""
    phone: str = ""
    id_card: str = ""
    blood_type: str = ""
    height: Optional[float] = None
    weight: Optional[float] = None
    allergies: str = ""
    chronic_diseases: str = ""
    notes: str = ""
    avatar: Optional[bytes] = None
    created_at: str = ""
    updated_at: str = ""

    @property
    def age(self) -> Optional[int]:
        if not self.birth_date:
            return None
        try:
            birth = datetime.strptime(self.birth_date, "%Y-%m-%d")
            today = datetime.now()
            return today.year - birth.year - (
                (today.month, today.day) < (birth.month, birth.day)
            )
        except:
            return None

    @property
    def bmi(self) -> Optional[float]:
        if self.height and self.weight and self.height > 0:
            height_m = self.height / 100
            return round(self.weight / (height_m * height_m), 2)
        return None

    def to_dict(self) -> Dict[str, Any]:
        enc = EncryptionUtil()
        return {
            "name": enc.encrypt(self.name),
            "relation": self.relation,
            "gender": self.gender,
            "birth_date": self.birth_date,
            "phone": enc.encrypt(self.phone),
            "id_card": enc.encrypt(self.id_card),
            "blood_type": self.blood_type,
            "height": self.height,
            "weight": self.weight,
            "allergies": enc.encrypt(self.allergies),
            "chronic_diseases": enc.encrypt(self.chronic_diseases),
            "notes": enc.encrypt(self.notes),
            "avatar": enc.encrypt_bytes(self.avatar) if self.avatar else None,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FamilyMember":
        enc = EncryptionUtil()
        return cls(
            id=data.get("id"),
            name=enc.decrypt(data.get("name", "")),
            relation=data.get("relation", ""),
            gender=data.get("gender", ""),
            birth_date=data.get("birth_date", ""),
            phone=enc.decrypt(data.get("phone", "")),
            id_card=enc.decrypt(data.get("id_card", "")),
            blood_type=data.get("blood_type", ""),
            height=data.get("height"),
            weight=data.get("weight"),
            allergies=enc.decrypt(data.get("allergies", "")),
            chronic_diseases=enc.decrypt(data.get("chronic_diseases", "")),
            notes=enc.decrypt(data.get("notes", "")),
            avatar=enc.decrypt_bytes(data.get("avatar")) if data.get("avatar") else None,
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )


@dataclass
class MedicalReport:
    id: Optional[int] = None
    member_id: int = 0
    report_type: str = ""
    report_date: str = ""
    hospital: str = ""
    department: str = ""
    doctor: str = ""
    diagnosis: str = ""
    conclusion: str = ""
    file_path: str = ""
    file_data: Optional[bytes] = None
    is_ocr_processed: int = 0
    created_at: str = ""
    updated_at: str = ""
    indicators: List["HealthIndicator"] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        enc = EncryptionUtil()
        return {
            "member_id": self.member_id,
            "report_type": self.report_type,
            "report_date": self.report_date,
            "hospital": enc.encrypt(self.hospital),
            "department": enc.encrypt(self.department),
            "doctor": enc.encrypt(self.doctor),
            "diagnosis": enc.encrypt(self.diagnosis),
            "conclusion": enc.encrypt(self.conclusion),
            "file_path": self.file_path,
            "file_data": enc.encrypt_bytes(self.file_data) if self.file_data else None,
            "is_ocr_processed": self.is_ocr_processed,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MedicalReport":
        enc = EncryptionUtil()
        return cls(
            id=data.get("id"),
            member_id=data.get("member_id", 0),
            report_type=data.get("report_type", ""),
            report_date=data.get("report_date", ""),
            hospital=enc.decrypt(data.get("hospital", "")),
            department=enc.decrypt(data.get("department", "")),
            doctor=enc.decrypt(data.get("doctor", "")),
            diagnosis=enc.decrypt(data.get("diagnosis", "")),
            conclusion=enc.decrypt(data.get("conclusion", "")),
            file_path=data.get("file_path", ""),
            file_data=enc.decrypt_bytes(data.get("file_data")) if data.get("file_data") else None,
            is_ocr_processed=data.get("is_ocr_processed", 0),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )


@dataclass
class HealthIndicator:
    id: Optional[int] = None
    report_id: Optional[int] = None
    member_id: int = 0
    indicator_category: str = ""
    indicator_code: str = ""
    indicator_name: str = ""
    value: str = ""
    unit: str = ""
    reference_range: str = ""
    is_abnormal: int = 0
    measure_date: str = ""
    created_at: str = ""

    @property
    def numeric_value(self) -> Optional[float]:
        try:
            return float(self.value)
        except (ValueError, TypeError):
            return None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "report_id": self.report_id,
            "member_id": self.member_id,
            "indicator_category": self.indicator_category,
            "indicator_code": self.indicator_code,
            "indicator_name": self.indicator_name,
            "value": self.value,
            "unit": self.unit,
            "reference_range": self.reference_range,
            "is_abnormal": self.is_abnormal,
            "measure_date": self.measure_date,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "HealthIndicator":
        return cls(
            id=data.get("id"),
            report_id=data.get("report_id"),
            member_id=data.get("member_id", 0),
            indicator_category=data.get("indicator_category", ""),
            indicator_code=data.get("indicator_code", ""),
            indicator_name=data.get("indicator_name", ""),
            value=data.get("value", ""),
            unit=data.get("unit", ""),
            reference_range=data.get("reference_range", ""),
            is_abnormal=data.get("is_abnormal", 0),
            measure_date=data.get("measure_date", ""),
            created_at=data.get("created_at", ""),
        )


@dataclass
class MedicationRecord:
    id: Optional[int] = None
    member_id: int = 0
    drug_name: str = ""
    dosage: str = ""
    frequency: str = ""
    start_date: str = ""
    end_date: str = ""
    notes: str = ""
    is_active: int = 1
    created_at: str = ""

    def to_dict(self) -> Dict[str, Any]:
        enc = EncryptionUtil()
        return {
            "member_id": self.member_id,
            "drug_name": enc.encrypt(self.drug_name),
            "dosage": enc.encrypt(self.dosage),
            "frequency": self.frequency,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "notes": enc.encrypt(self.notes),
            "is_active": self.is_active,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MedicationRecord":
        enc = EncryptionUtil()
        return cls(
            id=data.get("id"),
            member_id=data.get("member_id", 0),
            drug_name=enc.decrypt(data.get("drug_name", "")),
            dosage=enc.decrypt(data.get("dosage", "")),
            frequency=data.get("frequency", ""),
            start_date=data.get("start_date", ""),
            end_date=data.get("end_date", ""),
            notes=enc.decrypt(data.get("notes", "")),
            is_active=data.get("is_active", 1),
            created_at=data.get("created_at", ""),
        )


@dataclass
class Reminder:
    id: Optional[int] = None
    member_id: Optional[int] = None
    reminder_type: str = ""
    title: str = ""
    description: str = ""
    reminder_time: str = ""
    repeat_interval: str = ""
    is_enabled: int = 1
    is_completed: int = 0
    created_at: str = ""

    def to_dict(self) -> Dict[str, Any]:
        enc = EncryptionUtil()
        return {
            "member_id": self.member_id,
            "reminder_type": self.reminder_type,
            "title": enc.encrypt(self.title),
            "description": enc.encrypt(self.description),
            "reminder_time": self.reminder_time,
            "repeat_interval": self.repeat_interval,
            "is_enabled": self.is_enabled,
            "is_completed": self.is_completed,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Reminder":
        enc = EncryptionUtil()
        return cls(
            id=data.get("id"),
            member_id=data.get("member_id"),
            reminder_type=data.get("reminder_type", ""),
            title=enc.decrypt(data.get("title", "")),
            description=enc.decrypt(data.get("description", "")),
            reminder_time=data.get("reminder_time", ""),
            repeat_interval=data.get("repeat_interval", ""),
            is_enabled=data.get("is_enabled", 1),
            is_completed=data.get("is_completed", 0),
            created_at=data.get("created_at", ""),
        )


@dataclass
class VisitRecord:
    id: Optional[int] = None
    member_id: int = 0
    visit_date: str = ""
    hospital: str = ""
    department: str = ""
    doctor: str = ""
    symptoms: str = ""
    diagnosis: str = ""
    prescription: str = ""
    next_visit_date: str = ""
    notes: str = ""
    created_at: str = ""

    def to_dict(self) -> Dict[str, Any]:
        enc = EncryptionUtil()
        return {
            "member_id": self.member_id,
            "visit_date": self.visit_date,
            "hospital": enc.encrypt(self.hospital),
            "department": enc.encrypt(self.department),
            "doctor": enc.encrypt(self.doctor),
            "symptoms": enc.encrypt(self.symptoms),
            "diagnosis": enc.encrypt(self.diagnosis),
            "prescription": enc.encrypt(self.prescription),
            "next_visit_date": self.next_visit_date,
            "notes": enc.encrypt(self.notes),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VisitRecord":
        enc = EncryptionUtil()
        return cls(
            id=data.get("id"),
            member_id=data.get("member_id", 0),
            visit_date=data.get("visit_date", ""),
            hospital=enc.decrypt(data.get("hospital", "")),
            department=enc.decrypt(data.get("department", "")),
            doctor=enc.decrypt(data.get("doctor", "")),
            symptoms=enc.decrypt(data.get("symptoms", "")),
            diagnosis=enc.decrypt(data.get("diagnosis", "")),
            prescription=enc.decrypt(data.get("prescription", "")),
            next_visit_date=data.get("next_visit_date", ""),
            notes=enc.decrypt(data.get("notes", "")),
            created_at=data.get("created_at", ""),
        )
