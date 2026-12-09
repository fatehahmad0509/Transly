"""
Plan-related constants.

There is no payment system - plan changes are applied manually in the
database by an operator.
"""

from app.models.user import PlanEnum

# Maximum translations allowed per calendar day, per plan.
# `None` means unlimited.
PLAN_DAILY_LIMITS: dict[PlanEnum, int | None] = {
    PlanEnum.FREE: 5,
    PlanEnum.PLUS: 25,
    PlanEnum.DEVELOPER: None,
}

# Daily usage rows older than this many days are purged whenever a usage
# record is created or updated (see services.usage_service).
DAILY_USAGE_RETENTION_DAYS = 10
