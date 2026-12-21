# SS Academy SocialDesk

### Unified Social Media Messaging & Customer Support Dashboard

SS Academy SocialDesk is a Django-based unified messaging and customer support management platform designed to help businesses manage customer conversations, team communication, and support operations from a centralized dashboard.

The platform brings customer conversations into one place and provides role-based access for Admins, Managers, and Staff members. It is designed to simplify customer communication, improve response management, track team performance, and maintain organized customer interaction records.

---

## 🚀 Project Overview

Managing customer messages across multiple social media platforms can become difficult when conversations are spread across different applications.

SS Academy SocialDesk aims to solve this problem by providing a centralized workspace where authorized team members can:

- View and manage customer conversations.
- Send and receive WhatsApp messages.
- Assign conversations to team members.
- Track conversation statuses.
- Monitor customer support performance.
- Manage customer information and interaction history.
- Review customer satisfaction ratings.
- Manage team members according to their roles.

The long-term goal is to support multiple social media messaging platforms through one unified inbox.

---

## ✨ Key Features

### 1. Role-Based Dashboard

The application provides different dashboard experiences based on user roles.

**Admin**
- Access to the main dashboard.
- View and manage all conversations.
- Manage contacts and team members.
- Assign and reassign conversations.
- Monitor team performance.
- View reports and analytics.
- Manage platform integrations and administrative settings.

**Manager**
- View and manage team conversations.
- Assign conversations to staff members.
- Monitor team performance.
- Manage team members within permitted permissions.
- View reports and customer information.
- Manage conversation assignments.

**Staff**
- Access the staff dashboard.
- View customer conversations and message history.
- Reply to eligible conversations.
- View assigned conversation information.
- Close conversations after resolving customer issues.
- View personal activity information.

### 2. Unified Inbox

A centralized inbox designed to manage customer conversations.

Features include:

- Centralized conversation management.
- Customer name and phone number display.
- Platform identification.
- Incoming and outgoing message history.
- Conversation status tracking.
- Conversation assignment information.
- Message sending interface.
- Customer conversation history.

### 3. WhatsApp Integration

The project integrates with the Meta WhatsApp Cloud API.

Current integration capabilities include:

- Sending WhatsApp messages through the API.
- Receiving incoming WhatsApp messages through webhooks.
- Processing incoming text messages.
- Handling supported media message types.
- Receiving message delivery status updates.
- Tracking message statuses such as Sent, Delivered, Read, and Failed.
- Managing WhatsApp customer conversations.
- Processing customer replies and conversation updates.

**Important:** The current development setup uses Meta's WhatsApp Test Number and verified test recipients. Production deployment requires the appropriate Meta Business configuration, a production WhatsApp phone number, and approved message templates where required.

### 4. Conversation Assignment

The platform includes a team-based conversation assignment workflow.

- Admins and Managers can assign conversations to staff members.
- Admins and Managers can reassign conversations when necessary.
- Staff members can view customer conversations.
- Opening a conversation does not automatically assign it.
- The intended staff workflow allows the first eligible staff member to claim an unassigned conversation by replying.
- Staff members cannot reply to conversations assigned to another staff member.
- Conversation assignment information is displayed in the inbox.

### 5. Customer Management

The Contacts section helps organize customer information.

Customer information can include:

- Customer name.
- Phone number.
- Email address.
- Profile picture.
- Messenger PSID, where available.
- Conversation history.
- Total conversation information.
- Message interaction information.

### 6. Conversation Management

Conversations can be managed through different statuses.

- Open conversations.
- Closed conversations.
- Assigned conversations.
- Resolved conversations.

The system also tracks resolution-related information, including the staff member who resolved a conversation and the resolution time.

### 7. Customer Satisfaction & Ratings

The application includes a customer feedback workflow.

- Customers can receive a rating request after a conversation is closed.
- Customers can provide a rating from 1 to 5.
- Customer ratings are stored in the database.
- Satisfaction information can be used in performance reporting.

### 8. Team Performance

The dashboard is designed to help administrators and managers monitor customer support performance.

Performance metrics include:

- Handled conversations.
- Resolved conversations.
- Average first response time.
- Customer satisfaction rate.
- Staff activity and performance.

### 9. Reports & Analytics

The reporting section provides insights into customer support operations.

The reporting system is designed to analyze:

- Conversation activity.
- Incoming and outgoing messages.
- Platform-wise communication.
- Team performance.
- Resolution activity.
- Customer satisfaction.

### 10. Authentication & API Security

The backend uses Django REST Framework and JWT-based authentication.

Authentication endpoints:

- `POST /api/token/`
- `POST /api/token/refresh/`

Protected API endpoints require appropriate authentication and permissions.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Web application framework |
| Django REST Framework | REST API development |
| Simple JWT | Token-based authentication |
| JavaScript | Frontend interactions and API communication |
| HTML5 | Dashboard structure |
| CSS3 | Dashboard styling |
| Meta WhatsApp Cloud API | WhatsApp messaging |
| Meta Webhooks | Incoming messages and delivery status events |
| SQLite / Configured Database | Data persistence |
| ngrok | Local webhook testing |

---

## 🏗️ Application Architecture

The application follows a Django-based backend architecture.

```text
SS Academy SocialDesk
│
├── Frontend
│   ├── Admin Dashboard
│   ├── Manager Dashboard
│   └── Staff Dashboard
│
├── Django Backend
│   ├── Authentication
│   ├── User & Role Management
│   ├── Customer Management
│   ├── Conversation Management
│   ├── Message Management
│   ├── Team Management
│   ├── Customer Ratings
│   └── Reporting & Analytics
│
├── REST API
│   ├── JWT Authentication
│   ├── Conversation APIs
│   ├── Team Member APIs
│   ├── Customer APIs
│   └── Message APIs
│
└── External Integrations
    ├── WhatsApp Cloud API
    ├── WhatsApp Webhooks
    ├── Messenger (Future Integration)
    └── Instagram (Future Integration)
```

---

## 📁 Project Structure

The main application is organized around the Django project and its messaging application.

```text
SSM/
│
├── manage.py
│
├── socialm/
│   ├── settings.py
│   ├── urls.py
│   └── ...
│
├── messaging/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── serializers.py
│   ├── ...
│   │
│   ├── templates/
│   │   └── messaging/
│   │       ├── manager_dashboard.html
│   │       └── ...
│   │
│   └── ...
│
├── .env
├── .gitignore
└── requirements.txt
```

*The structure above shows the main project organization; additional files and modules may exist in the actual repository.*

---

## ⚙️ Installation & Setup

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/ss-academy-socialdesk.git
```

```bash
cd ss-academy-socialdesk
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment.

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

Example:

```env
SECRET_KEY=your_django_secret_key
DEBUG=True

WHATSAPP_ACCESS_TOKEN=your_meta_access_token
WHATSAPP_PHONE_NUMBER_ID=your_phone_number_id
WHATSAPP_BUSINESS_ACCOUNT_ID=your_business_account_id
WHATSAPP_VERIFY_TOKEN=your_webhook_verify_token
```

Use your own credentials. Never commit real API tokens, passwords, or secret keys to GitHub.

### 5. Apply Database Migrations

```bash
python manage.py makemigrations
```

```bash
python manage.py migrate
```

### 6. Create an Administrator

```bash
python manage.py createsuperuser
```

### 7. Run the Development Server

```bash
python manage.py runserver
```

Open the application:

```text
http://127.0.0.1:8000/
```

---

## 🔌 API Endpoints

The following are the main API endpoints used by the application.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/token/` | Obtain JWT access and refresh tokens |
| POST | `/api/token/refresh/` | Refresh JWT access token |
| GET | `/api/conversations/` | Retrieve conversations |
| GET | `/api/team-members/` | Retrieve team members (permission-dependent) |
| GET | `/api/customer-ratings/` | Retrieve customer ratings |
| GET | `/api/whatsapp-recipients/` | Retrieve available WhatsApp recipients |
| POST | `/api/send-whatsapp/` | Send a WhatsApp message |
| POST | `/api/send/messenger/` | Messenger message endpoint |
| GET/POST | `/webhook/whatsapp/` | WhatsApp webhook verification and events |
| GET/POST | `/webhook/messenger/` | Messenger webhook endpoint |

*Actual permissions, supported request parameters, and response formats depend on the implemented API views and serializers.*

---

## 📲 WhatsApp Integration Setup

The application uses Meta's WhatsApp Cloud API.

General integration requirements:

1. Create a Meta Developer application.
2. Configure WhatsApp in the application.
3. Obtain the required access token.
4. Configure the WhatsApp Phone Number ID.
5. Configure the WhatsApp Business Account ID.
6. Set up the webhook callback URL.
7. Subscribe to the required webhook events.
8. Add and verify test recipient numbers when using a Meta Test Number.

### Webhook URL

```text
https://your-domain.com/webhook/whatsapp/
```

For local development, a public HTTPS tunnel such as ngrok can be used.

### WhatsApp Messaging Rules

WhatsApp messaging is subject to Meta's messaging policies.

- Free-form messages are generally permitted within the 24-hour customer service window after a customer message.
- Outside this window, an approved message template is required.
- Meta may reject messages for invalid recipients, messaging restrictions, or other API errors.
- Delivery status must be checked through the relevant WhatsApp webhook events.

---

## 🔐 Security Considerations

Before deploying this project to production:

- Set `DEBUG=False`.
- Use a secure Django `SECRET_KEY`.
- Keep `.env` out of version
