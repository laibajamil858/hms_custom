from odoo import fields, models


class HospitalDischargeWizard(models.TransientModel):
    """Popup wizard used to discharge an admitted patient."""
    _name = 'hospital.discharge.wizard'
    _description = 'Discharge Patient Wizard'

    patient_id = fields.Many2one('hospital.patient', string='Patient', required=True)
    discharge_date = fields.Date(string='Discharge Date', default=fields.Date.context_today, required=True)
    remarks = fields.Text(string='Remarks')

    def action_confirm_discharge(self):
        """Set the patient's state to discharged and log a chatter note."""
        self.ensure_one()

        # NEW ADDITION FOR SECTION 14.5: Find the bed occupied by this patient and free it
        assigned_bed = self.env['hospital.bed'].search([('patient_id', '=', self.patient_id.id)], limit=1)
        if assigned_bed:
            assigned_bed.write({
                'is_occupied': False,
                'patient_id': False
            })

        self.patient_id.write({'state': 'discharged'})
        self.patient_id.message_post(
            body="Patient discharged on %s.<br/>Remarks: %s" % (
                self.discharge_date, self.remarks or '-'))
        return {'type': 'ir.actions.act_window_close'}
