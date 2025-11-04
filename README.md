# Address Book Web Application

A full-stack Address Book application built with Flask and PostgreSQL featuring user authentication, role-based access control, and comprehensive contact management.

## Features

### User Features
- **Secure Authentication**: Register and login with bcrypt password hashing
- **Contact Management**: Create, edit, delete, and view address entries
- **Comprehensive Contact Fields** (16 fields):
  - Full Name
  - Phone
  - Email
  - Company
  - Department
  - Job Title
  - Street
  - City
  - State
  - ZIP Code
  - Country
  - Facebook Link
  - Instagram Link
  - LinkedIn Link
  - Nickname
  - Notes
- **Group Organization**: Assign contacts to multiple groups
- **User Dashboard**: View and manage personal contacts

### Admin Features
- **Admin Dashboard**: View all contacts across all users
- **Group Management**: Create, edit, and delete contact groups
- **Group Assignment**: Assign any contact to groups
- **User Management**: View contact ownership

## Technology Stack

- **Backend**: Python Flask
- **Database**: PostgreSQL (Replit)
- **Authentication**: Flask-Session, bcrypt
- **Frontend**: HTML5, Bootstrap 5, Jinja2
- **Icons**: Bootstrap Icons

## Database Schema

### Tables

1. **login** - User accounts
   - login_id, username, password, email, role, created_at, last_login, status

2. **addresses** - Contact information
   - address_id, user_id, full_name, phone, email, company, department, job_title
   - street, city, state, zip, country
   - facebook_link, instagram_link, linkedin_link
   - nickname, notes
   - created_at, updated_at

3. **groups** - Contact groups
   - group_id, group_name, description, created_at

4. **address_to_groups** - Many-to-many relationship
   - id, address_id, group_id, added_at

## Default Accounts

### Admin Account
- Username: `admin`
- Password: `admin123`
- Access to all features including group management and viewing all contacts

### User Account
- Username: `john_doe`
- Password: `user123`
- Access to personal contact management

## Routes

- `/` - Home (redirects to login or dashboard)
- `/register` - User registration
- `/login` - User login
- `/logout` - User logout
- `/dashboard` - User/Admin dashboard
- `/add_address` - Add new contact
- `/edit_address/<id>` - Edit contact
- `/delete_address/<id>` - Delete contact
- `/groups` - Manage groups (Admin only)
- `/add_group` - Add new group (Admin only)
- `/edit_group/<id>` - Edit group (Admin only)
- `/delete_group/<id>` - Delete group (Admin only)
- `/assign_group` - Assign contacts to groups (Admin only)

## Security Features

- **Password Hashing**: All passwords are hashed using bcrypt
- **Session Management**: Secure server-side sessions
- **Role-Based Access Control**: User and Admin roles with appropriate permissions
- **SQL Injection Prevention**: Parameterized queries throughout
- **Access Control**: Users can only modify their own contacts (unless admin)

## Project Structure

```
.
├── app.py                  # Main Flask application
├── db_config.py           # Database connection configuration
├── init_db.py             # Database initialization script
├── templates/             # HTML templates
│   ├── base.html         # Base template with navbar
│   ├── login.html        # Login page
│   ├── register.html     # Registration page
│   ├── dashboard.html    # User/Admin dashboard
│   ├── add_address.html  # Add contact form
│   ├── edit_address.html # Edit contact form
│   ├── groups.html       # Group management (Admin)
│   └── assign_group.html # Group assignment (Admin)
└── static/
    └── css/
        └── style.css     # Custom styles

```

## Sample Data

The database is pre-populated with:
- 2 user accounts (admin and john_doe)
- 4 contact groups (Family, Friends, Work, Business)
- 3 sample contacts with full information

## Getting Started

The application is already running! Simply:
1. Open the web preview
2. Log in with one of the default accounts
3. Start managing contacts!

## Usage Guide

### For Users
1. **Login** with your credentials
2. **View Contacts** on your dashboard
3. **Add Contact** using the "Add New Address" button
4. **Edit/Delete** contacts using the buttons on each contact card
5. **Assign Groups** when adding or editing contacts

### For Admins
1. **Login** with admin credentials
2. **View All Contacts** from all users
3. **Manage Groups** via the "Manage Groups" menu
4. **Assign Groups** to any contact via "Assign Groups" menu
5. Perform all user actions plus administrative functions

## Development Notes

- The application runs on port 5000
- PostgreSQL database is hosted on Replit
- Debug mode is enabled for development
- All environment variables are configured via Replit Secrets

## Future Enhancements

Potential features for future development:
- Search and filter functionality
- Import/Export contacts (CSV, vCard)
- Contact sharing between users
- Password reset functionality
- User profile management
- Pagination for large contact lists
- Audit logging for admin actions
- Contact photos/avatars

---

Built with Flask and PostgreSQL on Replit
