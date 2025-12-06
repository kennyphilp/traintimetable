CREATE TABLE IF NOT EXISTS tocs (
    toc_id TEXT PRIMARY KEY,
    description TEXT NOT NULL,
    value REAL
); 
CREATE INDEX IF NOT EXISTS idx_tocs ON tocs(toc_id);


CREATE TABLE IF NOT EXISTS tiplocs (
  tiploc_code     TEXT PRIMARY KEY,
  transaction_type TEXT NOT NULL,
  nalco           TEXT,
  stanox          TEXT,
  crs_code        TEXT,
  description     TEXT,
  tps_description TEXT,
  latitude        REAL,
  longitude       REAL
);
CREATE INDEX IF NOT EXISTS idx_tiplocs_crs_code ON tiplocs(crs_code);
CREATE INDEX IF NOT EXISTS idx_tiplocs_stanox   ON tiplocs(stanox);


CREATE TABLE IF NOT EXISTS train (
    CIF_train_uid VARCHAR(10) ,
    CIF_bank_holiday_running VARCHAR(10),
    CIF_stp_indicator CHAR(1),
    applicable_timetable CHAR(1),
    atoc_code CHAR(2),
    schedule_days_runs CHAR(7),
    schedule_end_date DATE,
    schedule_start_date DATE,
    train_status CHAR(1),
    transaction_type VARCHAR(20),
    signalling_id TEXT,
    CIF_train_category VARCHAR(2),
    CIF_headcode VARCHAR(4),
    CIF_course_indicator INTEGER,
    CIF_train_service_code VARCHAR(8),
    CIF_business_sector VARCHAR(2),
    CIF_power_type VARCHAR(3),
    CIF_timing_load TEXT,
    CIF_speed VARCHAR(3),
    CIF_operating_characteristics TEXT,
    CIF_train_class CHAR(1),
    CIF_sleepers TEXT,
    CIF_reservations CHAR(1),
    CIF_connection_indicator TEXT,
    CIF_catering_code TEXT,
    CIF_service_branding TEXT,
    PRIMARY KEY (CIF_train_uid, schedule_start_date, schedule_end_date),
    FOREIGN KEY (atoc_code) REFERENCES tocs(toc_id)
);
CREATE INDEX IF NOT EXISTS CIF_train_uid_idx ON train(CIF_train_uid);
CREATE INDEX IF NOT EXISTS idx_atoc_code ON train(atoc_code);

CREATE TABLE schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    CIF_train_uid VARCHAR(10),
    schedule_start_date DATE,
    schedule_end_date DATE,
    location_type TEXT,
    record_identity TEXT,
    tiploc_code TEXT,
    tiploc_instance TEXT,
    arrival TEXT,
    public_arrival TEXT,
    departure TEXT,
    public_departure TEXT,
    pass TEXT,
    platform TEXT,
    line TEXT,
    path TEXT,
    engineering_allowance TEXT,
    pathing_allowance TEXT,
    performance_allowance TEXT,
    FOREIGN KEY (CIF_train_uid, schedule_start_date, schedule_end_date) REFERENCES train(CIF_train_uid, schedule_start_date, schedule_end_date),
    FOREIGN KEY (tiploc_code) REFERENCES tiplocs(tiploc_code)
);
CREATE INDEX IF NOT EXISTS idx_schedule_train_uid ON schedule(CIF_train_uid);
CREATE INDEX IF NOT EXISTS idx_schedule_tiploc_code ON schedule(tiploc_code);