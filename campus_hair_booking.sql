-- =============================================================
-- CAMPUS HAIR BOOKING APP — MySQL Database Schema
-- Project: Campus Hairdresser Booking Platform
-- Normal Form: 3NF
-- =============================================================

CREATE DATABASE IF NOT EXISTS campus_hair_booking
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE campus_hair_booking;

-- =============================================================
-- TABLE 1: USER
-- Central identity table for all system actors.
-- =============================================================
CREATE TABLE USER (
    user_id       INT            UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100)   NOT NULL,
    email         VARCHAR(150)   NOT NULL UNIQUE,
    phone         VARCHAR(20)    NOT NULL,
    password_hash VARCHAR(255)   NOT NULL,
    created_at    DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =============================================================
-- TABLE 2: STUDENT
-- Subtype of USER. Students book appointments.
-- =============================================================
CREATE TABLE STUDENT (
    student_id  INT          UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id     INT          UNSIGNED NOT NULL UNIQUE,
    department  VARCHAR(100) NOT NULL,
    level       SMALLINT     UNSIGNED NOT NULL,   -- e.g. 100, 200, 300, 400, 500
    CONSTRAINT fk_student_user
        FOREIGN KEY (user_id) REFERENCES USER(user_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- =============================================================
-- TABLE 3: PROVIDER
-- Subtype of USER. Campus hairdressers / barbers who offer services.
-- =============================================================
CREATE TABLE PROVIDER (
    provider_id INT            UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id     INT            UNSIGNED NOT NULL UNIQUE,
    shop_name   VARCHAR(150)   NOT NULL,
    location    VARCHAR(255)   NOT NULL,
    reg_status  ENUM('registered','pending','unregistered') NOT NULL DEFAULT 'pending',
    yrs_campus  DECIMAL(4,1)   NOT NULL DEFAULT 0.0,
    CONSTRAINT fk_provider_user
        FOREIGN KEY (user_id) REFERENCES USER(user_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- =============================================================
-- TABLE 4: ADMIN_OFFICER
-- Subtype of USER. Campus administrators who manage the platform.
-- =============================================================
CREATE TABLE ADMIN_OFFICER (
    admin_id  INT          UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id   INT          UNSIGNED NOT NULL UNIQUE,
    staff_id  VARCHAR(50)  NOT NULL UNIQUE,
    dept      VARCHAR(100) NOT NULL,
    CONSTRAINT fk_admin_user
        FOREIGN KEY (user_id) REFERENCES USER(user_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- =============================================================
-- TABLE 5: SERVICE
-- Services offered by each provider (e.g. braiding, barbing).
-- =============================================================
CREATE TABLE SERVICE (
    service_id  INT            UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    provider_id INT            UNSIGNED NOT NULL,
    name        VARCHAR(100)   NOT NULL,
    price       DECIMAL(10,2)  NOT NULL,
    CONSTRAINT fk_service_provider
        FOREIGN KEY (provider_id) REFERENCES PROVIDER(provider_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- =============================================================
-- TABLE 6: AVAILABILITY
-- Weekly recurring time slots for each provider.
-- =============================================================
CREATE TABLE AVAILABILITY (
    slot_id     INT      UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    provider_id INT      UNSIGNED NOT NULL,
    day_of_week ENUM('Monday','Tuesday','Wednesday','Thursday',
                     'Friday','Saturday','Sunday') NOT NULL,
    start_time  TIME     NOT NULL,
    end_time    TIME     NOT NULL,
    is_blocked  TINYINT(1) NOT NULL DEFAULT 0,  -- 1 = blocked / unavailable
    CONSTRAINT fk_availability_provider
        FOREIGN KEY (provider_id) REFERENCES PROVIDER(provider_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_slot_times CHECK (end_time > start_time)
);

-- =============================================================
-- TABLE 7: APPOINTMENT
-- A booking linking student, provider, service, and time slot.
-- =============================================================
CREATE TABLE APPOINTMENT (
    appointment_id INT      UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    student_id     INT      UNSIGNED NOT NULL,
    provider_id    INT      UNSIGNED NOT NULL,
    service_id     INT      UNSIGNED NOT NULL,
    slot_id        INT      UNSIGNED NOT NULL,
    status         ENUM('pending','confirmed','completed','cancelled','no_show')
                            NOT NULL DEFAULT 'pending',
    scheduled_at   DATETIME NOT NULL,
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_appt_student
        FOREIGN KEY (student_id)  REFERENCES STUDENT(student_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_appt_provider
        FOREIGN KEY (provider_id) REFERENCES PROVIDER(provider_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_appt_service
        FOREIGN KEY (service_id)  REFERENCES SERVICE(service_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_appt_slot
        FOREIGN KEY (slot_id)     REFERENCES AVAILABILITY(slot_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

-- =============================================================
-- TABLE 8: PAYMENT
-- Payment record for each appointment.
-- =============================================================
CREATE TABLE PAYMENT (
    payment_id     INT           UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    appointment_id INT           UNSIGNED NOT NULL UNIQUE,
    amount         DECIMAL(10,2) NOT NULL,
    method         ENUM('cash','in_app','transfer') NOT NULL,
    status         ENUM('pending','paid','refunded','failed') NOT NULL DEFAULT 'pending',
    paid_at        DATETIME      NULL,
    CONSTRAINT fk_payment_appointment
        FOREIGN KEY (appointment_id) REFERENCES APPOINTMENT(appointment_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- =============================================================
-- TABLE 9: REVIEW
-- Rating and comment left by a student after an appointment.
-- =============================================================
CREATE TABLE REVIEW (
    review_id      INT      UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    appointment_id INT      UNSIGNED NOT NULL UNIQUE,
    student_id     INT      UNSIGNED NOT NULL,
    provider_id    INT      UNSIGNED NOT NULL,
    rating         TINYINT  UNSIGNED NOT NULL,
    comment        TEXT     NULL,
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_review_appointment
        FOREIGN KEY (appointment_id) REFERENCES APPOINTMENT(appointment_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_review_student
        FOREIGN KEY (student_id)     REFERENCES STUDENT(student_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_review_provider
        FOREIGN KEY (provider_id)    REFERENCES PROVIDER(provider_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_rating CHECK (rating BETWEEN 1 AND 5)
);

-- =============================================================
-- TABLE 10: NOTIFICATION
-- System-generated alerts sent to students.
-- =============================================================
CREATE TABLE NOTIFICATION (
    notification_id INT      UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    student_id      INT      UNSIGNED NOT NULL,
    appointment_id  INT      UNSIGNED NOT NULL,
    type            ENUM('confirmation','cancellation','reminder',
                         'rescheduled','delay') NOT NULL,
    message         TEXT     NOT NULL,
    is_read         TINYINT(1) NOT NULL DEFAULT 0,
    sent_at         DATETIME   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_notif_student
        FOREIGN KEY (student_id)     REFERENCES STUDENT(student_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_notif_appointment
        FOREIGN KEY (appointment_id) REFERENCES APPOINTMENT(appointment_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- =============================================================
-- INDEXES (Performance)
-- =============================================================
CREATE INDEX idx_service_provider     ON SERVICE(provider_id);
CREATE INDEX idx_avail_provider_day   ON AVAILABILITY(provider_id, day_of_week);
CREATE INDEX idx_appt_student         ON APPOINTMENT(student_id);
CREATE INDEX idx_appt_provider        ON APPOINTMENT(provider_id);
CREATE INDEX idx_appt_scheduled       ON APPOINTMENT(scheduled_at);
CREATE INDEX idx_appt_status          ON APPOINTMENT(status);
CREATE INDEX idx_review_provider      ON REVIEW(provider_id);
CREATE INDEX idx_notif_student_read   ON NOTIFICATION(student_id, is_read);

-- =============================================================
-- SAMPLE DATA — for development and testing
-- =============================================================

-- Users
INSERT INTO USER (name, email, phone, password_hash) VALUES
('Aunty Yinka',      'yinka@campus.edu',   '08037272589', SHA2('pass123', 256)),
('Temiloluwa Oni',   'temi@campus.edu',    '08011111111', SHA2('pass456', 256)),
('Abisola Adeko',    'abisola@campus.edu', '08022222222', SHA2('pass789', 256)),
('Admin Officer',    'admin@campus.edu',   '08099999999', SHA2('adminpass', 256));

-- Subtype records
INSERT INTO PROVIDER (user_id, shop_name, location, reg_status, yrs_campus)
VALUES (1, 'Yinka Hair Studio', 'Campus Block C, Female Hostel Junction', 'registered', 1.5);

INSERT INTO STUDENT (user_id, department, level) VALUES
(2, 'Management Information Systems', 200),
(3, 'Business Administration', 400);

INSERT INTO ADMIN_OFFICER (user_id, staff_id, dept) VALUES
(4, 'STF-001', 'Student Affairs');

-- Services
INSERT INTO SERVICE (provider_id, name, price) VALUES
(1, 'Braiding',       3500.00),
(1, 'Hair Washing',   1500.00),
(1, 'Relaxer',        2500.00),
(1, 'Weave-on',       5000.00),
(1, 'Natural Styles', 2000.00);

-- Availability (Mon–Sun, 8 AM – 8 PM)
INSERT INTO AVAILABILITY (provider_id, day_of_week, start_time, end_time, is_blocked) VALUES
(1, 'Monday',    '08:00:00', '20:00:00', 0),
(1, 'Tuesday',   '08:00:00', '20:00:00', 0),
(1, 'Wednesday', '08:00:00', '20:00:00', 0),
(1, 'Thursday',  '08:00:00', '20:00:00', 0),
(1, 'Friday',    '08:00:00', '20:00:00', 0),
(1, 'Saturday',  '08:00:00', '20:00:00', 0),
(1, 'Sunday',    '08:00:00', '20:00:00', 0);

-- Appointment
INSERT INTO APPOINTMENT (student_id, provider_id, service_id, slot_id, status, scheduled_at) VALUES
(1, 1, 1, 1, 'confirmed', '2025-06-20 10:00:00');

-- Payment
INSERT INTO PAYMENT (appointment_id, amount, method, status, paid_at) VALUES
(1, 3500.00, 'in_app', 'paid', '2025-06-20 10:05:00');

-- Review
INSERT INTO REVIEW (appointment_id, student_id, provider_id, rating, comment) VALUES
(1, 1, 1, 5, 'Excellent braiding! Very neat and quick.');

-- Notification
INSERT INTO NOTIFICATION (student_id, appointment_id, type, message) VALUES
(1, 1, 'confirmation', 'Your appointment with Yinka Hair Studio on June 20 at 10:00 AM is confirmed.');

-- =============================================================
-- USEFUL QUERIES
-- =============================================================

-- 1. View all available (unblocked) slots for a provider on a given day
SELECT slot_id, start_time, end_time
FROM AVAILABILITY
WHERE provider_id = 1
  AND day_of_week = 'Monday'
  AND is_blocked = 0;

-- 2. View upcoming appointments for a student
SELECT a.appointment_id, u.name AS provider_name, s.name AS service,
       a.scheduled_at, a.status
FROM APPOINTMENT a
JOIN PROVIDER  p ON a.provider_id = p.provider_id
JOIN USER      u ON p.user_id     = u.user_id
JOIN SERVICE   s ON a.service_id  = s.service_id
WHERE a.student_id = 1
  AND a.scheduled_at >= NOW()
ORDER BY a.scheduled_at ASC;

-- 3. Average rating per provider
SELECT p.provider_id, u.name, p.shop_name,
       ROUND(AVG(r.rating), 2) AS avg_rating,
       COUNT(r.review_id)      AS total_reviews
FROM REVIEW    r
JOIN PROVIDER  p ON r.provider_id = p.provider_id
JOIN USER      u ON p.user_id     = u.user_id
GROUP BY p.provider_id, u.name, p.shop_name
ORDER BY avg_rating DESC;

-- 4. Unread notifications for a student
SELECT notification_id, type, message, sent_at
FROM NOTIFICATION
WHERE student_id = 1
  AND is_read = 0
ORDER BY sent_at DESC;

-- 5. Pending payments
SELECT py.payment_id, u.name AS student_name, sv.name AS service,
       py.amount, py.method
FROM PAYMENT     py
JOIN APPOINTMENT a  ON py.appointment_id = a.appointment_id
JOIN STUDENT     st ON a.student_id      = st.student_id
JOIN USER        u  ON st.user_id        = u.user_id
JOIN SERVICE     sv ON a.service_id      = sv.service_id
WHERE py.status = 'pending';
