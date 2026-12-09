-- Manual migration: index on daily_usages.date.
--
-- The retention cleanup (DELETE FROM daily_usages WHERE date < cutoff) has no
-- usable index otherwise (the unique index is on (user_id, date)).
-- Fresh databases get it from AUTO_CREATE_TABLES; run this by hand on
-- existing ones. Safe to run multiple times.

CREATE INDEX IF NOT EXISTS ix_daily_usages_date ON daily_usages (date);
