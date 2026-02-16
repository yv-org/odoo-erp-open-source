import { Component, useState, useEffect } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";
import { usePos } from "@point_of_sale/app/hooks/pos_hook";
import { useService } from "@web/core/utils/hooks";
import { Input } from "@point_of_sale/app/components/inputs/input/input";

export class MpesaTransactionPopup extends Component {
    static components = { Dialog, Input };
    static template = "pos_safaricom.MpesaTransactionPopup";
    static props = {
        close: Function,
        getPayload: Function,
        qrCode: { type: String, optional: true },
    };

    setup() {
        this.pos = usePos();
        this.state = useState({
            transactions: [],
            allTransactions: [],
            showQrCode: false,
            searchQuery: "",
        });
        this.ui = useService("ui");
        this.tx = null;
        useEffect(
            () => {
                this.updateTransactions();
            },
            () => [this.pos.lipaLastNotificationTime]
        );
    }

    async updateTransactions() {
        const records = await this.pos.data.searchRead("transaction.lipa.na.mpesa", []);
        if (records.length > 0) {
            const transactions = records
                .map((r) => ({
                    id: r.id,
                    name: r.name,
                    phone: r.number,
                    amount: r.amount,
                    received_at: r.received_at,
                }))
                .reverse();
            this.state.allTransactions = transactions;
            this.state.transactions = transactions;
            // Reapply search filter if there's a search query
            if (this.state.searchQuery) {
                this.searchInTransactions(this.state.searchQuery);
            }
        }
    }

    confirm(tx) {
        this.props.getPayload(tx);
        this.props.close();
    }

    cancel() {
        this.props.close();
    }

    toggleQrCode() {
        this.state.showQrCode = !this.state.showQrCode;
    }

    searchInTransactions(search) {
        this.state.searchQuery = search;
        if (!search) {
            this.state.transactions = this.state.allTransactions;
        } else {
            this.state.transactions = this.state.allTransactions.filter(
                (transaction) =>
                    transaction.name.toLowerCase().includes(search.toLowerCase()) ||
                    transaction.phone.toLowerCase().includes(search.toLowerCase())
            );
        }
    }
}
