# News Application

## Overview

This project is a multi-app Django news platform that supports role-based publishing workflows for **readers**, **journalists**, and **editors**. It includes article creation and review, newsletters, publishers, subscriptions, browser-based dashboards, REST API endpoints, JWT authentication, and an X/Twitter publishing integration.

The application is structured so that journalists can draft content, editors can review and approve it, and readers can browse approved content and subscribe to journalists or newsletters.

## Core Features

### User Roles

The project uses a custom user model with role-based behavior. The main roles are:

- **Reader**
- **Journalist**
- **Editor**

These roles determine which dashboard, views, and management features a user can access.

### Articles

Articles are a central part of the system. The application supports:

- article creation by journalists,
- article editing by journalists before approval,
- article review and approval by editors,
- article deletion by authorized users,
- reader-facing article lists and detail views,
- subscription-based article access in the API.

New articles are created as **unapproved** and must pass through editorial review before being treated as published content.

### Newsletters

The application allows journalists and editors to create and manage newsletters. Readers can view newsletters and see approved articles linked to them.

### Publishers

The project includes publisher-related functionality, allowing editorial workflows to be grouped around publishing organizations and their assigned editors.

### Subscriptions

Readers can subscribe to:

- journalists,
- newsletters.

These subscriptions influence both the browser experience and the API results for subscribed content.

## Browser-Based Application Flow

### Registration and Authentication

Users can register through the web interface and are assigned to role-based groups. After login, they are redirected to a dashboard appropriate for their role.

### Role Dashboards

- **Reader dashboard**: browse approved articles
- **Journalist dashboard**: manage articles and newsletters
- **Editor dashboard**: review and manage editorial content

### Reader Experience

Readers can:

- browse approved articles,
- read article details,
- subscribe to journalists,
- view newsletters,
- access content connected to their subscriptions.

### Journalist Experience

Journalists can:

- create new articles,
- edit unapproved articles,
- delete unapproved articles,
- create and manage newsletters.

### Editor Experience

Editors can:

- view articles within their editorial scope,
- edit and review articles,
- approve articles,
- delete eligible articles,
- create and manage newsletters.

## API Integration

The project includes REST API support using Django REST Framework.

### Authentication

The API is configured to use **JWT authentication** by default.

Two JWT endpoints are exposed:

- `api/token/`
- `api/token/refresh/`

These are used to obtain and refresh access tokens for authenticated API access.

### Article API

The articles API includes endpoints for:

- listing approved articles,
- creating articles as a journalist,
- retrieving article details,
- updating or deleting articles with permission checks,
- listing articles available through subscriptions.

The API uses serializer switching and permission logic to distinguish between read and write operations.

### Subscription-Aware API Behavior

The subscribed article API combines content from:

- journalist subscriptions,
- newsletter subscriptions.

This allows a reader to retrieve only the content relevant to the entities they follow.

## X/Twitter Integration

The project includes a publishing helper in:

- `articles/services/x_publisher.py`

This integration is designed to publish article announcements to **X (formerly Twitter)**.

### How it works

1. An article reaches the point in the workflow where it should be announced.
2. The `post_to_x(article)` helper is called.
3. The helper builds a request payload containing article information.
4. It sends a POST request to the X API.
5. Failures are logged instead of breaking the main application flow.

### Important behavior

- The X integration is designed to be **non-blocking**.
- If publishing fails, the application logs the error and continues.
- This keeps editorial approval workflows from being interrupted by third-party API issues.

### X Configuration in Settings

The Django settings define:

- `X_API_BASE_URL`
- `X_BEARER_TOKEN`

The current settings file includes a placeholder token and notes that environment variables should be used in production.

## Email Configuration

The project uses Django’s console email backend during development:

- `EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'`

This means emails are printed to the console instead of being sent through a live mail server while developing locally.

## Project Structure

Main apps and responsibilities:

- `users` — user model, registration, role-based redirects, dashboards
- `articles` — article models, views, APIs, signals, services
- `newsletters` — newsletter creation and management
- `publishers` — publisher-related editorial structure
- `subscriptions` — reader subscriptions to journalists and newsletters
- `news_app` — project-level settings and URL configuration

Shared templates are located in the top-level `templates/` directory.

## Important Files

- `manage.py` — Django management entry point
- `requirements.txt` — Python dependencies
- `news_app/settings.py` — project configuration
- `news_app/urls.py` — root URL configuration
- `articles/api/views.py` — article-related API endpoints
- `articles/services/x_publisher.py` — X/Twitter publishing integration

## Requirements

This project requires Python 3 and the packages listed in `requirements.txt`.

Install dependencies with:

```bash
pip install -r requirements.txt
```

## Database

The project is configured to use SQLite locally:

- `db.sqlite3`

This makes local setup straightforward without requiring an external database server.

## How to Run

1. Open a terminal.
2. Navigate to the project folder:

```bash
cd "M06T08 – Capstone Project – News Application/news_app"
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Apply migrations if needed:

```bash
python manage.py migrate
```

5. Start the development server:

```bash
python manage.py runserver
```

6. Open the app in your browser.

## Example API Authentication Flow

To obtain a JWT token:

```text
POST /api/token/
```

Use the returned access token in authenticated API requests.

## Notes

- For this cleanup pass, the intended scope is comment/docstring cleanup in **Python files**, comment cleanup in **HTML templates**, and creation of this `README.md`.
- Application logic and behavior were left unchanged.
- The X/Twitter integration should use environment variables for production-ready configuration rather than hard-coded placeholders.