from enum import Enum


class AccountStatusEnum(str, Enum):
    ACTIVE = "active"
    DEACTIVATED = "deactivated"


class GenderEnum(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class RoleNameEnum(str, Enum):
    ADMIN = "admin"
    INSTRUCTOR = "instructor"
    STUDENT = "student"

class SignupRoleEnum(str, Enum):
    STUDENT = "student"
    INSTRUCTOR = "instructor"

class CategoryStatusEnum(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class SubCategoryStatusEnum(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class CourseLevelEnum(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class CourseStatusEnum(str, Enum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    PUBLISHED = "published"
    CHANGES_REQUESTED = "changes_requested"
    REJECTED = "rejected"
    PENDING_UPDATE = "pending_update"


class EnrollmentStatusEnum(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"


class LessonProgressStatusEnum(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class ReviewStatusEnum(str, Enum):
    VISIBLE = "visible"
    HIDDEN = "hidden"
    REPORTED = "reported"


class QuizStatusEnum(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"


class QuizResultStatusEnum(str, Enum):
    PASSED = "passed"
    FAILED = "failed"


class PaymentStatusEnum(str, Enum):
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"


class NotificationTypeEnum(str, Enum):
    SYSTEM = "system"
    COURSE = "course"
    PAYMENT = "payment"
    QUIZ = "quiz"


class DocumentProcessingStatusEnum(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"