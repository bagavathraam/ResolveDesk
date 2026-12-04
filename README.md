# ResolveDesk – AI-Assisted Customer Support and Ticket Management System

ResolveDesk is a Django-based customer support and ticket management platform designed to streamline customer queries, ticket assignments, issue tracking, and resolution workflows.

The system provides role-based access for customers, support agents, and administrators, along with REST APIs, SLA monitoring, automated email notifications, and AI-assisted ticket categorization.

## Key Features

### 1. User Management
- Customer, Agent, and Admin roles.
- User authentication and authorization.
- Role-based access control.

### 2. Ticket Management
- Create and manage support tickets.
- Assign tickets to support agents.
- Update ticket status and priority.
- Search, filter, and paginate tickets.
- Ticket comments and communication history.

### 3. AI-Assisted Categorization
- Automatically categorize support tickets.
- Machine learning using TF-IDF and Logistic Regression.
- Categories include Technical, Billing, Account, Service Request, and General.

### 4. SLA Monitoring
- Priority-based SLA deadlines.
- Automatic SLA breach tracking.
- Upcoming deadline reminders.
- Automated email notifications.

### 5. REST API
- Django REST Framework integration.
- Ticket creation, retrieval, updating, and deletion.
- Role-based API permissions.
- Pagination, filtering, and search.
- Ticket comments and status history APIs.

### 6. API Documentation
- Swagger UI documentation.
- ReDoc documentation.
- OpenAPI schema generation using drf-spectacular.

### 7. Dashboard and Analytics
- Customer dashboard.
- Agent dashboard.
- Admin dashboard.
- Ticket status and SLA performance tracking.

## Technologies Used

| Category | Technologies |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, Bootstrap, JavaScript |
| Database | SQLite |
| REST API | Django REST Framework |
| API Documentation | Swagger, ReDoc, drf-spectacular |
| Machine Learning | Scikit-learn |
| Authentication | Django Authentication |
| Email | Gmail SMTP |
| Version Control | Git, GitHub |

## Project Structure

```text
ResolveDesk/
│
├── accounts/
│   ├── migrations/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   └── urls.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── tickets/
│   ├── migrations/
│   ├── management/
│   ├── templates/
│   ├── ai_categorizer.py
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── tests.py
│   └── urls.py
│
├── manage.py
├── run_sla_notifications.bat
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/bagavathraam/ResolveDesk.git
cd ResolveDesk
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

Install the required packages used by the project:

```bash
pip install django djangorestframework drf-spectacular scikit-learn
```

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Run the development server

```bash
python manage.py runserver
```

Open the application:

```text
http://127.0.0.1:8000/
```

## API Documentation

Once the development server is running:

- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- ReDoc: `http://127.0.0.1:8000/api/redoc/`
- OpenAPI Schema: `http://127.0.0.1:8000/api/schema/`

## Testing

Run the Django test suite:

```bash
python manage.py test
```

## Future Enhancements

- Real-time ticket updates.
- Advanced AI-based ticket classification.
- Enhanced analytics and reporting.
- Cloud deployment.
- Improved notification management.

## Author

**Bagavath Raam**

GitHub: https://github.com/bagavathraam