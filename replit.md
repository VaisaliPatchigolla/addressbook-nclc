# Address Book Application - Project Documentation

## Overview
Full-stack Address Book web application built with Flask and PostgreSQL. Features user authentication, role-based access control (User/Admin), comprehensive contact management with 16 fields, and group organization capabilities.

## Current State
- **Status**: ✅ Complete and Running
- **Version**: 1.0
- **Last Updated**: November 4, 2025
- **Framework**: Flask (Python)
- **Database**: PostgreSQL (Replit)
- **Frontend**: Bootstrap 5 + Jinja2

## Recent Changes
- **Nov 4, 2025**: Initial implementation complete
  - Created database schema with 4 tables (login, addresses, groups, address_to_groups)
  - Implemented user authentication with bcrypt password hashing
  - Built role-based access control (User and Admin roles)
  - Created CRUD operations for addresses with 16 fields
  - Implemented group management system
  - Added many-to-many relationship for address-to-group assignments
  - Built responsive Bootstrap UI with 8 templates
  - Added sample data for testing

## Project Architecture

### Backend Structure
- **app.py**: Main Flask application with all routes and business logic
- **db_config.py**: PostgreSQL connection management
- **init_db.py**: Database initialization script with schema and sample data

### Frontend Structure
- **templates/**: Jinja2 HTML templates
  - base.html: Base template with navigation
  - login.html, register.html: Authentication pages
  - dashboard.html: Main contact view for users/admins
  - add_address.html, edit_address.html: Contact forms
  - groups.html, assign_group.html: Admin group management
- **static/css/style.css**: Custom CSS styling

### Database Schema
1. **login**: User accounts (login_id, username, password, email, role, created_at, last_login, status)
2. **addresses**: Contact information with 16 fields (address_id, user_id, full_name, phone, email, company, department, job_title, street, city, state, zip, country, facebook_link, instagram_link, linkedin_link, nickname, notes, created_at, updated_at)
3. **groups**: Contact groups (group_id, group_name, description, created_at)
4. **address_to_groups**: Many-to-many linking table (id, address_id, group_id, added_at)

## Key Features Implemented

### Authentication & Security
- Secure user registration with email validation
- Bcrypt password hashing
- Session-based authentication with Flask-Session
- Role-based access control (User/Admin)
- SQL injection prevention via parameterized queries
- Access control: users can only modify their own contacts

### User Features
- Create, read, update, delete contacts
- 16 comprehensive address fields per contact
- Assign contacts to multiple groups
- Personal dashboard with card-based contact view
- Social media link integration

### Admin Features
- View all contacts across all users
- Create, edit, delete groups
- Assign any contact to groups
- Group management dashboard with statistics

## Dependencies
- flask==3.1.2
- psycopg2-binary==2.9.11
- bcrypt==5.0.0
- flask-session==0.8.0

## Environment Variables
- DATABASE_URL: PostgreSQL connection string
- PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE: DB credentials
- SESSION_SECRET: Flask session secret key

## Default Accounts
- Admin: username=`admin`, password=`admin123`
- User: username=`john_doe`, password=`user123`

## Workflow Configuration
- **Name**: flask_app
- **Command**: python app.py
- **Port**: 5000
- **Type**: webview (frontend web application)

## Testing & Verification
All features have been tested and verified:
- ✅ User registration and login
- ✅ Password hashing and authentication
- ✅ Role-based access control
- ✅ Address CRUD operations (all 16 fields)
- ✅ Group management (admin only)
- ✅ Group assignment to addresses
- ✅ Dashboard display with social media links
- ✅ Form validation and error handling

## User Preferences
- No specific preferences documented yet

## Notes for Future Sessions
- Database is already initialized with sample data
- To reset database, run: `python init_db.py`
- All routes use parameterized SQL queries for security
- Bootstrap 5 is loaded from CDN
- The application follows Flask best practices with decorators for route protection
