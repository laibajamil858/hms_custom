# Hospital Management System (`hms_custom`)

A comprehensive, enterprise-grade Hospital Management System built on **Odoo 14.0 Community Edition**, developed as part of the ERP Software Engineering Internship Assessment.

---

## 🚀 Key Features Implemented

### 1. Core Healthcare Operations & Workflows
* **Unified Asset Management:** Complete relational data models for **Patients**, **Doctors**, **Departments**, **Appointments**, **Prescriptions**, and **Laboratory Tests**.
* **State-Driven Workflows:** Button-triggered state transitions (`Draft` ➔ `Confirmed` ➔ `Done` / `Cancelled` and `Admitted` ➔ `Discharged`) preventing unauthorized manual status overrides.
* **Automated Sequences:** Auto-generated unique reference codes via `ir.sequence` for Patients (`PAT/XXXX`), Appointments (`APT/XXXX`), and Medicines (`MED/XXXX`).

### 2. Doctor Scheduling, Leaves & Conflict Prevention
* **Weekly Availability Matrix:** Configures doctor-specific working days and time slots.
* **Smart Validation Constraints (`@api.constrains`):** Automatically blocks appointment bookings if a doctor is on an approved leave date, outside their scheduled hours, or already booked for that time slot.

### 3. Pharmacy Inventory & Real-Time Stock Reduction
* **Master Medicine Catalog (`hospital.medicine`):** Tracks unit prices, current stock quantities, and configurable low-stock alert thresholds.
* **Dispensing Automation:** Clicking **Dispense** on a prescription line validates available inventory (raising a `ValidationError` if stock is `<= 0`) and automatically deducts `1.0` unit from the master warehouse stock.

### 4. Automated Billing & Insurance Handling
* **One-Click Invoice Generation:** `Create Invoice` actions embedded directly on Appointments, Prescriptions, and Lab Tests to auto-populate billing lines.
* **Insurance Coverage Deductions:** Automatically fetches the patient's insurance `coverage_percentage` and applies rule-based discounts to calculate the final net payable amount.

### 5. Bed & Room Allocation Management
* **Auto-Assignment on Admission:** Admitting a patient automatically searches for an available bed, assigns the patient, and updates `is_occupied` via computed fields.
* **Discharge Wizard (`TransientModel`):** Pop-up discharge workflow that logs discharge remarks to the patient's chatter timeline and automatically releases the assigned bed back to vacant status.

### 6. Patient Portal (Self-Service) & Security Matrix
* **Role-Based Access Control (`ir.model.access.csv` & `ir.rule`):** Strict multi-tier security isolating **Receptionists**, **Doctors**, **Administrators**, and **Portal Users**.
* **Row-Level Data Isolation:** Enforces `[('patient_id.user_id', '=', user.id)]` across all portal queries so patients can strictly view only their own medical history.
* **Frontend Self-Booking Controllers:** Custom HTTP routes (`/my/appointments`, `/my/appointments/book`, `/my/lab_tests`) allowing logged-in patients to view records and book new appointments directly from the website portal.

### 7. Reporting, Dashboards & Automated Cron Jobs
* **Daily Reminder & Auto-Cancel Cron:** Scheduled background job (`ir.cron`) that logs chatter reminders for upcoming appointments and auto-cancels stale draft requests.
* **Analytics Dashboard:** Embedded `board.board` split view displaying real-time appointment traffic and monthly gross revenue metrics.
* **Jasper / PDF Reporting:** Configured report actions for **Patient Prescription Slips** and **Empty Bed Lists** grouped by ward.

---

## ⚙️ Installation & Deployment Steps

1. **Dependencies Setup:** Ensure Odoo's core modules (`base`, `mail`, `portal`, `website`) are available. For Jasper PDF reports, install `jasper_load` and `jasper_reports` (by Serpent Consulting Services) and configure a valid **JDK 8** path under **Settings > Companies > Jasper Configuration**.
2. **Addons Placement:** Place the `hms_custom` module folder inside your Odoo custom `addons` path.
3. **Database Initialization & Upgrade:** Run the Odoo server with the update/init flags targeting your database:
   ```bash
   python odoo-bin -c odoo.config -d internship -u hms_custom --init=hms_custom
   ```
4. **Module Installation:** Log in as Administrator, go to **Apps**, click **Update Apps List**, search for **Hospital Management**, and click **Install**.
5. **User Security Assignment:** Navigate to **Settings > Users & Companies > Users**, open a user profile, and assign the appropriate role (**Receptionist**, **Doctor**, or **Administrator**) under the *Hospital Management* category.

---

## 🌐 Live Verification & Portal Testing Guide

1. **Load Demo Data:** Enable *"Load demonstration data"* upon installation to populate sample departments, doctors, patients, medicines, beds, and invoices (`data/hms_demo_data.xml`).
2. **Portal User Testing:**
   * Create a user under **Settings > Users** with User Type set to **Portal** (e.g., `ali@portal.com`).
   * Link this user to a patient profile under **Hospital Management > Operations > Patients** via the **Portal User Account** field.
   * Log in via an Incognito browser window at `/web/login` to verify isolated access to **My Appointments**, **My Lab Tests**, and the **Book New Appointment** self-service form.

---

## ⚠️ Known Limitations
* **Jasper Engine Dependency:** Printing `.jrxml` templates requires external `jasper_reports` modules and Java JDK configuration on the host machine.
* **Demo Calendar Dates:** Sample appointments in demo data use fixed calendar dates aligned with demo doctors' weekly schedules.
* **Cron Notifications:** The daily cron job logs internal chatter notes on records rather than dispatching external SMTP emails.
