-- Database Enhancements: High-Priority Improvements
-- Based on technical report recommendations

-- Data Integrity Enhancements: Add NOT NULL constraints to critical fields
-- Note: Primary key fields are already NOT NULL by definition

-- For tiplocs table: ensure tiploc_code and transaction_type are not null (already are)
-- Add constraint for description if required
-- ALTER TABLE tiplocs ADD CONSTRAINT tiplocs_description_not_null CHECK (description IS NOT NULL);

-- For train table: CIF_train_uid is part of composite PK, so already NOT NULL
-- Add constraint for atoc_code if required
-- ALTER TABLE train ADD CONSTRAINT train_atoc_code_not_null CHECK (atoc_code IS NOT NULL);

-- For schedule table: CIF_train_uid is FK, so already NOT NULL
-- Add constraint for tiploc_code if required
-- ALTER TABLE schedule ADD CONSTRAINT schedule_tiploc_code_not_null CHECK (tiploc_code IS NOT NULL);

-- Index Optimization: Add indexes for common query patterns

-- Additional indexes for tiplocs
CREATE INDEX IF NOT EXISTS idx_tiplocs_description ON tiplocs(description);
CREATE INDEX IF NOT EXISTS idx_tiplocs_tps_description ON tiplocs(tps_description);

-- Additional indexes for train
CREATE INDEX IF NOT EXISTS idx_train_schedule_start_date ON train(schedule_start_date);
CREATE INDEX IF NOT EXISTS idx_train_schedule_end_date ON train(schedule_end_date);
CREATE INDEX IF NOT EXISTS idx_train_status ON train(train_status);

-- Additional indexes for schedule
CREATE INDEX IF NOT EXISTS idx_schedule_departure ON schedule(departure);
CREATE INDEX IF NOT EXISTS idx_schedule_arrival ON schedule(arrival);
CREATE INDEX IF NOT EXISTS idx_schedule_cif_uid_departure ON schedule(CIF_train_uid, departure);
CREATE INDEX IF NOT EXISTS idx_schedule_tiploc_departure ON schedule(tiploc_code, departure);

-- Medium-Priority Enhancements: CHECK Constraints for Data Validation

-- Add validation for latitude/longitude if added to schema (currently not present)
-- ALTER TABLE tiplocs ADD CONSTRAINT tiplocs_lat_range CHECK (latitude BETWEEN -90 AND 90);
-- ALTER TABLE tiplocs ADD CONSTRAINT tiplocs_lon_range CHECK (longitude BETWEEN -180 AND 180);

-- Add validation for schedule times (if departure/arrival are datetime)
-- ALTER TABLE schedule ADD CONSTRAINT schedule_times_valid CHECK (departure <= arrival OR arrival IS NULL);

-- Database Views for Complex Queries

CREATE VIEW IF NOT EXISTS train_schedule_view AS
SELECT
    t.CIF_train_uid,
    t.CIF_headcode,
    t.train_status,
    s.departure,
    s.arrival,
    tl.tiploc_code,
    tl.description as location_name,
    tl.crs_code
FROM train t
JOIN schedule s ON t.CIF_train_uid = s.CIF_train_uid
JOIN tiplocs tl ON s.tiploc_code = tl.tiploc_code;

CREATE VIEW IF NOT EXISTS toc_summary_view AS
SELECT
    toc.toc_id,
    toc.description,
    COUNT(DISTINCT t.CIF_train_uid) as total_trains,
    COUNT(s.id) as total_schedules
FROM tocs toc
LEFT JOIN tiplocs tl ON toc.toc_id = tl.tiploc_code  -- Assuming toc_id relates to tiploc, adjust if needed
LEFT JOIN schedule s ON tl.tiploc_code = s.tiploc_code
LEFT JOIN train t ON s.CIF_train_uid = t.CIF_train_uid
GROUP BY toc.toc_id, toc.description;

-- Low-Priority Enhancements: Triggers for Audit Logging

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_name TEXT NOT NULL,
    operation TEXT NOT NULL,
    record_id INTEGER,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    old_values TEXT,
    new_values TEXT
);

-- Example trigger for tiplocs table
CREATE TRIGGER IF NOT EXISTS audit_tiplocs_update
AFTER UPDATE ON tiplocs
BEGIN
    INSERT INTO audit_log (table_name, operation, record_id, old_values, new_values)
    VALUES ('tiplocs', 'UPDATE', NEW.rowid,
            json_object('tiploc_code', OLD.tiploc_code, 'description', OLD.description),
            json_object('tiploc_code', NEW.tiploc_code, 'description', NEW.description));
END;

-- Trigger for inserts
CREATE TRIGGER IF NOT EXISTS audit_tiplocs_insert
AFTER INSERT ON tiplocs
BEGIN
    INSERT INTO audit_log (table_name, operation, record_id, old_values, new_values)
    VALUES ('tiplocs', 'INSERT', NEW.rowid,
            NULL,
            json_object('tiploc_code', NEW.tiploc_code, 'description', NEW.description));
END;

-- Trigger for deletes
CREATE TRIGGER IF NOT EXISTS audit_tiplocs_delete
AFTER DELETE ON tiplocs
BEGIN
    INSERT INTO audit_log (table_name, operation, record_id, old_values, new_values)
    VALUES ('tiplocs', 'DELETE', OLD.rowid,
            json_object('tiploc_code', OLD.tiploc_code, 'description', OLD.description),
            NULL);
END;