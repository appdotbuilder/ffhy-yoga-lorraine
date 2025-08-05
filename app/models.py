from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime, time
from typing import Optional, List
from decimal import Decimal
from enum import Enum


# Enums for better data consistency
class DayOfWeek(str, Enum):
    MONDAY = "lundi"
    TUESDAY = "mardi"
    WEDNESDAY = "mercredi"
    THURSDAY = "jeudi"
    FRIDAY = "vendredi"
    SATURDAY = "samedi"
    SUNDAY = "dimanche"


class CourseStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING_MODERATION = "pending_moderation"
    SUSPENDED = "suspended"


# Persistent models (stored in database)
class Teacher(SQLModel, table=True):
    __tablename__ = "teachers"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    email: str = Field(unique=True, max_length=255, regex=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    phone: Optional[str] = Field(default=None, max_length=20)
    ffhy_certification_number: Optional[str] = Field(default=None, max_length=50)
    bio: Optional[str] = Field(default=None, max_length=1000)
    website: Optional[str] = Field(default=None, max_length=255)
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    courses: List["Course"] = Relationship(back_populates="teacher")


class Location(SQLModel, table=True):
    __tablename__ = "locations"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=200)  # e.g., "Studio Zen", "Salle des fêtes"
    address_line1: str = Field(max_length=255)
    address_line2: Optional[str] = Field(default=None, max_length=255)
    postal_code: str = Field(max_length=10)
    city: str = Field(max_length=100)
    department: str = Field(default="Lorraine", max_length=100)
    country: str = Field(default="France", max_length=100)

    # Geolocation for proximity search
    latitude: Optional[Decimal] = Field(default=None, decimal_places=8)
    longitude: Optional[Decimal] = Field(default=None, decimal_places=8)

    # Additional location details
    accessibility_info: Optional[str] = Field(default=None, max_length=500)
    parking_info: Optional[str] = Field(default=None, max_length=500)
    public_transport_info: Optional[str] = Field(default=None, max_length=500)

    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    courses: List["Course"] = Relationship(back_populates="location")


class Course(SQLModel, table=True):
    __tablename__ = "courses"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=200)  # e.g., "Hatha Yoga débutant", "Vinyasa Flow"
    description: Optional[str] = Field(default=None, max_length=1000)
    yoga_style: Optional[str] = Field(default=None, max_length=100)  # e.g., "Hatha", "Vinyasa", "Yin"
    level: Optional[str] = Field(default=None, max_length=50)  # e.g., "Débutant", "Intermédiaire", "Avancé"
    max_participants: Optional[int] = Field(default=None, ge=1)
    price_per_session: Optional[Decimal] = Field(default=None, decimal_places=2)
    price_monthly: Optional[Decimal] = Field(default=None, decimal_places=2)
    price_annual: Optional[Decimal] = Field(default=None, decimal_places=2)

    # Foreign keys
    teacher_id: int = Field(foreign_key="teachers.id")
    location_id: int = Field(foreign_key="locations.id")

    # Course management
    status: CourseStatus = Field(default=CourseStatus.ACTIVE)
    is_featured: bool = Field(default=False)
    requires_booking: bool = Field(default=True)
    booking_info: Optional[str] = Field(default=None, max_length=500)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    teacher: Teacher = Relationship(back_populates="courses")
    location: Location = Relationship(back_populates="courses")
    schedules: List["Schedule"] = Relationship(back_populates="course")


class Schedule(SQLModel, table=True):
    __tablename__ = "schedules"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)

    # Foreign key
    course_id: int = Field(foreign_key="courses.id")

    # Time information
    day_of_week: DayOfWeek = Field()
    start_time: time = Field()
    end_time: time = Field()
    duration_minutes: int = Field(ge=15, le=300)  # 15 min to 5 hours

    # Validity period
    valid_from: datetime = Field(default_factory=datetime.utcnow)
    valid_until: Optional[datetime] = Field(default=None)

    # Schedule exceptions and notes
    exceptions: Optional[List[str]] = Field(default=[], sa_column=Column(JSON))  # Dates when class is cancelled
    notes: Optional[str] = Field(default=None, max_length=500)  # Special notes for this schedule

    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    course: Course = Relationship(back_populates="schedules")


# Additional models for future features
class TeacherQualification(SQLModel, table=True):
    __tablename__ = "teacher_qualifications"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    teacher_id: int = Field(foreign_key="teachers.id")
    qualification_name: str = Field(max_length=200)
    issuing_organization: str = Field(max_length=200)
    issue_date: Optional[datetime] = Field(default=None)
    expiry_date: Optional[datetime] = Field(default=None)
    certificate_number: Optional[str] = Field(default=None, max_length=100)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class UserRole(str, Enum):
    ADMIN = "admin"
    MODERATOR = "moderator"
    TEACHER = "teacher"
    STUDENT = "student"


class User(SQLModel, table=True):
    __tablename__ = "users"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, max_length=255, regex=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    password_hash: str = Field(max_length=255)
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    role: UserRole = Field(default=UserRole.STUDENT)
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)
    last_login: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


# Non-persistent schemas (for validation, forms, API requests/responses)
class TeacherCreate(SQLModel, table=False):
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    email: str = Field(max_length=255)
    phone: Optional[str] = Field(default=None, max_length=20)
    ffhy_certification_number: Optional[str] = Field(default=None, max_length=50)
    bio: Optional[str] = Field(default=None, max_length=1000)
    website: Optional[str] = Field(default=None, max_length=255)


class TeacherUpdate(SQLModel, table=False):
    first_name: Optional[str] = Field(default=None, max_length=100)
    last_name: Optional[str] = Field(default=None, max_length=100)
    email: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=20)
    ffhy_certification_number: Optional[str] = Field(default=None, max_length=50)
    bio: Optional[str] = Field(default=None, max_length=1000)
    website: Optional[str] = Field(default=None, max_length=255)
    is_active: Optional[bool] = Field(default=None)


class LocationCreate(SQLModel, table=False):
    name: str = Field(max_length=200)
    address_line1: str = Field(max_length=255)
    address_line2: Optional[str] = Field(default=None, max_length=255)
    postal_code: str = Field(max_length=10)
    city: str = Field(max_length=100)
    latitude: Optional[Decimal] = Field(default=None, decimal_places=8)
    longitude: Optional[Decimal] = Field(default=None, decimal_places=8)
    accessibility_info: Optional[str] = Field(default=None, max_length=500)
    parking_info: Optional[str] = Field(default=None, max_length=500)
    public_transport_info: Optional[str] = Field(default=None, max_length=500)


class LocationUpdate(SQLModel, table=False):
    name: Optional[str] = Field(default=None, max_length=200)
    address_line1: Optional[str] = Field(default=None, max_length=255)
    address_line2: Optional[str] = Field(default=None, max_length=255)
    postal_code: Optional[str] = Field(default=None, max_length=10)
    city: Optional[str] = Field(default=None, max_length=100)
    latitude: Optional[Decimal] = Field(default=None, decimal_places=8)
    longitude: Optional[Decimal] = Field(default=None, decimal_places=8)
    accessibility_info: Optional[str] = Field(default=None, max_length=500)
    parking_info: Optional[str] = Field(default=None, max_length=500)
    public_transport_info: Optional[str] = Field(default=None, max_length=500)
    is_active: Optional[bool] = Field(default=None)


class CourseCreate(SQLModel, table=False):
    title: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    yoga_style: Optional[str] = Field(default=None, max_length=100)
    level: Optional[str] = Field(default=None, max_length=50)
    max_participants: Optional[int] = Field(default=None, ge=1)
    price_per_session: Optional[Decimal] = Field(default=None, decimal_places=2)
    price_monthly: Optional[Decimal] = Field(default=None, decimal_places=2)
    price_annual: Optional[Decimal] = Field(default=None, decimal_places=2)
    teacher_id: int
    location_id: int
    requires_booking: bool = Field(default=True)
    booking_info: Optional[str] = Field(default=None, max_length=500)


class CourseUpdate(SQLModel, table=False):
    title: Optional[str] = Field(default=None, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    yoga_style: Optional[str] = Field(default=None, max_length=100)
    level: Optional[str] = Field(default=None, max_length=50)
    max_participants: Optional[int] = Field(default=None, ge=1)
    price_per_session: Optional[Decimal] = Field(default=None, decimal_places=2)
    price_monthly: Optional[Decimal] = Field(default=None, decimal_places=2)
    price_annual: Optional[Decimal] = Field(default=None, decimal_places=2)
    status: Optional[CourseStatus] = Field(default=None)
    is_featured: Optional[bool] = Field(default=None)
    requires_booking: Optional[bool] = Field(default=None)
    booking_info: Optional[str] = Field(default=None, max_length=500)


class ScheduleCreate(SQLModel, table=False):
    course_id: int
    day_of_week: DayOfWeek
    start_time: time
    end_time: time
    duration_minutes: int = Field(ge=15, le=300)
    valid_from: datetime = Field(default_factory=datetime.utcnow)
    valid_until: Optional[datetime] = Field(default=None)
    notes: Optional[str] = Field(default=None, max_length=500)


class ScheduleUpdate(SQLModel, table=False):
    day_of_week: Optional[DayOfWeek] = Field(default=None)
    start_time: Optional[time] = Field(default=None)
    end_time: Optional[time] = Field(default=None)
    duration_minutes: Optional[int] = Field(default=None, ge=15, le=300)
    valid_from: Optional[datetime] = Field(default=None)
    valid_until: Optional[datetime] = Field(default=None)
    notes: Optional[str] = Field(default=None, max_length=500)
    is_active: Optional[bool] = Field(default=None)


# Search and filter schemas
class CourseSearchFilters(SQLModel, table=False):
    teacher_name: Optional[str] = Field(default=None, max_length=200)
    city: Optional[str] = Field(default=None, max_length=100)
    postal_code: Optional[str] = Field(default=None, max_length=10)
    latitude: Optional[Decimal] = Field(default=None, decimal_places=8)
    longitude: Optional[Decimal] = Field(default=None, decimal_places=8)
    radius_km: Optional[int] = Field(default=None, ge=1, le=100)
    day_of_week: Optional[DayOfWeek] = Field(default=None)
    start_time_after: Optional[time] = Field(default=None)
    start_time_before: Optional[time] = Field(default=None)
    min_duration_minutes: Optional[int] = Field(default=None, ge=15)
    max_duration_minutes: Optional[int] = Field(default=None, le=300)
    yoga_style: Optional[str] = Field(default=None, max_length=100)
    level: Optional[str] = Field(default=None, max_length=50)
    max_price_per_session: Optional[Decimal] = Field(default=None, decimal_places=2)
    is_featured: Optional[bool] = Field(default=None)


class TeacherPublic(SQLModel, table=False):
    id: int
    first_name: str
    last_name: str
    bio: Optional[str]
    website: Optional[str]
    is_verified: bool


class LocationPublic(SQLModel, table=False):
    id: int
    name: str
    address_line1: str
    address_line2: Optional[str]
    postal_code: str
    city: str
    latitude: Optional[Decimal]
    longitude: Optional[Decimal]
    accessibility_info: Optional[str]
    parking_info: Optional[str]
    public_transport_info: Optional[str]


class SchedulePublic(SQLModel, table=False):
    id: int
    day_of_week: DayOfWeek
    start_time: time
    end_time: time
    duration_minutes: int
    notes: Optional[str]


class CoursePublic(SQLModel, table=False):
    id: int
    title: str
    description: Optional[str]
    yoga_style: Optional[str]
    level: Optional[str]
    max_participants: Optional[int]
    price_per_session: Optional[Decimal]
    price_monthly: Optional[Decimal]
    price_annual: Optional[Decimal]
    is_featured: bool
    requires_booking: bool
    booking_info: Optional[str]
    teacher: TeacherPublic
    location: LocationPublic
    schedules: List[SchedulePublic]
