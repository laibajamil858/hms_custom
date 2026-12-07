from odoo import fields, models, api


class HospitalBed(models.Model):
    """A specific bed inside a hospital ward."""
    _name = 'hospital.bed'
    _description = 'Hospital Bed'

    bed_number = fields.Char(string='Bed Number', required=True)
    ward_id = fields.Many2one('hospital.ward', string='Ward', required=True, ondelete='cascade')
    patient_id = fields.Many2one('hospital.patient', string='Current Patient')
    is_occupied = fields.Boolean(string='Is Occupied', compute='_compute_is_occupied',store=True,default=False)

    @api.depends('patient_id')
    def _compute_is_occupied(self):
        for bed in self:
            if bed.patient_id:
                bed.is_occupied = True
            else:
                bed.is_occupied = False
