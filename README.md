# ENSAO Payment Module (Odoo 17)

Custom Odoo 17 module developed for ENSAO to manage internal payment workflows, including payment requests, validations, payment posting, and PDF receipt generation.

---

# Project Overview

The `ensao_payment` module was designed to digitalize and automate administrative payment management processes such as:

- Mission payments
- Vacation payments
- Internal financial requests

The system improves:

- Traceability
- Workflow management
- Validation control
- Payment receipt archiving

---

# Main Features

## Payment Request Management

- Create payment requests
- Add mission/vacation lines
- Automatic total amount calculation
- Workflow validation process

## Payment Management

- Generate payments linked to requests
- Prevent duplicate posted payments
- Post / Cancel / Reset payment states

## PDF Receipt Generation

- Generate printable payment receipts
- QWeb PDF reports
- Receipt available only for posted payments

## Security & Roles

Role-based access management:

- Requester
- Finance Department
- Administrator

---

# Workflow

## Payment Request

1. Create request
2. Add payment lines
3. Submit request
4. Financial approval

## Payment

1. Create payment from approved request
2. Post payment
3. Generate PDF receipt

---

# Technologies Used

- Odoo 17
- Python
- XML
- PostgreSQL
- QWeb Reports
- wkhtmltopdf

---

# Project Structure

```bash
ensao_payment/
│
├── models/
│   ├── payment_request.py
│   └── ensao_payment.py
│
├── views/
│   ├── payment_request_views.xml
│   ├── ensao_payment_views.xml
│   ├── menu.xml
│   └── data/
│       └── sequence.xml
│
├── report/
│   ├── ensao_payment_receipt_report.xml
│   └── ensao_payment_receipt_template.xml
│
├── security/
│   └── security.xml
│
└── __manifest__.py
```

---

# Business Rules

- A payment request must contain:
  - requester
  - request date
  - request type

- `total_amount` is automatically calculated from lines

- A posted payment is unique per request

- PDF receipts are available only when payment status is `Posted`

---

# User Roles

| Role | Permissions |
|---|---|
| Requester | Create and manage requests |
| Finance | Validate requests, post payments, print receipts |
| Administrator | Full access and configuration |

---

# Installation

## Clone Repository

```bash
git clone https://github.com/Bouchra777/ensao-payment-odoo-module.git
```

## Install Module

1. Move module into Odoo custom addons
2. Restart Odoo server
3. Update Apps List
4. Install `ensao_payment`

---

# Academic Context

Developed as an academic ERP/Odoo project for ENSAO (École Nationale des Sciences Appliquées d’Oujda).

---

# Author

**Bouchra El Kharrati**  
MGSI4 — ENSAO

---

# License

Educational and academic use only.
