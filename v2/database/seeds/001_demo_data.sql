-- VoltLedger V2 R4 canonical academic fixture. All identities are fictional.
-- Run on an empty approved V2 schema with both R3 migrations and stop-on-error enabled.
-- Fixture owner path: one DML transaction, deterministic IDs, and explicit UTC timestamps.
SELECT IF(
    REGEXP_LIKE(DATABASE(), '^voltledger_v2(_(test|replay))?$', 'c')
    AND SUBSTRING_INDEX(CURRENT_USER(), '@', 1) <> 'root'
    AND @@SESSION.foreign_key_checks = 1 AND @@SESSION.unique_checks = 1
    AND (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE()) = 7,
    'R4_TARGET_OK', JSON_EXTRACT('R4 target or integrity settings rejected', '$')
) AS seed_target;
SET SESSION sql_mode = 'STRICT_TRANS_TABLES,ONLY_FULL_GROUP_BY,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';
SET SESSION time_zone = '+00:00';
SET @vl_r4_lock = CONCAT('voltledger.tariff.', LEFT(SHA2(DATABASE(), 256), 46));
SELECT IF(GET_LOCK(@vl_r4_lock, 8) = 1, 'R4_LOCK_OK',
          JSON_EXTRACT('R4 fixture lock is busy', '$')) AS seed_lock;
START TRANSACTION;
SELECT IF(
    NOT EXISTS (SELECT 1 FROM consumer) AND NOT EXISTS (SELECT 1 FROM meter)
    AND NOT EXISTS (SELECT 1 FROM meter_reading) AND NOT EXISTS (SELECT 1 FROM tariff)
    AND NOT EXISTS (SELECT 1 FROM bill) AND NOT EXISTS (SELECT 1 FROM payment)
    AND NOT EXISTS (SELECT 1 FROM complaint),
    'R4_EMPTY_OK', JSON_EXTRACT('R4 fixture requires empty tables', '$')
) AS seed_emptiness;

INSERT INTO consumer (consumer_id, consumer_ref, full_name, contact_phone, contact_email, postal_address, status) VALUES
    (1, 'VL-R4-C001', 'Asha Varen', 'DEMO-PHONE-001', 'consumer01@voltledger.example.invalid', 'Sample Block A, Fictional Service Ward 01, Bengaluru', 'ACTIVE'),
    (2, 'VL-R4-C002', 'Mira Talek', 'DEMO-PHONE-002', 'consumer02@voltledger.example.invalid', 'Sample Block B, Fictional Service Ward 02, Bengaluru', 'ACTIVE'),
    (3, 'VL-R4-C003', 'Nikhil Anveth', 'DEMO-PHONE-003', 'consumer03@voltledger.example.invalid', 'Sample Block C, Fictional Service Ward 03, Bengaluru', 'ACTIVE'),
    (4, 'VL-R4-C004', 'Indu Senavir', 'DEMO-PHONE-004', 'consumer04@voltledger.example.invalid', 'Sample Block D, Fictional Service Ward 04, Bengaluru', 'ACTIVE'),
    (5, 'VL-R4-C005', 'Arun Nivale', 'DEMO-PHONE-005', 'consumer05@voltledger.example.invalid', 'Sample Block E, Fictional Service Ward 05, Bengaluru', 'ACTIVE'),
    (6, 'VL-R4-C006', 'Leela Oravin', 'DEMO-PHONE-006', 'consumer06@voltledger.example.invalid', 'Sample Block F, Fictional Service Ward 06, Bengaluru', 'ACTIVE'),
    (7, 'VL-R4-C007', 'Ravi Mahrel', 'DEMO-PHONE-007', 'consumer07@voltledger.example.invalid', 'Sample Block A, Fictional Service Ward 07, Bengaluru', 'ACTIVE'),
    (8, 'VL-R4-C008', 'Farah Venari', 'DEMO-PHONE-008', 'consumer08@voltledger.example.invalid', 'Sample Block B, Fictional Service Ward 08, Bengaluru', 'ACTIVE'),
    (9, 'VL-R4-C009', 'Devika Rahven', 'DEMO-PHONE-009', 'consumer09@voltledger.example.invalid', 'Sample Block C, Fictional Service Ward 09, Bengaluru', 'ACTIVE'),
    (10, 'VL-R4-C010', 'Sanjay Elorin', 'DEMO-PHONE-010', 'consumer10@voltledger.example.invalid', 'Sample Block D, Fictional Service Ward 10, Bengaluru', 'ACTIVE'),
    (11, 'VL-R4-C011', 'Nila Varnek', 'DEMO-PHONE-011', 'consumer11@voltledger.example.invalid', 'Sample Block E, Fictional Service Ward 11, Bengaluru', 'ACTIVE'),
    (12, 'VL-R4-C012', 'Kiran Tevani', 'DEMO-PHONE-012', 'consumer12@voltledger.example.invalid', 'Sample Block F, Fictional Service Ward 12, Bengaluru', 'ACTIVE'),
    (13, 'VL-R4-C013', 'Isha Kelvan', 'DEMO-PHONE-013', 'consumer13@voltledger.example.invalid', 'Sample Block A, Fictional Service Ward 13, Bengaluru', 'ACTIVE'),
    (14, 'VL-R4-C014', 'Aman Iveril', 'DEMO-PHONE-014', 'consumer14@voltledger.example.invalid', 'Sample Block B, Fictional Service Ward 14, Bengaluru', 'ACTIVE'),
    (15, 'VL-R4-C015', 'Cedar Sample Workshop', 'DEMO-PHONE-015', 'consumer15@voltledger.example.invalid', 'Sample Block C, Fictional Service Ward 15, Bengaluru', 'ACTIVE'),
    (16, 'VL-R4-C016', 'Blue Kite Sample Library', 'DEMO-PHONE-016', 'consumer16@voltledger.example.invalid', 'Sample Block D, Fictional Service Ward 16, Bengaluru', 'ACTIVE'),
    (17, 'VL-R4-C017', 'Orchid Sample Tailoring', 'DEMO-PHONE-017', 'consumer17@voltledger.example.invalid', 'Sample Block E, Fictional Service Ward 17, Bengaluru', 'ACTIVE'),
    (18, 'VL-R4-C018', 'Horizon Sample Reading Room', 'DEMO-PHONE-018', 'consumer18@voltledger.example.invalid', 'Sample Block F, Fictional Service Ward 18, Bengaluru', 'INACTIVE');

INSERT INTO meter (meter_id, consumer_id, meter_number, installed_on, status) VALUES
    (1, 1, 'VL-R4-M001', '2026-08-06', 'ACTIVE'),
    (2, 2, 'VL-R4-M002', '2026-08-07', 'ACTIVE'),
    (3, 3, 'VL-R4-M003', '2026-08-08', 'ACTIVE'),
    (4, 4, 'VL-R4-M004', '2026-08-09', 'ACTIVE'),
    (5, 5, 'VL-R4-M005', '2026-08-10', 'ACTIVE'),
    (6, 6, 'VL-R4-M006', '2026-08-11', 'ACTIVE'),
    (7, 7, 'VL-R4-M007', '2026-08-12', 'ACTIVE'),
    (8, 8, 'VL-R4-M008', '2026-08-13', 'ACTIVE'),
    (9, 9, 'VL-R4-M009', '2026-08-14', 'ACTIVE'),
    (10, 10, 'VL-R4-M010', '2026-08-15', 'ACTIVE'),
    (11, 11, 'VL-R4-M011', '2026-08-16', 'ACTIVE'),
    (12, 12, 'VL-R4-M012', '2026-08-17', 'ACTIVE'),
    (13, 13, 'VL-R4-M013', '2026-08-18', 'ACTIVE'),
    (14, 14, 'VL-R4-M014', '2026-08-19', 'ACTIVE'),
    (15, 15, 'VL-R4-M015', '2026-08-20', 'ACTIVE'),
    (16, 16, 'VL-R4-M016', '2026-08-21', 'ACTIVE'),
    (17, 17, 'VL-R4-M017', '2026-08-22', 'ACTIVE'),
    (18, 1, 'VL-R4-M018', '2026-08-23', 'ACTIVE'),
    (19, 3, 'VL-R4-M019', '2026-08-24', 'ACTIVE'),
    (20, 4, 'VL-R4-M020', '2026-08-25', 'ACTIVE'),
    (21, 7, 'VL-R4-M021', '2026-08-26', 'ACTIVE'),
    (22, 9, 'VL-R4-M022', '2026-08-27', 'ACTIVE'),
    (23, 12, 'VL-R4-M023', '2026-08-05', 'ACTIVE'),
    (24, 15, 'VL-R4-M024', '2026-08-06', 'RETIRED');

INSERT INTO meter_reading (meter_id, reading_month, cumulative_kwh, recorded_at) VALUES
    (1, '2026-09-01', 987.501, '2026-09-01 03:31:00.000000'),
    (1, '2026-10-01', 987.501, '2026-10-01 03:31:00.000000'),
    (1, '2026-11-01', 1170.626, '2026-11-01 03:31:00.000000'),
    (1, '2026-12-01', 1445.876, '2026-12-01 03:31:00.000000'),
    (2, '2026-09-01', 1125.002, '2026-09-01 04:32:00.000000'),
    (2, '2026-10-01', 1175.002, '2026-10-01 04:32:00.000000'),
    (2, '2026-11-01', 1247.052, '2026-11-01 04:32:00.000000'),
    (2, '2026-12-01', 1332.367, '2026-12-01 04:32:00.000000'),
    (3, '2026-09-01', 1262.503, '2026-09-01 05:33:00.000000'),
    (3, '2026-10-01', 1362.503, '2026-10-01 05:33:00.000000'),
    (3, '2026-11-01', 1515.503, '2026-11-01 05:33:00.000000'),
    (3, '2026-12-01', 1766.253, '2026-12-01 05:33:00.000000'),
    (4, '2026-09-01', 1400.004, '2026-09-01 02:34:00.000000'),
    (4, '2026-10-01', 1550.004, '2026-10-01 02:34:00.000000'),
    (4, '2026-11-01', 1782.154, '2026-11-01 02:34:00.000000'),
    (4, '2026-12-01', 2010.529, '2026-12-01 02:34:00.000000'),
    (5, '2026-09-01', 1537.505, '2026-09-01 03:35:00.000000'),
    (5, '2026-10-01', 1737.505, '2026-10-01 03:35:00.000000'),
    (5, '2026-11-01', 1943.255, '2026-11-01 03:35:00.000000'),
    (5, '2026-12-01', 2130.255, '2026-12-01 03:35:00.000000'),
    (6, '2026-09-01', 1675.006, '2026-09-01 04:36:00.000000'),
    (6, '2026-10-01', 1925.006, '2026-10-01 04:36:00.000000'),
    (6, '2026-11-01', 1925.006, '2026-11-01 04:36:00.000000'),
    (6, '2026-12-01', 1990.381, '2026-12-01 04:36:00.000000'),
    (7, '2026-09-01', 1812.500, '2026-09-01 05:37:00.000000'),
    (7, '2026-10-01', 2112.500, '2026-10-01 05:37:00.000000'),
    (7, '2026-11-01', 2243.620, '2026-11-01 05:37:00.000000'),
    (7, '2026-12-01', 2412.120, '2026-12-01 05:37:00.000000'),
    (8, '2026-09-01', 1950.001, '2026-09-01 02:38:00.000000'),
    (8, '2026-10-01', 2300.001, '2026-10-01 02:38:00.000000'),
    (8, '2026-11-01', 2694.201, '2026-11-01 02:38:00.000000'),
    (8, '2026-12-01', 3095.701, '2026-12-01 02:38:00.000000'),
    (9, '2026-09-01', 2087.502, '2026-09-01 03:39:00.000000'),
    (9, '2026-10-01', 2487.502, '2026-10-01 03:39:00.000000'),
    (9, '2026-11-01', 2997.802, '2026-11-01 03:39:00.000000'),
    (9, '2026-12-01', 3563.302, '2026-12-01 03:39:00.000000'),
    (10, '2026-09-01', 2225.003, '2026-09-01 04:40:00.000000'),
    (10, '2026-10-01', 2225.008, '2026-10-01 04:40:00.000000'),
    (10, '2026-11-01', 2251.833, '2026-11-01 04:40:00.000000'),
    (10, '2026-12-01', 2251.833, '2026-12-01 04:40:00.000000'),
    (11, '2026-09-01', 2362.504, '2026-09-01 05:41:00.000000'),
    (11, '2026-10-01', 2462.514, '2026-10-01 05:41:00.000000'),
    (11, '2026-11-01', 2556.764, '2026-11-01 05:41:00.000000'),
    (11, '2026-12-01', 2652.539, '2026-12-01 05:41:00.000000'),
    (12, '2026-09-01', 2500.005, '2026-09-01 02:42:00.000000'),
    (12, '2026-10-01', 2520.755, '2026-10-01 02:42:00.000000'),
    (12, '2026-11-01', 2600.755, '2026-11-01 02:42:00.000000'),
    (12, '2026-12-01', 2756.005, '2026-12-01 02:42:00.000000'),
    (13, '2026-09-01', 2637.506, '2026-09-01 03:43:00.000000'),
    (13, '2026-10-01', 3257.631, '2026-10-01 03:43:00.000000'),
    (13, '2026-11-01', 3901.756, '2026-11-01 03:43:00.000000'),
    (13, '2026-12-01', 4546.881, '2026-12-01 03:43:00.000000'),
    (14, '2026-09-01', 2775.000, '2026-09-01 04:44:00.000000'),
    (14, '2026-10-01', 3026.749, '2026-10-01 04:44:00.000000'),
    (14, '2026-11-01', 3305.359, '2026-11-01 04:44:00.000000'),
    (14, '2026-12-01', 3605.234, '2026-12-01 04:44:00.000000'),
    (15, '2026-09-01', 2912.501, '2026-09-01 05:45:00.000000'),
    (15, '2026-10-01', 2997.376, '2026-10-01 05:45:00.000000'),
    (15, '2026-11-01', 3177.525, '2026-11-01 05:45:00.000000'),
    (15, '2026-12-01', 3384.650, '2026-12-01 05:45:00.000000'),
    (16, '2026-09-01', 3050.002, '2026-09-01 02:46:00.000000'),
    (16, '2026-10-01', 3215.835, '2026-10-01 02:46:00.000000'),
    (16, '2026-11-01', 3267.085, '2026-11-01 02:46:00.000000'),
    (16, '2026-12-01', 3339.335, '2026-12-01 02:46:00.000000'),
    (17, '2026-09-01', 3187.503, '2026-09-01 03:47:00.000000'),
    (17, '2026-10-01', 3630.378, '2026-10-01 03:47:00.000000'),
    (17, '2026-11-01', 4095.453, '2026-11-01 03:47:00.000000'),
    (17, '2026-12-01', 4469.203, '2026-12-01 03:47:00.000000'),
    (18, '2026-09-01', 3325.004, '2026-09-01 04:48:00.000000'),
    (18, '2026-10-01', 3367.009, '2026-10-01 04:48:00.000000'),
    (18, '2026-11-01', 3570.144, '2026-11-01 04:48:00.000000'),
    (18, '2026-12-01', 3830.269, '2026-12-01 04:48:00.000000'),
    (19, '2026-09-01', 3462.505, '2026-09-01 05:49:00.000000'),
    (19, '2026-10-01', 3722.622, '2026-10-01 05:49:00.000000'),
    (19, '2026-11-01', 3898.732, '2026-11-01 05:49:00.000000'),
    (19, '2026-12-01', 4047.232, '2026-12-01 05:49:00.000000'),
    (20, '2026-09-01', 3600.006, '2026-09-01 02:50:00.000000'),
    (20, '2026-10-01', 3715.906, '2026-10-01 02:50:00.000000'),
    (20, '2026-11-01', 3935.356, '2026-11-01 02:50:00.000000'),
    (20, '2026-12-01', 4261.481, '2026-12-01 02:50:00.000000'),
    (21, '2026-09-01', 3737.500, '2026-09-01 03:51:00.000000'),
    (21, '2026-10-01', 3737.500, '2026-10-01 03:51:00.000000'),
    (21, '2026-11-01', 3830.635, '2026-11-01 03:51:00.000000'),
    (21, '2026-12-01', 3960.345, '2026-12-01 03:51:00.000000'),
    (22, '2026-09-01', 3875.001, '2026-09-01 04:52:00.000000'),
    (22, '2026-10-01', 4178.331, '2026-10-01 04:52:00.000000'),
    (22, '2026-11-01', 4523.446, '2026-11-01 04:52:00.000000'),
    (22, '2026-12-01', 4714.681, '2026-12-01 04:52:00.000000'),
    (23, '2026-09-01', 4012.502, '2026-09-01 05:53:00.000000'),
    (23, '2026-10-01', 4512.627, '2026-10-01 05:53:00.000000'),
    (23, '2026-11-01', 4622.622, '2026-11-01 05:53:00.000000'),
    (23, '2026-12-01', 4622.622, '2026-12-01 05:53:00.000000'),
    (24, '2026-09-01', 4150.003, '2026-09-01 02:54:00.000000'),
    (24, '2026-10-01', 4225.503, '2026-10-01 02:54:00.000000'),
    (24, '2026-11-01', 4225.503, '2026-11-01 02:54:00.000000'),
    (24, '2026-12-01', 4451.103, '2026-12-01 02:54:00.000000');

INSERT INTO tariff (tariff_id, effective_month, lower_kwh, rate_inr_per_kwh) VALUES
    (1, '2026-09-01', 0.000, 3.0000),
    (2, '2026-09-01', 100.000, 4.5000),
    (3, '2026-09-01', 200.000, 6.0000),
    (4, '2026-09-01', 300.000, 7.5000);

CALL assert_tariff_schedule('2026-09-01');

INSERT INTO bill (bill_id, meter_id, opening_month, issued_on, due_on, posted_amount_inr) VALUES
    (1, 1, '2026-09-01', '2026-10-01', '2026-10-08', 0.00),
    (2, 2, '2026-09-01', '2026-10-02', '2026-10-14', 150.00),
    (3, 3, '2026-09-01', '2026-10-03', '2026-10-18', 300.00),
    (4, 4, '2026-09-01', '2026-10-01', '2026-10-06', 525.00),
    (5, 5, '2026-09-01', '2026-10-02', '2026-10-09', 750.00),
    (6, 6, '2026-09-01', '2026-10-03', '2026-10-15', 1050.00),
    (7, 7, '2026-09-01', '2026-10-01', '2026-10-16', 1350.00),
    (8, 8, '2026-09-01', '2026-10-02', '2026-10-07', 1725.00),
    (9, 9, '2026-09-01', '2026-10-03', '2026-10-10', 2100.00),
    (10, 10, '2026-09-01', '2026-10-01', '2026-10-13', 0.02),
    (11, 11, '2026-09-01', '2026-10-02', '2026-10-17', 300.05),
    (12, 12, '2026-09-01', '2026-10-03', '2026-10-08', 62.25),
    (13, 13, '2026-09-01', '2026-10-01', '2026-10-08', 3750.94),
    (14, 14, '2026-09-01', '2026-10-02', '2026-10-14', 1060.49),
    (15, 15, '2026-09-01', '2026-10-03', '2026-10-18', 254.63),
    (16, 16, '2026-09-01', '2026-10-01', '2026-10-06', 596.25),
    (17, 17, '2026-09-01', '2026-10-02', '2026-10-09', 2421.56),
    (18, 18, '2026-09-01', '2026-10-03', '2026-10-15', 126.02),
    (19, 19, '2026-09-01', '2026-10-01', '2026-10-16', 1110.70),
    (20, 20, '2026-09-01', '2026-10-02', '2026-10-07', 371.55),
    (21, 21, '2026-09-01', '2026-10-03', '2026-10-10', 0.00),
    (22, 22, '2026-09-01', '2026-10-01', '2026-10-13', 1374.98),
    (23, 23, '2026-09-01', '2026-10-02', '2026-10-17', 2850.94),
    (24, 24, '2026-09-01', '2026-10-03', '2026-10-08', 226.50);

INSERT INTO tariff (tariff_id, effective_month, lower_kwh, rate_inr_per_kwh) VALUES
    (5, '2026-10-01', 0.000, 3.1000),
    (6, '2026-10-01', 100.000, 4.6500),
    (7, '2026-10-01', 200.000, 6.2000),
    (8, '2026-10-01', 300.000, 7.7500);

CALL assert_tariff_schedule('2026-10-01');

INSERT INTO bill (bill_id, meter_id, opening_month, issued_on, due_on, posted_amount_inr) VALUES
    (25, 1, '2026-10-01', '2026-11-01', '2026-11-13', 696.53),
    (26, 2, '2026-10-01', '2026-11-02', '2026-11-17', 223.36),
    (27, 3, '2026-10-01', '2026-11-03', '2026-11-08', 556.45),
    (28, 4, '2026-10-01', '2026-11-01', '2026-11-08', 974.33),
    (29, 5, '2026-10-01', '2026-11-02', '2026-11-14', 810.65),
    (30, 6, '2026-10-01', '2026-11-03', '2026-11-18', 0.00),
    (31, 7, '2026-10-01', '2026-11-01', '2026-11-06', 454.71),
    (32, 8, '2026-10-01', '2026-11-02', '2026-11-09', 2125.05),
    (33, 9, '2026-10-01', '2026-11-03', '2026-11-15', 3024.83),
    (34, 10, '2026-10-01', '2026-11-01', '2026-11-16', 83.16),
    (35, 11, '2026-10-01', '2026-11-02', '2026-11-07', 292.18),
    (36, 12, '2026-10-01', '2026-11-03', '2026-11-10', 248.00),
    (37, 13, '2026-10-01', '2026-11-01', '2026-11-13', 4061.97),
    (38, 14, '2026-10-01', '2026-11-02', '2026-11-17', 1262.38),
    (39, 15, '2026-10-01', '2026-11-03', '2026-11-08', 682.69),
    (40, 16, '2026-10-01', '2026-11-01', '2026-11-08', 158.88),
    (41, 17, '2026-10-01', '2026-11-02', '2026-11-14', 2674.33),
    (42, 18, '2026-10-01', '2026-11-03', '2026-11-18', 794.44),
    (43, 19, '2026-10-01', '2026-11-01', '2026-11-06', 663.91),
    (44, 20, '2026-10-01', '2026-11-02', '2026-11-09', 895.59),
    (45, 21, '2026-10-01', '2026-11-03', '2026-11-15', 288.72),
    (46, 22, '2026-10-01', '2026-11-01', '2026-11-16', 1744.64),
    (47, 23, '2026-10-01', '2026-11-02', '2026-11-07', 356.48),
    (48, 24, '2026-10-01', '2026-11-03', '2026-11-10', 0.00);

INSERT INTO tariff (tariff_id, effective_month, lower_kwh, rate_inr_per_kwh) VALUES
    (9, '2026-11-01', 0.000, 3.2000),
    (10, '2026-11-01', 100.000, 4.8000),
    (11, '2026-11-01', 200.000, 6.4000),
    (12, '2026-11-01', 300.000, 8.0000);

CALL assert_tariff_schedule('2026-11-01');

INSERT INTO bill (bill_id, meter_id, opening_month, issued_on, due_on, posted_amount_inr) VALUES
    (49, 1, '2026-11-01', '2026-12-01', '2026-12-16', 1281.60),
    (50, 2, '2026-11-01', '2026-12-02', '2026-12-07', 273.01),
    (51, 3, '2026-11-01', '2026-12-03', '2026-12-10', 1124.80),
    (52, 4, '2026-11-01', '2026-12-01', '2026-12-13', 981.60),
    (53, 5, '2026-11-01', '2026-12-02', '2026-12-17', 737.60),
    (54, 6, '2026-11-01', '2026-12-03', '2026-12-08', 209.20),
    (55, 7, '2026-11-01', '2026-12-01', '2026-12-08', 648.80),
    (56, 8, '2026-11-01', '2026-12-02', '2026-12-14', 2252.00),
    (57, 9, '2026-11-01', '2026-12-03', '2026-12-18', 3564.00),
    (58, 10, '2026-11-01', '2026-12-01', '2026-12-06', 0.00),
    (59, 11, '2026-11-01', '2026-12-02', '2026-12-09', 306.48),
    (60, 12, '2026-11-01', '2026-12-03', '2026-12-15', 585.20),
    (61, 13, '2026-11-01', '2026-12-01', '2026-12-16', 4201.00),
    (62, 14, '2026-11-01', '2026-12-02', '2026-12-07', 1439.20),
    (63, 15, '2026-11-01', '2026-12-03', '2026-12-10', 845.60),
    (64, 16, '2026-11-01', '2026-12-01', '2026-12-13', 231.20),
    (65, 17, '2026-11-01', '2026-12-02', '2026-12-17', 2030.00),
    (66, 18, '2026-11-01', '2026-12-03', '2026-12-08', 1184.80),
    (67, 19, '2026-11-01', '2026-12-01', '2026-12-08', 552.80),
    (68, 20, '2026-11-01', '2026-12-02', '2026-12-14', 1649.00),
    (69, 21, '2026-11-01', '2026-12-03', '2026-12-18', 462.61),
    (70, 22, '2026-11-01', '2026-12-01', '2026-12-06', 757.93),
    (71, 23, '2026-11-01', '2026-12-02', '2026-12-09', 0.00),
    (72, 24, '2026-11-01', '2026-12-03', '2026-12-15', 963.84);

SELECT 'TARIFF_BEFORE', b.bill_id, b.opening_month, (SELECT MAX(t.effective_month) FROM tariff t WHERE t.effective_month <= b.opening_month) FROM bill b ORDER BY b.bill_id;

SELECT IF(
    DATE '2027-01-01' > (SELECT MAX(effective_month) FROM tariff)
    AND DATE '2027-01-01' > (SELECT MAX(opening_month) FROM bill),
    'R4_APPEND_OK', JSON_EXTRACT('R4 later tariff cutoff rejected', '$')
) AS append_cutoff;

INSERT INTO tariff (tariff_id, effective_month, lower_kwh, rate_inr_per_kwh) VALUES
    (13, '2027-01-01', 0.000, 3.3500),
    (14, '2027-01-01', 100.000, 5.0000),
    (15, '2027-01-01', 200.000, 6.5500),
    (16, '2027-01-01', 300.000, 8.2000);

CALL assert_tariff_schedule('2027-01-01');

SELECT 'TARIFF_AFTER', b.bill_id, b.opening_month, (SELECT MAX(t.effective_month) FROM tariff t WHERE t.effective_month <= b.opening_month) FROM bill b ORDER BY b.bill_id;

INSERT INTO payment (payment_id, bill_id, receipt_ref, amount_inr, posted_at, method) VALUES
    (1, 2, 'VL-R4-R001', 150.00, '2026-10-09 03:30:00.000000', 'UPI'),
    (2, 3, 'VL-R4-R002', 300.00, '2026-10-06 04:31:00.000000', 'BANK_TRANSFER'),
    (3, 4, 'VL-R4-R003', 525.00, '2026-10-09 05:32:00.000000', 'CASH'),
    (4, 5, 'VL-R4-R004', 750.00, '2026-10-06 06:33:00.000000', 'UPI'),
    (5, 6, 'VL-R4-R005', 1050.00, '2026-10-12 07:34:00.000000', 'BANK_TRANSFER'),
    (6, 7, 'VL-R4-R006', 1350.00, '2026-10-06 08:35:00.000000', 'CASH'),
    (7, 8, 'VL-R4-R007', 1725.00, '2026-10-09 09:36:00.000000', 'UPI'),
    (8, 9, 'VL-R4-R008', 2100.00, '2026-10-09 10:30:00.000000', 'BANK_TRANSFER'),
    (9, 11, 'VL-R4-R009', 165.02, '2026-10-07 03:31:00.000000', 'CASH'),
    (10, 12, 'VL-R4-R010', 21.78, '2026-10-04 04:32:00.000000', 'UPI'),
    (11, 13, 'VL-R4-R011', 1687.92, '2026-10-09 05:33:00.000000', 'BANK_TRANSFER'),
    (12, 14, 'VL-R4-R012', 583.26, '2026-10-04 06:34:00.000000', 'CASH'),
    (13, 15, 'VL-R4-R013', 89.12, '2026-10-10 07:35:00.000000', 'UPI'),
    (14, 16, 'VL-R4-R014', 268.31, '2026-10-04 08:36:00.000000', 'BANK_TRANSFER'),
    (15, 17, 'VL-R4-R015', 807.18, '2026-10-03 09:30:00.000000', 'CASH'),
    (16, 17, 'VL-R4-R016', 1614.38, '2026-10-10 10:31:00.000000', 'UPI'),
    (17, 18, 'VL-R4-R017', 42.00, '2026-10-04 10:31:00.000000', 'UPI'),
    (18, 18, 'VL-R4-R018', 31.50, '2026-10-16 03:32:00.000000', 'BANK_TRANSFER'),
    (19, 31, 'VL-R4-R019', 454.71, '2026-11-06 04:41:00.000000', 'BANK_TRANSFER'),
    (20, 32, 'VL-R4-R020', 2125.05, '2026-11-03 05:42:00.000000', 'CASH'),
    (21, 33, 'VL-R4-R021', 3024.83, '2026-11-19 06:43:00.000000', 'UPI'),
    (22, 34, 'VL-R4-R022', 83.16, '2026-11-03 07:44:00.000000', 'BANK_TRANSFER'),
    (23, 35, 'VL-R4-R023', 292.18, '2026-11-07 08:45:00.000000', 'CASH'),
    (24, 36, 'VL-R4-R024', 248.00, '2026-11-06 09:46:00.000000', 'UPI'),
    (25, 37, 'VL-R4-R025', 4061.97, '2026-11-16 10:47:00.000000', 'BANK_TRANSFER'),
    (26, 38, 'VL-R4-R026', 1262.38, '2026-11-06 03:41:00.000000', 'CASH'),
    (27, 39, 'VL-R4-R027', 375.47, '2026-11-08 04:42:00.000000', 'UPI'),
    (28, 40, 'VL-R4-R028', 55.60, '2026-11-06 05:43:00.000000', 'BANK_TRANSFER'),
    (29, 41, 'VL-R4-R029', 1203.44, '2026-11-16 06:44:00.000000', 'CASH'),
    (30, 42, 'VL-R4-R030', 436.94, '2026-11-09 07:45:00.000000', 'UPI'),
    (31, 43, 'VL-R4-R031', 232.36, '2026-11-03 08:46:00.000000', 'BANK_TRANSFER'),
    (32, 44, 'VL-R4-R032', 403.01, '2026-11-09 09:47:00.000000', 'CASH'),
    (33, 45, 'VL-R4-R033', 96.24, '2026-11-04 10:41:00.000000', 'UPI'),
    (34, 45, 'VL-R4-R034', 192.48, '2026-11-16 03:42:00.000000', 'BANK_TRANSFER'),
    (35, 46, 'VL-R4-R035', 581.54, '2026-11-02 03:42:00.000000', 'BANK_TRANSFER'),
    (36, 46, 'VL-R4-R036', 436.16, '2026-11-17 04:43:00.000000', 'CASH'),
    (37, 60, 'VL-R4-R037', 585.20, '2026-12-06 05:52:00.000000', 'CASH'),
    (38, 61, 'VL-R4-R038', 4201.00, '2026-12-08 06:53:00.000000', 'UPI'),
    (39, 62, 'VL-R4-R039', 1439.20, '2026-12-06 07:54:00.000000', 'BANK_TRANSFER'),
    (40, 63, 'VL-R4-R040', 845.60, '2026-12-08 08:55:00.000000', 'CASH'),
    (41, 64, 'VL-R4-R041', 231.20, '2026-12-06 09:56:00.000000', 'UPI'),
    (42, 65, 'VL-R4-R042', 2030.00, '2026-12-03 10:57:00.000000', 'BANK_TRANSFER'),
    (43, 66, 'VL-R4-R043', 1184.80, '2026-12-08 03:58:00.000000', 'CASH'),
    (44, 67, 'VL-R4-R044', 552.80, '2026-12-03 04:52:00.000000', 'UPI'),
    (45, 68, 'VL-R4-R045', 906.95, '2026-12-08 05:53:00.000000', 'BANK_TRANSFER'),
    (46, 69, 'VL-R4-R046', 161.91, '2026-12-06 06:54:00.000000', 'CASH'),
    (47, 70, 'VL-R4-R047', 341.06, '2026-12-06 07:55:00.000000', 'UPI'),
    (48, 72, 'VL-R4-R048', 530.11, '2026-12-08 08:56:00.000000', 'BANK_TRANSFER'),
    (49, 49, 'VL-R4-R049', 448.56, '2026-12-04 09:57:00.000000', 'CASH'),
    (50, 50, 'VL-R4-R050', 122.85, '2026-12-07 10:58:00.000000', 'UPI'),
    (51, 51, 'VL-R4-R051', 374.93, '2026-12-04 03:52:00.000000', 'BANK_TRANSFER'),
    (52, 51, 'VL-R4-R052', 749.87, '2026-12-08 04:53:00.000000', 'CASH'),
    (53, 52, 'VL-R4-R053', 327.20, '2026-12-02 04:53:00.000000', 'CASH'),
    (54, 52, 'VL-R4-R054', 245.40, '2026-12-08 05:54:00.000000', 'UPI');

INSERT INTO complaint (complaint_id, general_consumer_id, bill_id, subject, description, opened_at, status, resolved_at, resolution_note) VALUES
    (1, 1, NULL, 'Contact delivery', 'Printed statements still arrive at the service address.', '2026-10-11 04:31:00.000000', 'OPEN', NULL, NULL),
    (2, 3, NULL, 'Register display', 'The display fades in the evening and is difficult to read.', '2026-10-16 04:32:00.000000', 'IN_PROGRESS', NULL, NULL),
    (3, 6, NULL, 'Basement cabinet', 'Confirm the safe inspection process for a shared meter cabinet.', '2026-10-21 04:33:00.000000', 'RESOLVED', '2026-10-23 08:30:00.000000', 'Explained the supervised cabinet inspection process.'),
    (4, 9, NULL, 'Voltage variation', 'Lights flicker when workshop equipment starts.', '2026-10-26 04:34:00.000000', 'OPEN', NULL, NULL),
    (5, 12, NULL, 'Mailing address', 'The consumer requested a record check before moving premises.', '2026-10-31 04:35:00.000000', 'RESOLVED', '2026-11-04 08:30:00.000000', 'Confirmed the recorded postal address with the consumer.'),
    (6, 14, NULL, 'Readout access', 'The meter is hard to reach during scheduled readings.', '2026-11-05 04:36:00.000000', 'IN_PROGRESS', NULL, NULL),
    (7, 1, NULL, 'Register summary', 'Requested an explanation of the cumulative register.', '2026-11-10 04:37:00.000000', 'RESOLVED', '2026-11-13 08:30:00.000000', 'Explained monthly boundaries and cumulative kWh.'),
    (8, 18, NULL, 'Connection enquiry', 'Requested information about a first meter installation.', '2026-11-15 04:38:00.000000', 'OPEN', NULL, NULL),
    (9, 7, NULL, 'Seasonal usage', 'Requested help comparing usage at two service points.', '2026-11-20 04:39:00.000000', 'IN_PROGRESS', NULL, NULL),
    (10, 15, NULL, 'Meter number', 'Asked which meter number belongs on maintenance forms.', '2026-11-25 04:40:00.000000', 'RESOLVED', '2026-11-28 08:30:00.000000', 'Provided the registered meter reference.'),
    (11, NULL, 1, 'Zero-charge statement', 'Requested confirmation that equal readings produce no charge.', '2026-10-03 04:41:00.000000', 'RESOLVED', '2026-10-07 08:30:00.000000', 'Matched equal readings and confirmed the zero balance.'),
    (12, NULL, 31, 'Usage increase', 'Requested a review of the opening and closing observations.', '2026-11-02 04:42:00.000000', 'OPEN', NULL, NULL),
    (13, NULL, 2, 'Settlement receipt', 'Requested confirmation of an instalment receipt.', '2026-10-04 04:43:00.000000', 'RESOLVED', '2026-10-07 08:30:00.000000', 'Checked the recorded receipt against the statement.'),
    (14, NULL, 66, 'Tariff breakdown', 'Asked for the use allocated to each progressive band.', '2026-12-04 04:44:00.000000', 'IN_PROGRESS', NULL, NULL),
    (15, NULL, 37, 'High workshop use', 'Asked for help understanding the highest consumption band.', '2026-11-03 04:45:00.000000', 'OPEN', NULL, NULL),
    (16, NULL, 10, 'Partial settlement', 'Requested the current balance after a part payment.', '2026-10-02 04:46:00.000000', 'IN_PROGRESS', NULL, NULL),
    (17, NULL, 11, 'Rounding question', 'Asked how fractional kWh charges are rounded.', '2026-10-04 04:47:00.000000', 'RESOLVED', '2026-10-08 08:30:00.000000', 'Confirmed that each slab is rounded to paise before summing.'),
    (18, NULL, 53, 'Due date check', 'Requested confirmation of the payment deadline on this bill.', '2026-12-03 04:48:00.000000', 'OPEN', NULL, NULL),
    (19, NULL, 36, 'Reading provenance', 'Requested a check of the two boundary readings used on the bill.', '2026-11-05 04:49:00.000000', 'RESOLVED', '2026-11-08 08:30:00.000000', 'Matched both monthly observations to the meter.'),
    (20, NULL, 70, 'Balance clarification', 'Asked whether the statement shows an outstanding balance.', '2026-12-02 04:50:00.000000', 'IN_PROGRESS', NULL, NULL);

COMMIT;
DO RELEASE_LOCK(@vl_r4_lock);
SELECT 'R4_SEED_COMMITTED';
