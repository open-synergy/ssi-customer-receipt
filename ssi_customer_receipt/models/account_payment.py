# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, models
from odoo.exceptions import UserError


class AccountPayment(models.Model):
    # Extension of ``account.payment`` (not a model definition).
    #
    # Lets a customer receipt post to a destination account that is not
    # receivable/payable (e.g. a revenue account) while keeping it a customer
    # receipt. Core only treats receivable/payable lines as the counterpart
    # and flips ``partner_type`` to ``supplier`` otherwise. The extension is
    # inherited by ``customer_receipt`` because Odoo rebuilds derived models.
    _inherit = "account.payment"

    def _is_customer_receipt(self):
        """Tell whether the payment is a customer receipt.

        The condition is identical to the ``customer_receipt`` global rule,
        since no other marker distinguishes a customer receipt.

        :return: True for inbound, customer, non internal-transfer payment.
        :rtype: bool
        """
        self.ensure_one()
        return (
            self.payment_type == "inbound"
            and self.partner_type == "customer"
            and not self.is_internal_transfer
        )

    def _is_receipt_eligible(self):
        """Tell whether the extension must handle this payment.

        Payments whose journal entry was merged with a bank statement line
        are skipped, mirroring core which skips their synchronization.

        :return: True for a customer receipt not merged with a statement.
        :rtype: bool
        """
        self.ensure_one()
        return not self.move_id.statement_line_id and self._is_customer_receipt()

    def _seek_for_lines(self):
        """Classify journal items, accepting a non-receivable counterpart.

        When a customer receipt has no counterpart line, the write-off lines
        posted on the destination account become the counterpart lines.

        :return: (liquidity_lines, counterpart_lines, writeoff_lines)
        :rtype: tuple
        """
        liquidity_lines, counterpart_lines, writeoff_lines = super()._seek_for_lines()
        if counterpart_lines or not writeoff_lines or not self._is_receipt_eligible():
            return liquidity_lines, counterpart_lines, writeoff_lines
        account = self.destination_account_id
        moved_lines = writeoff_lines.filtered(lambda line: line.account_id == account)
        return (
            liquidity_lines,
            counterpart_lines + moved_lines,
            writeoff_lines - moved_lines,
        )

    def _check_receipt_destination_account(self):
        """Reject a destination account equal to a journal liquidity account.

        :raises UserError: when the destination account is one of the
            default, outstanding debit or outstanding credit accounts of
            the journal.
        """
        self.ensure_one()
        journal = self.journal_id
        forbidden = (
            journal.default_account_id
            | journal.payment_debit_account_id
            | journal.payment_credit_account_id
        )
        if self.destination_account_id and self.destination_account_id in forbidden:
            error_message = _(
                """
Context: Post customer receipt
Database ID: %s
Problem: Destination account %s is a liquidity account of journal %s
Solution: Choose an account other than the liquidity accounts of the journal
"""
                % (
                    self.id,
                    self.destination_account_id.display_name,
                    journal.display_name,
                )
            )
            raise UserError(error_message)

    def _synchronize_from_moves(self, changed_fields):
        """Keep a customer receipt a customer receipt after synchronization.

        Rejects liquidity destination accounts before core runs, and restores
        ``partner_type`` and ``destination_account_id`` after core turned a
        non-receivable counterpart into a supplier payment.

        :param set changed_fields: Names of the modified account.move fields.
        """
        if self._context.get("skip_account_move_synchronization"):
            return super()._synchronize_from_moves(changed_fields)
        eligible = self.filtered(lambda pay: pay._is_receipt_eligible())
        if "line_ids" in changed_fields:
            for pay in eligible:
                pay._check_receipt_destination_account()
        non_receivable = {
            pay: pay.destination_account_id
            for pay in eligible
            if pay.destination_account_id
            and pay.destination_account_id.internal_type
            not in ("receivable", "payable")
        }
        res = super()._synchronize_from_moves(changed_fields)
        for pay, account in non_receivable.items():
            if pay.partner_type != "customer":
                pay.with_context(skip_account_move_synchronization=True).write(
                    {"partner_type": "customer", "destination_account_id": account.id}
                )
        return res
