# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.tests import TransactionCase


class TestDetailedOperations(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.stock_location = cls.env.ref('stock.stock_location_stock')
        cls.customer_location = cls.env.ref('stock.stock_location_customers')
        cls.supplier_location = cls.env.ref('stock.stock_location_suppliers')
        cls.picking_type_in = cls.env.ref('stock.picking_type_in')
        cls.product = cls.env['product.product'].create({
            'name': 'Test Product',
            'is_storable': True,
        })

    def test_action_detailed_operations_domain_includes_new_lines(self):
        """Test that newly created move lines remain visible in detailed operations view.

        This test verifies the fix for the issue where creating a new stock.move.line
        in the detailed operations view would cause it to disappear after refresh or
        when using the "Put in Pack" button.
        """
        # Create a receipt picking
        picking = self.env['stock.picking'].create({
            'picking_type_id': self.picking_type_in.id,
            'location_id': self.supplier_location.id,
            'location_dest_id': self.stock_location.id,
        })

        # Add a move to the picking
        move = self.env['stock.move'].create({
            'name': 'Test Move',
            'product_id': self.product.id,
            'product_uom_qty': 10.0,
            'product_uom': self.product.uom_id.id,
            'picking_id': picking.id,
            'location_id': self.supplier_location.id,
            'location_dest_id': self.stock_location.id,
        })

        picking.action_confirm()
        picking.action_assign()

        # Get the action for detailed operations
        action = picking.action_detailed_operations()

        # Verify the domain uses picking_id instead of static ID list
        self.assertEqual(
            action['domain'],
            [('picking_id', '=', picking.id)],
            "Domain should filter by picking_id to include newly created lines"
        )

        # Get initial move line IDs
        initial_move_line_ids = picking.move_line_ids.ids

        # Create a new move line (simulating user creating one in the detailed operations view)
        new_move_line = self.env['stock.move.line'].create({
            'picking_id': picking.id,
            'product_id': self.product.id,
            'product_uom_id': self.product.uom_id.id,
            'location_id': self.supplier_location.id,
            'location_dest_id': self.stock_location.id,
            'move_id': move.id,
            'quantity': 5.0,
        })

        # Verify the new line is in the picking's move_line_ids
        self.assertIn(new_move_line.id, picking.move_line_ids.ids)

        # Simulate what happens when the view refreshes by re-evaluating the domain
        domain = action['domain']
        filtered_lines = self.env['stock.move.line'].search(domain)

        # Verify that both the original and new move lines are included
        self.assertIn(
            new_move_line.id,
            filtered_lines.ids,
            "Newly created move line should be visible after domain re-evaluation"
        )

        for original_line_id in initial_move_line_ids:
            self.assertIn(
                original_line_id,
                filtered_lines.ids,
                "Original move lines should still be visible"
            )
