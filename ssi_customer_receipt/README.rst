.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

================
Customer Receipt
================

This module provides a dedicated model ``customer_receipt`` that exposes
**only** customer receipts (inbound payments from customers) while reusing the
physical ``account_payment`` table and inheriting every method of
``account.payment``. Having a dedicated model makes it possible to target access
rights and record rules to customer receipts independently from vendor payments.


Work Instruction
================

* `Create Customer Receipt <docs/customer_receipt/01-create.html>`_
* `Edit Customer Receipt <docs/customer_receipt/02-edit.html>`_
* `Confirm Customer Receipt <docs/customer_receipt/04-confirm.html>`_
* `Cancel Customer Receipt <docs/customer_receipt/10-cancel.html>`_
* `Reset to Draft Customer Receipt <docs/customer_receipt/12-restart.html>`_
* `Print Customer Receipt <docs/customer_receipt/14-print.html>`_
* `Reload Template Policy — Customer Receipt <docs/customer_receipt/15-reload-template-policy.html>`_


Installation
============

To install this module, you need to:

1.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-customer-receipt
2.  Add the path to this repository in your configuration (addons-path)
3.  Update the module list (Must be on developer mode)
4.  Go to menu *Apps -> Apps -> Main Apps*
5.  Search For *Customer Receipt*
6.  Install the module


Usage
=====

A customer receipt can be posted to a destination account that is not a
receivable/payable account, for example a revenue account for donations.
Set *Destination Account* on the customer receipt and confirm it. The
journal entry is debited on the outstanding receipts account of the journal
and credited on the destination account. The record stays a customer receipt.

The destination account must not be a liquidity account of the journal itself
(its default account or its outstanding receipts/payments accounts).

Such a receipt is matched with a bank statement line like any other payment,
either with the bank reconciliation widget or by reconciling the statement
line with the outstanding receipts line. Because a revenue account is not
reconcilable, the *Reconciled* flag is already set after posting. The bank
status is carried by the *Matched* flag.

Vendor payments are not affected and still require a receivable/payable
account.


Bug Tracker
===========

Bugs are tracked on `GitHub Issues
<https://github.com/open-synergy/ssi-customer-receipt/issues>`_. In case of trouble, please
check there if your issue has already been reported. If you spotted it first,
help us smash it by providing detailed and welcomed feedback.


Credits
=======

Contributors
------------

* Andhitia Rama <andhitia.r@gmail.com>

Maintainer
----------

.. image:: https://simetri-sinergi.id/logo.png
   :alt: PT. Simetri Sinergi Indonesia
   :target: https://simetri-sinergi.id

This module is maintained by the PT. Simetri Sinergi Indonesia.
