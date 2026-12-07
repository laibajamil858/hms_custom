from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class HMSPatientPortalControllers(CustomerPortal):
    """Fulfills Section 14.7: View and book personal hospital appointments."""

    def _prepare_home_portal_values(self, counters):
        values = super(HMSPatientPortalControllers, self)._prepare_home_portal_values(counters)
        appointment_count = request.env['hospital.appointment'].search_count([('patient_id.user_id', '=', request.env.user.id)])
        lab_test_count = request.env['hospital.lab.test'].search_count([('patient_id.user_id', '=', request.env.user.id)])
        values.update({
            'appointment_count': appointment_count,
            'lab_test_count': lab_test_count,
        })
        return values

    @http.route(['/my/appointments'], type='http', auth="user", website=True)
    def portal_my_appointments(self, **kw):
        """Displays a flat grid layout containing only the logged patient's records."""
        values = self._prepare_portal_layout_values()
        appointments = request.env['hospital.appointment'].search([('patient_id.user_id', '=', request.env.user.id)])
        values.update({
            'appointments': appointments,
            'page_name': 'appointment',
        })
        return request.render("hms_custom.portal_my_appointments_list_template", values)

    # NEW BOOKING SYSTEM ROUTES START HERE
    @http.route(['/my/appointments/book'], type='http', auth="user", website=True)
    def portal_book_appointment_form(self, **kw):
        """Renders the HTML scheduling canvas with an active master doctor list drop-down."""
        values = self._prepare_portal_layout_values()
        # Find the patient profile linked to this specific login credential
        patient = request.env['hospital.patient'].search([('user_id', '=', request.env.user.id)], limit=1)
        doctors = request.env['hospital.doctor'].search([])

        values.update({
            'patient': patient,
            'doctors': doctors,
            'page_name': 'book_appointment',
        })
        return request.render("hms_custom.portal_book_appointment_form_template", values)

    @http.route(['/my/appointments/submit'], type='http', auth="user", methods=['POST'], website=True, csrf=True)
    def portal_appointment_submit(self, **post):
        """Processes the form submission and injects the new row into the database layer."""
        patient = request.env['hospital.patient'].search([('user_id', '=', request.env.user.id)], limit=1)
        if not patient:
            return request.redirect('/my/home')

        # Insert a new record directly into your hospital.appointment database model
        request.env['hospital.appointment'].create({
            'patient_id': patient.id,
            'doctor_id': int(post.get('doctor_id')),
            'date': post.get('date'),
            'time_slot': float(post.get('time_slot', 10.0)),
            'state': 'draft',  # Created as draft per requirement guidelines
        })
        return request.redirect('/my/appointments')

    @http.route(['/my/lab_tests'], type='http', auth="user", website=True)
    def portal_my_lab_tests(self, **kw):
        values = self._prepare_portal_layout_values()
        lab_tests = request.env['hospital.lab.test'].search([
            ('patient_id.user_id', '=', request.env.user.id)
        ])
        values.update({
            'lab_tests': lab_tests,
            'page_name': 'lab_test',
        })
        return request.render("hms_custom.portal_my_lab_tests_list_template", values)
