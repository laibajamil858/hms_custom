from odoo import api, fields, models
from odoo.exceptions import ValidationError

class HospitalDoctorLeave(models.Model):
    """A doctor's leave/unavailability period (leave, conference, emergency)."""
    _name = 'hospital.doctor.leave'
    _description = 'Doctor Leave'

    doctor_id = fields.Many2one('hospital.doctor', string='Doctor', required=True)
    date_from = fields.Date(string='From', required=True)
    date_to = fields.Date(string='To', required=True)
    reason = fields.Char(string='Reason')
    state = fields.Selection(
        [('draft', 'Draft'), ('approved', 'Approved'), ('rejected', 'Rejected')],
        string='State', default='draft')

    _sql_constraints = [
        ('check_date_range', 'CHECK(date_to >= date_from)',
         'The "To" date must be on or after the "From" date.'),
    ]

    def action_approve(self):
        self.write({'state': 'approved'})

    def action_reject(self):
        self.write({'state': 'rejected'})
