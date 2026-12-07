from odoo import api, fields, models


class HospitalDoctor(models.Model):
    """A doctor working at the hospital."""
    _name = 'hospital.doctor'
    _description = 'Doctor'

    name = fields.Char(string='Doctor Name', required=True)
    doctor_code = fields.Char(string='Doctor Code', copy=False, readonly=True, default='New')
    specialization = fields.Char(string='Specialization')
    department_id = fields.Many2one('hospital.department', string='Department')
    contact = fields.Char(string='Contact Number')
    user_id = fields.Many2one('res.users', string='Related User',help='Login user linked to this doctor, used by the '
                                    'record rule that restricts a doctor to their '
                                    'own records.')

    availability_ids = fields.One2many('hospital.doctor.availability', 'doctor_id', string='Weekly Availability')

    appointment_ids = fields.One2many('hospital.appointment', 'doctor_id', string='Appointments')
    appointment_count = fields.Integer(string='Appointment Count', compute='_compute_appointment_count')

    patient_ids = fields.One2many('hospital.patient', 'doctor_id', string='Patients')
    patient_count = fields.Integer(string='Patient Count', compute='_compute_patient_count')

    @api.depends('appointment_ids')
    def _compute_appointment_count(self):
        for doctor in self:
            doctor.appointment_count = len(doctor.appointment_ids)

    @api.depends('patient_ids')
    def _compute_patient_count(self):
        for doctor in self:
            doctor.patient_count = len(doctor.patient_ids)

    @api.model
    def create(self, vals):
        """Assign the sequence-based doctor_code when creating a new doctor."""
        if vals.get('doctor_code', 'New') == 'New':
            vals['doctor_code'] = self.env['ir.sequence'].next_by_code(
                'hospital.doctor') or 'New'
        return super(HospitalDoctor, self).create(vals)

    def action_view_appointments(self):
        """Smart button action: open this doctor's appointments."""
        self.ensure_one()
        return {
            'name': 'Appointments',
            'type': 'ir.actions.act_window',
            'res_model': 'hospital.appointment',
            'view_mode': 'tree,form,calendar',
            'domain': [('doctor_id', '=', self.id)],
        }

    def action_view_patients(self):
        """Smart button action: open this doctor's patients."""
        self.ensure_one()
        return {
            'name': 'Patients',
            'type': 'ir.actions.act_window',
            'res_model': 'hospital.patient',
            'view_mode': 'tree,form',
            'domain': [('doctor_id', '=', self.id)],
        }
