from odoo import api, fields, models
from odoo.exceptions import ValidationError


class HospitalPrescription(models.Model):
    """A prescription issued by a doctor to a patient."""
    _name = 'hospital.prescription'
    _description = 'Prescription'

    patient_id = fields.Many2one('hospital.patient', string='Patient', required=True)
    doctor_id = fields.Many2one('hospital.doctor', string='Doctor', required=True)
    appointment_id = fields.Many2one('hospital.appointment', string='Appointment')
    date = fields.Date(string='Prescription Date', default=fields.Date.context_today)
    medicine_line_ids = fields.One2many('hospital.prescription.line', 'prescription_id', string='Medicines')


    @api.onchange('appointment_id')
    def _onchange_appointment_id(self):
        """When an appointment is picked/autofilled, pull its patient & doctor."""
        if self.appointment_id:
            self.patient_id = self.appointment_id.patient_id
            self.doctor_id = self.appointment_id.doctor_id


    def action_print_prescription(self):
        """'Print' button on the Prescription form -> triggers the Jasper report."""
        self.ensure_one()
        return self.env.ref('hms_custom.action_report_hms_prescription').report_action(self)

    def action_create_invoice(self):
        self.ensure_one()

        # 1. Single-line loop structure to generate medicine command lines
        invoice_lines = [(0, 0, {
            'description': f"Medicine Charges - {line.medicine_id.name if line.medicine_id else line.medicine_name}",
            'quantity': 1.0,
            'unit_price': line.medicine_id.unit_price if line.medicine_id else 0.0,
        }) for line in self.medicine_line_ids]

        # Fallback if no medicine lines exist on the active layout form
        if not invoice_lines:
            invoice_lines.append((0, 0, {
                'description': 'Medicine Charges',
                'quantity': 1.0,
                'unit_price': 0.0,
            }))
            # 2. Create the unified standalone invoice record matching Section 14.2 spec
            invoice = self.env['hospital.invoice'].create({
                'patient_id': self.patient_id.id,
                'source_prescription_id': self.id,
                'invoice_line_ids': invoice_lines,
            })

            # 3. Direct action form view window map layout redirection
            return {
                'name': 'Invoice',
                'type': 'ir.actions.act_window',
                'res_model': 'hospital.invoice',
                'res_id': invoice.id,
                'view_mode': 'form',
                'target': 'current',
            }


class HospitalPrescriptionLine(models.Model):
    """One medicine line inside a prescription."""
    _name = 'hospital.prescription.line'
    _description = 'Prescription Line'

    prescription_id = fields.Many2one('hospital.prescription', string='Prescription', required=True, ondelete='cascade')
    medicine_name = fields.Char(string='Medicine Name (Manual)', required=False)
    medicine_id = fields.Many2one('hospital.medicine', string='Medicine')
    dispensed = fields.Boolean(string='Dispensed', default=False, copy=False)
    dosage = fields.Char(string='Dosage', help="e.g. '1 tablet twice a day'")
    duration_days = fields.Integer(string='Duration (days)')

    @api.onchange('medicine_id')
    def _onchange_medicine_id(self):
        if self.medicine_id:
            self.medicine_name = self.medicine_id.name

    def action_dispense(self):
        """Dispense the medicine line and automatically reduce master pharmacy stock."""
        for line in self:
            # Check if the medicine has already been dispensed to prevent duplicate execution
            if line.dispensed:
                continue

            if line.medicine_id:
                # STRICT INVENTORY CHECK: Prevent dispensing if stock is zero or negative
                if line.medicine_id.stock_qty <= 0:
                    raise ValidationError(
                        f"Out of stock! The medicine '{line.medicine_id.name}' cannot be dispensed."
                    )

                # Automatically decrease master database stock by 1.0 unit
                line.medicine_id.stock_qty -= 1.0

            # Mark the row status as True to hide the dispense action button from the layout grid
            line.dispensed = True

