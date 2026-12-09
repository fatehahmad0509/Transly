"""
Usage repository.

Encapsulates all direct database access for the `DailyUsage` model,
including the retention cleanup query.
"""

import uuid
from datetime import date, timedelta

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.plans import DAILY_USAGE_RETENTION_DAYS
from app.models.daily_usage import DailyUsage


class UsageRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_today_usage(
        self, user_id: uuid.UUID, today: date, for_update: bool = False
    ) -> DailyUsage | None:
        stmt = select(DailyUsage).where(
            DailyUsage.user_id == user_id, DailyUsage.date == today
        )
        if for_update:
            stmt = stmt.with_for_update()
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_usage(self, user_id: uuid.UUID, today: date) -> DailyUsage:
        # Concurrent first requests of the day would both see "no row" and
        # the second INSERT would violate the unique constraint (HTTP 500).
        # ON CONFLICT DO NOTHING + re-select (with row lock) makes it safe.
        await self._session.execute(
            pg_insert(DailyUsage)
            .values(id=uuid.uuid4(), user_id=user_id, date=today, usage_count=0)
            .on_conflict_do_nothing(constraint="uq_daily_usages_user_id_date")
        )
        usage = await self.get_today_usage(user_id, today, for_update=True)
        assert usage is not None
        return usage

    async def increment_usage(self, usage: DailyUsage) -> DailyUsage:
        usage.usage_count += 1
        await self._session.flush()
        await self._session.refresh(usage)
        return usage

    async def decrement_usage(self, usage: DailyUsage) -> None:
        usage.usage_count = max(usage.usage_count - 1, 0)
        await self._session.flush()

    async def commit(self) -> None:
        await self._session.commit()

    async def delete_older_than(self, cutoff_date: date) -> None:
        await self._session.execute(delete(DailyUsage).where(DailyUsage.date < cutoff_date))

    @staticmethod
    def retention_cutoff(today: date) -> date:
        return today - timedelta(days=DAILY_USAGE_RETENTION_DAYS)
