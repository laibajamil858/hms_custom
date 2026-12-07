from odoo import fields, models, api

class HospitalDoctorAvailability(models.Model):
    """One weekly availability slot for a doctor (e.g. Monday 09:00-13:00)."""
    _name = 'hospital.doctor.availability'
    _description = 'Doctor Weekly Availability'

    DAYS = [
        ('0', 'Monday'),
        ('1', 'Tuesday'),
        ('2', 'Wednesday'),
        ('3', 'Thursday'),
        ('4', 'Friday'),
        ('5', 'Saturday'),
        ('6', 'Sunday'),
    ]

    doctor_id = fields.Many2one('hospital.doctor', string='Doctor', required=True, ondelete='cascade')
    day_of_week = fields.Selection(DAYS, string='Day of Week', required=True)
    time_from = fields.Float(string='Available From', widget='float_time', required=True)
    time_to = fields.Float(string='Available To', widget='float_time', required=True)
    is_active = fields.Boolean(string='Active', default=True)
    #new
    shift_type = fields.Selection([
        ('morning', 'Morning'),
        ('evening', 'Evening'),
        ('night', 'Night')
    ], string='Shift Type')

