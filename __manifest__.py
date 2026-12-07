{
    'name': 'Hospital Management System',
    'version': '14.0.1.0.0',
    'category': 'Healthcare',
    'summary': 'Custom Hospital Management System (Patients, Doctors, Appointments, '
               'Prescriptions, Lab Tests)',
    'description': """
Hospital Management System
===========================
Custom Odoo 14 module built as an intern skill-assessment assignment.
Covers Patients, Doctors, Departments, Appointments, Prescriptions,
Lab Tests, Doctor Availability, a Discharge wizard, and a reminder/
auto-cancel cron job.
    """,
    'author': 'Laiba Jamil',
    'depends': ['base', 'mail', 'jasper_reports', 'board', 'portal', 'website'],
    'data': [
        # security
        'security/hms_security.xml',
        'security/ir.model.access.csv',
        # data (sequences + cron)
        'data/ir_sequence_data.xml',
        'data/ir_cron_data.xml',

        # views
        'views/hms_doctor_availability_views.xml',
        'views/hms_doctor_views.xml',
        'views/hms_department_views.xml',
        'views/hms_patient_views.xml',
        'views/hms_appointment_views.xml',
        'views/hms_prescription_views.xml',
        'views/hms_lab_test_views.xml',
        'views/hms_doctor_leave_views.xml',
        'views/hms_doctor_roster_views.xml',
        'views/hms_invoice_views.xml',
        'views/hms_medicine_views.xml',
        'views/hms_ward_views.xml',
        'views/hms_bed_views.xml',
        'views/portal_templates.xml',
        'views/hms_dashboard_views.xml',
        'views/hms_menus.xml',
        # wizard
        'wizard/hms_discharge_wizard_views.xml',
        # report
        'report/hms_prescription_report.xml',
        'report/hospital_bed_report.xml',

        'data/mail_template_data.xml',




    ],
    'demo': [
        'data/hms_demo_data.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
