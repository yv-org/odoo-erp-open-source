import { Store } from "@mail/core/common/store_service";

import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";

/** @type {import("models").Store} */
const StorePatch = {
    setup() {
        super.setup(...arguments);
    },
    async _handleClickOnRecord(ev, model, id, thread) {
        if (id && model === "res.partner") {
            const employee_id = await this.env.services.orm.read(
                "res.partner",
                [id],
                ["employee_ids"]
            ).then(([partner]) => partner.employee_ids[0]);
            if (employee_id) {
                ev.preventDefault();
                this.env.services.action.doAction({
                    type: "ir.actions.act_window",
                    res_model: "hr.employee",
                    views: [[false, "form"]],
                    res_id: employee_id,
                })
                return;
            }
        }
        return super._handleClickOnRecord(...arguments);
    },
};
patch(Store.prototype, StorePatch);
