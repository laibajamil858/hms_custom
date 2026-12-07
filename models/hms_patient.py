from dateutil.relativedelta import relativedelta
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class HospitalPatient(models.Model):
    """A patient admitted / registered at the hospital."""
    _name = 'hospital.patient'
    _description = 'Patient'
    _inherit = ['mail.thread']

    # Section 14.7: Links this patient to their system portal login account
    user_id = fields.Many2one('res.users', string='Related Portal User', help="The system user login account for this patient.")
    name = fields.Char(string='Patient Name', required=True)
    patient_code = fields.Char(string='Patient Code', copy=False, readonly=True, default='New')
    dob = fields.Date(string='Date of Birth')
    age = fields.Integer(string='Age', compute='_compute_age', store=True)
    gender = fields.Selection(
        [('male', 'Male'), ('female', 'Female'), ('other', 'Other')],
        string='Gender')
    blood_group = fields.Selection(
        [('a+', 'A+'), ('a-', 'A-'), ('b+', 'B+'), ('b-', 'B-'),
         ('o+', 'O+'), ('o-', 'O-'), ('ab+', 'AB+'), ('ab-', 'AB-')],
        string='Blood Group')
    contact = fields.Char(string='Contact Number')
    doctor_id = fields.Many2one('hospital.doctor', string='Assigned Doctor')

    state = fields.Selection(
        [('draft', 'Draft'), ('admitted', 'Admitted'), ('discharged', 'Discharged')],
        string='Status', default='draft', tracking=True)

    appointment_ids = fields.One2many('hospital.appointment', 'patient_id', string='Appointments')
    prescription_ids = fields.One2many('hospital.prescription', 'patient_id', string='Prescriptions')
    lab_test_ids = fields.One2many('hospital.lab.test', 'patient_id', string='Lab Tests')
    lab_test_count = fields.Integer(string='Lab Test Count', compute='_compute_lab_test_count')

    insurance_provider = fields.Char(string='Insurance Provider')
    policy_number = fields.Char(string='Policy Number')
    coverage_percentage = fields.Float(string='Coverage Percentage', default=0.0, help="0 to 100 percent")
    # Assigned Bed field linking to patient form view
    assigned_bed_id = fields.Many2one('hospital.bed', string='Assigned Bed Info', compute='_compute_assigned_bed', store=True)

    @api.depends('state')
    def _compute_assigned_bed(self):
        for patient in self:
            if patient.state == 'admitted':
                # Automatic database framework match checking
                bed = self.env['hospital.bed'].search([('patient_id', '=', patient.id)], limit=1)
                patient.assigned_bed_id = bed.id if bed else False
            else:
                patient.assigned_bed_id = False


    @api.depends('dob')
    def _compute_age(self):
        today = fields.Date.context_today(self)
        for patient in self:
            if patient.dob:
                patient.age = relativedelta(today, patient.dob).years
            else:
                patient.age = 0


    @api.depends('lab_test_ids')
    def _compute_lab_test_count(self):
        for patient in self:
            patient.lab_test_count = len(patient.lab_test_ids)


    @api.model
    def create(self, vals):
        """Assign the sequence-based patient_code when creating a new patient."""
        if vals.get('patient_code', 'New') == 'New':
            vals['patient_code'] = self.env['ir.sequence'].next_by_code(
                'hospital.patient') or 'New'
        return super(HospitalPatient, self).create(vals)

    def action_admit(self):
        """Move patient from Draft -> Admitted and assign an empty bed automatically."""
        for patient in self:
            free_bed = self.env['hospital.bed'].search([('is_occupied', '=', False)], limit=1)
            if not free_bed:
                raise ValidationError(_("No empty beds available in the hospital to admit this patient!"))

            # Code execution must happen ONLY when free_bed is found successfully
            free_bed.write({
                'is_occupied': True,
                'patient_id': patient.id
            })
            patient.state = 'admitted'

    def action_open_discharge_wizard(self):
        """Open the Discharge Patient wizard """
        self.ensure_one()
        return {
            'name': 'Discharge Patient',
            'type': 'ir.actions.act_window',
            'res_model': 'hospital.discharge.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_patient_id': self.id},
        }


    def action_view_lab_tests(self):
        """Smart button action: open this patient's lab tests."""
        self.ensure_one()
        return {
            'name': 'Lab Tests',
            'type': 'ir.actions.act_window',
            'res_model': 'hospital.lab.test',
            'view_mode': 'tree,form',
            'domain': [('patient_id', '=', self.id)],
        }
