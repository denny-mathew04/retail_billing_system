# Retail Billing System

A complete retail billing and inventory management application built using Django. The application provides two distinct operational flows within a beautiful dark-glassmorphic UI: 
- **Admin Dashboard:** For store owners to manage product inventory and monitor orders.
- **User Dashboard:** For customers to browse products, add them to a shopping cart, and place orders with generating invoices.

## Features

- **Dual Access System:**
  - **Admin Access:** Admins have the ability to Add, Edit, and Delete products, as well as view the 10 most recent orders.
  - **User Access:** Users can explore available products, manage their cart, and checkout.
- **E-commerce Capabilities:**
  - Full shopping cart implementation using sessions.
  - Generates detailed, printable invoices upon checkout.
- **Modern UI:** Built using Bootstrap 5 and customized with a premium glassmorphism dark aesthetic, animated product cards, and responsive layouts.
- **Secure Authentication:** Separated login mechanisms verifying user vs admin status to restrict panel accesses.

## Tech Stack
- **Backend:** Python / Django 5.2.1
- **Database:** SQLite3
- **Frontend:** HTML5, CSS3 with Bootstrap 5
- **Icons**: Flaticon / Emojis

## Getting Started

### Prerequisites
- Python 3.8+ (Make sure `django` is installed)
- Pip

### Installation

1. Copy or clone the repository to your local machine.
2. Ensure you are in the `retail_billing` directory where `manage.py` is present.
3. Apply database migrations (if they haven't been applied):
```bash
python manage.py migrate
```

### Running the server

To launch the Django development server, run:
```bash
python manage.py runserver
```

Then visit [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

## Project Structure

- `core/`: The main Django app containing models, views, and urls.
- `core/models.py`: Defines the `Product`, `Order`, and `OrderItem` schemas.
- `core/views.py`: Contains the logic for the dual dashboard mapping, cart interactions, and auth logic.
- `templates/core/`: Contains all HTML template files utilizing Django's template language and glassmorphic styling (e.g. `base.html`, `login.html`, `admin_dashboard.html`).

---
*Built as a fully-featured, ready-to-deploy retail management system.*
