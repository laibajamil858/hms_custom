from datetime import timedelta
from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
import logging

# Logger initialized for logging SMS stub data into server logs
_logger = logging.getLogger(__name__)


class HospitalAppointment(models.Model):
    """A patient's appointment with a doctor on a given date/time."""
    _name = 'hospital.appointment'
    _description = 'Appointment'
    _inherit = ['mail.thread']

    appointment_code = fields.Char(string='Appointment Code', copy=False, readonly=True, default='New')
    patient_id = fields.Many2one('hospital.patient', string='Patient', required=True)
    doctor_id = fields.Many2one('hospital.doctor', string='Doctor', required=True)
    date = fields.Date(string='Appointment Date', required=True, default=fields.Date.context_today)
    time_slot = fields.Float(string='Time Slot', widget='float_time', required=True,
                             help='Requested appointment time, e.g. 10:30 -> 10.5')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled')
    ], string='Status', default='draft', tracking=True)

    department_id = fields.Many2one(related='doctor_id.department_id', string='Department', store=True, readonly=True)
    shift_type = fields.Selection([
        ('morning', 'Morning'),
        ('evening', 'Evening'),
        ('night', 'Night'),
    ], string='Shift', compute='_compute_shift_type')

    # SQL Constraint to prevent multi-booking at backend level
    _sql_constraints = [
        ('unique_doctor_slot',
         'unique(doctor_id, date, time_slot)',
         'This doctor already has an appointment booked at this exact date and time!'),
    ]

    @api.model
    def create(self, vals):
        """Auto sequence generation for Appointment Code."""
        if vals.get('appointment_code', 'New') == 'New':
            vals['appointment_code'] = self.env['ir.sequence'].next_by_code('hospital.appointment') or 'New'
        return super(HospitalAppointment, self).create(vals)

    @api.constrains('doctor_id', 'date', 'time_slot')
    def _check_doctor_availability(self):
        """
        Ensures appointment falls within doctor's active weekly roster,
        checks if doctor is on leave, and prevents double-booking.
        """
        for appointment in self:
            if not (appointment.doctor_id and appointment.date and appointment.time_slot is not False):
                continue

            # 1. Weekly Roster Check
            weekday = str(appointment.date.weekday())
            matching_slots = self.env['hospital.doctor.availability'].search([
                ('doctor_id', '=', appointment.doctor_id.id),
                ('day_of_week', '=', weekday),
                ('is_active', '=', True),
                ('time_from', '<=', appointment.time_slot),
                ('time_to', '>=', appointment.time_slot),
            ])
            if not matching_slots:
                raise ValidationError(
                    _("Dr. %s is not available at the chosen date/time. Please pick a slot within their roster.") % appointment.doctor_id.name)

            # 2. Section 14.1: Doctor Approved Leave Check
            leave = self.env['hospital.doctor.leave'].search([
                ('doctor_id', '=', appointment.doctor_id.id),
                ('state', '=', 'approved'),
                ('date_from', '<=', appointment.date),
                ('date_to', '>=', appointment.date),
            ], limit=1)
            if leave:
                raise ValidationError(
                    _("Doctor %s is on approved leave on this date (%s).") % (appointment.doctor_id.name,
                                                                              leave.reason or 'Medical Leave'))

            # 3. Double-Booking Validation Block
            domain = [
                ('doctor_id', '=', appointment.doctor_id.id),
                ('date', '=', appointment.date),
                ('time_slot', '=', appointment.time_slot),
                ('state', '!=', 'cancelled'),
            ]
            if isinstance(appointment.id, int):
                domain.append(('id', '!=', appointment.id))
            clash = self.search(domain, limit=1)
            if clash:
                raise ValidationError(
                    _("Doctor %s already has another active appointment at this specific date and time.") % appointment.doctor_id.name)

    @api.depends('doctor_id', 'date', 'time_slot')
    def _compute_shift_type(self):
        """Computes current shift type from availability settings."""
        for appointment in self:
            appointment.shift_type = False
            if appointment.doctor_id and appointment.date:
                weekday = str(appointment.date.weekday())
                slot = self.env['hospital.doctor.availability'].search([
                    ('doctor_id', '=', appointment.doctor_id.id),
                    ('day_of_week', '=', weekday),
                    ('time_from', '<=', appointment.time_slot),
                    ('time_to', '>=', appointment.time_slot),
                ], limit=1)
                appointment.shift_type = slot.shift_type if slot else False

    def send_sms_notification(self, message):
        """Section 14.4 Requirement: Clean & Readable SMS integration gateway stub."""
        for appointment in self:
            patient_phone = appointment.patient_id.contact or 'N/A'
            _logger.info(
                f"--- SMS GATEWAY STUB TRIGGERED ---\nTo: {patient_phone}\nMessage: {message}\n----------------------------------")

    def action_confirm(self):
        """Confirm workflow with email template automation and custom SMS trigger."""
        for appointment in self:
            appointment.state = 'confirmed'

            # 1. Dispatch Email Template Note
            template = self.env.ref('hms_custom.email_template_appointment_notification', raise_if_not_found=False)
            if template:
                template.send_mail(appointment.id, force_send=True)

            # 2. Dispatch Clean f-string SMS Stub Notification
            sms_text = f"Your appointment {appointment.appointment_code} with Dr. {appointment.doctor_id.name} is confirmed for {appointment.date}."
            appointment.send_sms_notification(sms_text)

    def action_done(self):
        for appointment in self:
            appointment.state = 'done'

    def action_cancel(self):
        for appointment in self:
            appointment.state = 'cancelled'

    def action_reset_draft(self):
        for appointment in self:
            appointment.state = 'draft'

    @api.model
    def _cron_appointment_reminders_and_autocancel(self):
        """Runs daily via ir.cron: Sends upcoming reminders & auto-cancels old drafts."""
        today = fields.Date.context_today(self)
        tomorrow = today + timedelta(days=1)

        # Part 1: Chatter reminders for tomorrow's confirmed appointments
        upcoming = self.search([('state', '=', 'confirmed'), ('date', '=', tomorrow)])
        for appointment in upcoming:
            appointment.message_post(body=_("Reminder: appointment with Dr. %s is scheduled for tomorrow (%s).") % (
                appointment.doctor_id.name, appointment.date))

        # Part 2: Auto-cancel old drafts older than 2 days
        cutoff = fields.Datetime.now() - timedelta(days=2)
        stale_drafts = self.search([('state', '=', 'draft'), ('create_date', '<=', cutoff)])
        stale_drafts.write({'state': 'cancelled'})
        for appointment in stale_drafts:
            appointment.message_post(body=_(
                "Automatically cancelled: this draft appointment has expired due to non-confirmation within 2 days."))

    def action_create_invoice(self):
        """Generates patient standalone billing record for Consultation Fee."""
        self.ensure_one()
        invoice = self.env['hospital.invoice'].create({
            'patient_id': self.patient_id.id,
            'source_appointment_id': self.id,
            'invoice_line_ids': [(0, 0, {
                'description': 'Consultation Fee',
                'quantity': 1,
                'unit_price': 0.0,
            })],
        })
        return {
            'type': 'ir.actions.act_window',
            'name': 'Invoice',
            'res_model': 'hospital.invoice',
            'res_id': invoice.id,
            'view_mode': 'form',
        }


