import { registry } from "@web/core/registry";

registry.category("web_tour.tours").add("test_basic_sale_flow_with_minimal_access_rights", {
    steps: () => [
        {
            trigger: ".o_menuitem[href='/odoo/sales']",
            run: "click",
        },
        {
            content: "Check that at least one quotation is present in the view",
            trigger: ".o_sale_onboarding_list_view .o_data_row",
        },
        {
            trigger: ".o_list_button_add",
            run: "click",
        },
        {
            trigger: ".o_input[id=partner_id_0]",
            run: "edit partner_a",
        },
        {
            trigger: ".dropdown-item:contains(partner_a)",
            run: "click",
        },
        {
            trigger: ".o_field_x2many_list_row_add > a",
            run: "click",
        },
        {
            trigger: ".o_data_row .o_input",
            run: "edit Test Product",
        },
        {
            trigger: ".dropdown-item:contains('Test Product')",
            run: "click",
        },
        {
            trigger: ".o_data_cell[name=price_unit]",
            run: "click",
        },
        {
            trigger: ".o_data_cell[name=price_unit] .o_input",
            run: "edit 3",
        },
        {
            trigger: "button[name=action_confirm]",
            run: "click",
        },
        {
            trigger: ".o_statusbar_status .o_arrow_button_current:contains(Sales Order)",
        },
        {
            trigger: "button[id=create_invoice]",
            run: "click",
        },
        {
            trigger: ".modal-content button[id=create_invoice_open]",
            run: "click",
        },
        {
            content: "Check that we are in the invoice form view",
            trigger: ".o_statusbar_status:contains(Posted) .o_arrow_button_current:contains(Draft)",
        },
        {
            content: "Check that the invoice is linked to the sale order",
            trigger: "button[name=action_view_source_sale_orders] .o_stat_value:contains(1)",
        },
    ],
});
