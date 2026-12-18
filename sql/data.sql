-- ============================================================================
-- BuildTrack - Construction Project & Resource Management (8-Table PostgreSQL)
-- File: sql/data.sql
-- Purpose: Realistic Indian construction sample data (INR currency)
-- ============================================================================

-- 1. CLIENTS (9 records)
INSERT INTO clients (client_name, company_name, email, phone, city, state, gst_number) VALUES
('Rajesh Kulkarni',    'Sahyadri Infra Developers',      'rajesh@sahyadriinfra.in',    '9820112233', 'Pune',       'Maharashtra', '27AABCS1234A1Z5'),
('Meenakshi Iyer',     'Cauvery Urban Spaces',           'meenakshi@cauveryurban.in',  '9845098765', 'Bengaluru',  'Karnataka',   '29AACCC5678B1Z2'),
('Vikramaditya Mehta', 'Sabarmati Realty Group',         'vikram@sabarmatirealty.in',  '9825011224', 'Ahmedabad',  'Gujarat',     '24AABCS9012C1Z8'),
('Ananya Chatterjee',  'Hooghly Commercial Estates',     'ananya@hooghlyestates.in',   '9830044556', 'Kolkata',    'West Bengal', '19AAACH3456D1Z1'),
('Suresh Reddy',       'Deccan Tech Parks Pvt Ltd',      'suresh@deccantechparks.in',  '9849055667', 'Hyderabad',  'Telangana',   '36AABCD7890E1Z4'),
('Harpreet Singh',     'Sutlej Logistics & Warehousing', 'harpreet@sutlejlog.in',      '9814066778', 'Chandigarh', 'Punjab',      '03AABCS2345F1Z9'),
('Kavita Nair',        'Malabar Hospitality Resorts',    'kavita@malabarresorts.in',   '9847077889', 'Kochi',      'Kerala',      '32AAACM6789G1Z3'),
('Arvind Deshmukh',    'Konkan Civic Builders',          'arvind@konkancivic.in',      '9821088990', 'Mumbai',     'Maharashtra', '27AABCK4321H1Z6'),
('Prakash Agarwal',    'Aravalli Education Trust',       'prakash@aravallitrust.org',  '9829099001', 'Jaipur',     'Rajasthan',   '08AAATA8765J1Z0');

-- 2. PROJECTS (9 records across Indian cities, budgets in INR)
INSERT INTO projects (project_name, client_id, location_city, start_date, end_date, budget, status, completion_pct) VALUES
('Sahyadri Crest Residences',   1, 'Pune',       '2025-08-01', '2026-12-31', 12000000.00, 'In Progress', 68),
('Cauvery Tech Hub Tower B',    2, 'Bengaluru',  '2025-06-15', '2027-03-31', 22000000.00, 'In Progress', 54),
('Sabarmati Riverfront Mall',   3, 'Ahmedabad',  '2025-03-01', '2026-10-30', 10000000.00, 'Completed',   100),
('Hooghly Corporate Plaza',     4, 'Kolkata',    '2026-01-10', '2027-06-30', 14000000.00, 'In Progress', 35),
('Deccan Cyber Park Phase 2',   5, 'Hyderabad',  '2025-09-01', '2027-01-15', 18000000.00, 'In Progress', 48),
('Sutlej Cold-Chain Warehouse', 6, 'Chandigarh', '2025-11-01', '2026-11-30',  6500000.00, 'On Hold',     40),
('Malabar Backwater Villas',    7, 'Kochi',      '2026-04-01', '2027-09-30',  8500000.00, 'Planning',    12),
('Konkan Metro Feeder Depot',   8, 'Mumbai',     '2025-05-01', '2026-09-30', 25000000.00, 'Completed',   100),
('Aravalli Engineering Block',  9, 'Jaipur',     '2026-02-15', '2027-04-30',  7500000.00, 'In Progress', 29);

-- 3. WORKERS (22 records; Workers 1 & 2 act as Site Supervisors for SELF JOIN)
INSERT INTO workers (full_name, skill_trade, phone, daily_wage, city, experience_years, status, supervisor_id) VALUES
('Nitin Kamble',     'Supervisor',       '9900100018', 1350.00, 'Pune',       14, 'Assigned',  NULL),
('Kiran Naik',       'Crane Operator',   '9900100008', 1500.00, 'Mumbai',     12, 'Assigned',  NULL),
('Raju Yadav',       'Mason',            '9900100001', 950.00,  'Pune',       8,  'Assigned',  1),
('Mahesh Pawar',     'Mason',            '9900100002', 900.00,  'Pune',       6,  'Assigned',  1),
('Suresh Gowda',     'Carpenter',        '9900100003', 1050.00, 'Bengaluru',  10, 'Assigned',  2),
('Imran Sheikh',     'Electrician',      '9900100004', 1150.00, 'Bengaluru',  7,  'Assigned',  2),
('Dinesh Patel',     'Plumber',          '9900100005', 1000.00, 'Ahmedabad',  9,  'Available', 1),
('Santosh Kumar',    'Bar Bender',       '9900100006', 980.00,  'Hyderabad',  6,  'Assigned',  2),
('Ramesh Das',       'Welder',           '9900100007', 1200.00, 'Kolkata',    11, 'Assigned',  1),
('Manoj Tiwari',     'Painter',          '9900100009', 850.00,  'Jaipur',     5,  'Assigned',  1),
('Babu Rao',         'Tile Setter',      '9900100010', 1020.00, 'Hyderabad',  8,  'Assigned',  2),
('Gurpreet Gill',    'Excavator Op',     '9900100011', 1400.00, 'Chandigarh', 9,  'On Leave',  2),
('Vijayan Pillai',   'Carpenter',        '9900100012', 1100.00, 'Kochi',      13, 'Assigned',  2),
('Ashok Choudhary',  'Mason',            '9900100013', 920.00,  'Jaipur',     7,  'Assigned',  1),
('Farhan Ansari',    'Electrician',      '9900100014', 1180.00, 'Mumbai',     8,  'Assigned',  2),
('Shankar Munda',    'Helper',           '9900100015', 650.00,  'Kolkata',    3,  'Assigned',  1),
('Lakshmi Narayan',  'Plumber',          '9900100016', 1020.00, 'Bengaluru',  6,  'Assigned',  2),
('Pradeep Verma',    'Steel Fixer',      '9900100017', 1050.00, 'Pune',       9,  'Assigned',  1),
('Subhash Mondal',   'Welder',           '9900100019', 1150.00, 'Kolkata',    7,  'Available', 1),
('Ravi Teja',        'Bar Bender',       '9900100020', 960.00,  'Hyderabad',  5,  'Assigned',  2),
('Harish Bisht',     'HVAC Technician',  '9900100021', 1300.00, 'Bengaluru',  8,  'Assigned',  2),
('Ganesh Shinde',    'Helper',           '9900100022', 680.00,  'Mumbai',     2,  'Available', 2);

-- 4. SUPPLIERS (10 records across Indian industrial hubs)
INSERT INTO suppliers (supplier_name, contact_person, phone, email, city, gst_number, rating) VALUES
('UltraBuild Cement Corp',     'Amitabh Jain',      '9811200001', 'sales@ultrabuild.in',    'Mumbai',     '27AAACU1111A1Z1', 4.8),
('Deccan TMT Steels Ltd',      'Venkat Rao',        '9811200002', 'orders@deccantmt.in',    'Hyderabad',  '36AAACD2222B1Z2', 4.6),
('Kaveri River Aggregates',    'Prakash Shetty',    '9811200003', 'info@kaveriagg.in',      'Bengaluru',  '29AAACK3333C1Z3', 4.3),
('Gujarat Ceramic & Tiles',    'Bhavesh Shah',      '9811200004', 'export@gujarattiles.in', 'Ahmedabad',  '24AAACG4444D1Z4', 4.5),
('Bharat Electricals & Wires', 'Sanjay Kapoor',     '9811200005', 'supply@bharatelec.in',   'Pune',       '27AAACB5555E1Z5', 4.7),
('Narmada Plumbing Systems',   'Ritu Malhotra',     '9811200006', 'sales@narmadapipes.in',  'Jaipur',     '08AAACN6666F1Z6', 4.2),
('Vindhya Timber & Plywood',   'Ajay Mishra',       '9811200007', 'orders@vindhyatimber.in','Kolkata',    '19AAACV7777G1Z7', 4.1),
('Apex Ready-Mix Concrete',    'Sandeep Deshpande', '9811200008', 'dispatch@apexrmc.in',    'Pune',       '27AAACA8888H1Z8', 4.9),
('Himalaya Paints & Coatings', 'Meera Joshi',       '9811200009', 'b2b@himalayapaints.in',  'Chandigarh', '03AAACH9999J1Z9', 4.4),
('Malabar Glass & Aluminum',   'Thomas George',     '9811200010', 'sales@malabarglass.in',  'Kochi',      '32AAACM0000K1Z0', 4.0);

-- 5. MATERIALS (16 records; several below reorder_level for low-stock alerts)
INSERT INTO materials (material_name, category, unit, unit_price, stock_qty, reorder_level, supplier_id) VALUES
('OPC 53 Grade Cement',        'Cement',      'Bag (50kg)',    410.00,  320.00,  500.00, 1),
('PPC Blended Cement',         'Cement',      'Bag (50kg)',    390.00,  850.00,  400.00, 1),
('Fe-550D TMT Steel Bars 12mm','Steel',       'Metric Ton',  64500.00,   18.00,   25.00, 2),
('Fe-550D TMT Steel Bars 16mm','Steel',       'Metric Ton',  65200.00,   42.00,   20.00, 2),
('M-Sand (Manufactured Sand)', 'Aggregates',  'Cubic Meter',  1450.00,  180.00,  100.00, 3),
('20mm Crushed Stone Jelly',   'Aggregates',  'Cubic Meter',  1350.00,   75.00,  100.00, 3),
('Red Clay Bricks (Class A)',  'Masonry',     '1000 Nos',     9200.00,   65.00,   40.00, 3),
('AAC Concrete Blocks 200mm',  'Masonry',     'Cubic Meter',  4200.00,   35.00,   50.00, 8),
('RMC M30 Grade Concrete',     'Concrete',    'Cubic Meter',  5600.00,  220.00,  120.00, 8),
('Vitrified Floor Tiles 2x2',  'Finishing',   'Box',          1250.00,  410.00,  150.00, 4),
('Copper Armoured Cable 4C',   'Electrical',  'Roll (100m)',  7800.00,   14.00,   20.00, 5),
('Modular Switchgear Panel',   'Electrical',  'Unit',        14500.00,   28.00,   15.00, 5),
('CPVC Plumbing Pipes 25mm',   'Plumbing',    'Length (3m)',   460.00,  360.00,  200.00, 6),
('BWP Marine Plywood 18mm',    'Woodwork',    'Sheet',        2350.00,   90.00,  100.00, 7),
('Exterior Weatherproof Paint','Finishing',   'Bucket (20L)', 4900.00,   55.00,   40.00, 9),
('Toughened Facade Glass 12mm','Glazing',     'Sq Meter',     3200.00,  140.00,   80.00, 10);

-- 6. TASKS (32 records across all 9 projects; includes overdue tasks)
INSERT INTO tasks (project_id, task_name, assigned_worker_id, priority, status, start_date, due_date, progress_pct) VALUES
(1, 'Site Clearing & Soil Testing',       1,  'High',     'Completed',   '2025-08-01', '2025-08-20', 100),
(1, 'RCC Footing & Plinth Beam',          3,  'Critical', 'Completed',   '2025-08-25', '2025-10-15', 100),
(1, 'Floors 1-5 Slab Casting',            18, 'High',     'Completed',   '2025-10-20', '2026-03-30', 100),
(1, 'Brickwork & Internal Plastering',    4,  'Medium',   'In Progress', '2026-04-05', '2026-11-15', 75),
(1, 'Electrical Conduits & Wiring',       15, 'High',     'Delayed',     '2026-06-01', '2026-11-20', 55),
(2, 'Deep Pile Foundation Work',          2,  'Critical', 'Completed',   '2025-06-20', '2025-09-30', 100),
(2, 'Basement 1 & 2 Retaining Walls',     5,  'High',     'Completed',   '2025-10-05', '2026-02-15', 100),
(2, 'Core Shear Wall & Lift Shaft',       6,  'Critical', 'In Progress', '2026-02-20', '2026-11-10', 80),
(2, 'HVAC Ducting Installation',          21, 'Medium',   'In Progress', '2026-08-01', '2027-01-15', 35),
(2, 'Plumbing Riser Line Testing',        17, 'Medium',   'Pending',     '2026-11-01', '2027-02-10', 10),
(3, 'Mall Structural Steel Roof',         7,  'Critical', 'Completed',   '2025-04-01', '2025-11-30', 100),
(3, 'Atrium Glass Facade Installation',   7,  'High',     'Completed',   '2025-12-10', '2026-05-15', 100),
(3, 'Final Fire Safety & Handover',       7,  'Critical', 'Completed',   '2026-06-01', '2026-10-25', 100),
(4, 'Excavation & Shoring Setup',         16, 'High',     'Completed',   '2026-01-15', '2026-03-20', 100),
(4, 'Structural Steel Column Erection',   9,  'Critical', 'In Progress', '2026-04-01', '2026-11-25', 60),
(4, 'Basement Waterproofing Membrane',    16, 'High',     'Delayed',     '2026-06-15', '2026-10-30', 45),
(4, 'Floor Decking & Concreting',         9,  'Medium',   'Pending',     '2026-12-10', '2027-03-20', 0),
(5, 'Tower A Foundation & Columns',       8,  'Critical', 'Completed',   '2025-09-10', '2026-01-31', 100),
(5, 'Post-Tensioned Slab Floors 1-8',     20, 'High',     'In Progress', '2026-02-10', '2026-11-18', 70),
(5, 'Granite & Vitrified Lobby Flooring', 11, 'Medium',   'Pending',     '2026-12-15', '2027-01-10', 0),
(5, 'Data Center Raised Flooring',        11, 'High',     'In Progress', '2026-09-01', '2026-12-28', 40),
(6, 'Industrial Grade Floor Slab',        12, 'High',     'Completed',   '2025-11-10', '2026-03-15', 100),
(6, 'PEB Portal Frame Erection',          12, 'Critical', 'Delayed',     '2026-04-01', '2026-09-30', 50),
(6, 'Insulated Cold-Room Panels',         12, 'High',     'Pending',     '2026-10-01', '2026-11-25', 0),
(7, 'Topographic Survey & Layout',        13, 'Medium',   'Completed',   '2026-04-05', '2026-05-10', 100),
(7, 'Villa 1-6 Foundation Marking',       13, 'Medium',   'In Progress', '2026-09-15', '2026-12-20', 25),
(7, 'Timber Pergola Procurement',         13, 'Low',      'Pending',     '2027-01-05', '2027-04-15', 0),
(8, 'Depot Track Bed Concreting',         2,  'Critical', 'Completed',   '2025-05-15', '2026-01-20', 100),
(8, 'Overhead Traction Power Setup',      15, 'Critical', 'Completed',   '2026-02-01', '2026-07-15', 100),
(8, 'Control Room Commissioning',         15, 'High',     'Completed',   '2026-07-20', '2026-09-25', 100),
(9, 'Academic Block Foundation',          14, 'High',     'Completed',   '2026-02-20', '2026-06-15', 100),
(9, 'Ground Floor Masonry & Painting',    10, 'Medium',   'In Progress', '2026-07-01', '2026-11-28', 45);

-- 7. PROJECT_WORKERS (24 assignments resolving M:N)
INSERT INTO project_workers (project_id, worker_id, role_on_site, assigned_date, days_worked) VALUES
(1, 3,  'Lead Mason',           '2025-08-15', 140),
(1, 4,  'Brickwork Mason',      '2025-09-01', 125),
(1, 18, 'Steel Fixing Lead',    '2025-08-20', 135),
(1, 1,  'Site Foreman',         '2025-08-01', 160),
(2, 5,  'Shuttering Carpenter', '2025-07-01', 150),
(2, 6,  'Senior Electrician',   '2025-11-01', 110),
(2, 17, 'MEP Plumber',          '2026-01-15', 95),
(2, 21, 'HVAC Specialist',      '2026-07-15', 65),
(2, 2,  'Tower Crane Operator', '2025-06-20', 175),
(3, 7,  'Finishing Plumber',    '2025-08-01', 130),
(3, 10, 'Exterior Painter',     '2026-04-01', 75),
(4, 9,  'Structural Welder',    '2026-01-20', 105),
(4, 16, 'Site Helper',          '2026-01-15', 115),
(5, 8,  'Bar Bending Lead',     '2025-09-10', 145),
(5, 11, 'Flooring Specialist',  '2026-05-01', 80),
(5, 20, 'Bar Bender',           '2025-09-15', 140),
(6, 12, 'Excavator Operator',   '2025-11-05', 90),
(7, 13, 'Timber Carpenter',     '2026-04-10', 55),
(8, 2,  'Heavy Crane Operator', '2025-05-10', 120),
(8, 15, 'High-Voltage Tech',    '2025-10-01', 140),
(8, 22, 'General Helper',       '2025-06-01', 160),
(9, 14, 'Masonry Lead',         '2026-02-20', 100),
(9, 10, 'Finishing Painter',    '2026-07-01', 60),
(1, 15, 'Electrical Consultant','2026-06-01', 45);

-- 8. PROJECT_MATERIALS (24 usage records resolving M:N)
INSERT INTO project_materials (project_id, material_id, quantity_used, unit_cost_at_use, usage_date, notes) VALUES
(1, 1,  1800.00,   410.00, '2025-09-10', 'Plinth and lower columns'),
(1, 3,    45.00, 64500.00, '2025-10-05', '12mm reinforcement steel'),
(1, 5,   260.00,  1450.00, '2025-11-12', 'Plastering and mortar'),
(1, 7,    85.00,  9200.00, '2026-04-15', 'Internal partition masonry'),
(2, 9,   950.00,  5600.00, '2025-10-20', 'Raft foundation and basement slabs'),
(2, 4,   110.00, 65200.00, '2025-11-05', '16mm high-rise columns'),
(2, 11,   38.00,  7800.00, '2026-05-18', 'Main riser power cabling'),
(2, 12,   12.00, 14500.00, '2026-07-22', 'Floor distribution panels'),
(3, 10,  620.00,  1250.00, '2026-02-14', 'Mall concourse flooring'),
(3, 16,  850.00,  3200.00, '2026-01-10', 'Riverfront facade glazing'),
(3, 15,  110.00,  4900.00, '2026-06-12', 'Exterior weatherproofing'),
(4, 2,  1400.00,   390.00, '2026-03-05', 'Foundation blinding and masonry'),
(4, 4,    68.00, 65200.00, '2026-04-18', 'Core structural steel'),
(4, 6,   310.00,  1350.00, '2026-05-02', 'Concreting aggregate'),
(5, 9,   840.00,  5600.00, '2025-12-01', 'Tower A slabs'),
(5, 3,    92.00, 64500.00, '2026-01-25', 'Post-tension reinforcement'),
(5, 8,   210.00,  4200.00, '2026-06-10', 'Lightweight AAC partition walls'),
(6, 1,   950.00,   410.00, '2025-12-15', 'Warehouse grade slab'),
(6, 6,   190.00,  1350.00, '2026-01-10', 'Sub-base compaction'),
(7, 14,   75.00,  2350.00, '2026-06-20', 'Formwork shuttering sheets'),
(8, 9,  1650.00,  5600.00, '2025-08-14', 'Depot track bed concrete'),
(8, 4,   145.00, 65200.00, '2025-09-22', 'Heavy reinforcement steel'),
(9, 2,   780.00,   390.00, '2026-03-20', 'Academic block footings'),
(9, 13,  180.00,   460.00, '2026-08-12', 'Lab plumbing lines');