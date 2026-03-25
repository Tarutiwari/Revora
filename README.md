# Revora

Revora is a Django-based job portal that connects job seekers with employers. The platform supports account creation for both roles, job posting and job application workflows, profile management, company following, in-app messaging, and email notifications for important hiring events.

## Features

- Dual-role authentication for job seekers and employers
- Job seeker profile creation with resume and profile picture upload
- Employer company profiles and job posting management
- Job search by title and location on the home page
- Job application flow with resume upload and cover letter
- Employer dashboard for reviewing applicants and updating application status
- Email notifications for:
  - new applications sent to employers
  - accepted or rejected application updates sent to seekers
  - new job alerts sent to followers of a company
- Social-style user posts with image upload
- Company follow system for job seekers
- Direct messaging inbox and chat threads between users
- Contact form for visitor inquiries

## Tech Stack

- Python 3
- Django 5
- SQLite3
- Django Crispy Forms
- Crispy Bootstrap 5
- HTML templates with static CSS assets

## Project Structure

```text
Revora/
|-- manage.py
|-- db.sqlite3
|-- Revora/
|   |-- settings.py
|   |-- urls.py
|   |-- asgi.py
|   `-- wsgi.py
|-- revoraapp/
|   |-- models.py
|   |-- views.py
|   |-- forms.py
|   |-- urls.py
|   `-- migrations/
|-- templates/
|-- static/
|-- media/
`-- venv/
```

## Main Modules

- `UserDetails`: stores job seeker profile details, resume, and profile picture.
- `CompanyProfile`: stores employer or company profile data.
- `JobPosting`: stores published job openings.
- `JobApplication`: stores applications, uploaded resumes, and status updates.
- `Follower`: links job seekers to companies they follow.
- `Userpost`: stores community-style user posts.
- `ChatMessage`: supports private messaging between users.
- `Contact`: stores contact form submissions.

## Getting Started

### 1. Clone the project

```powershell
git clone <your-repository-url>
cd Revora
```

### 2. Create and activate a virtual environment

```powershell
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```powershell
pip install django crispy-forms crispy-bootstrap5 pillow
```

### 4. Apply migrations

```powershell
python manage.py migrate
```

### 5. Create an admin user

```powershell
python manage.py createsuperuser
```

### 6. Run the development server

```powershell
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

## Important Configuration

### Media and static files

The project uses:

- `static/` for CSS and other assets
- `media/` for resumes, profile pictures, post images, and application uploads

In development mode, media files are served automatically when `DEBUG = True`.

### Authentication redirects

Configured in `Revora/settings.py`:

- `LOGIN_URL = 'signin'`
- `LOGIN_REDIRECT_URL = 'dashboard'`
- `LOGOUT_REDIRECT_URL = 'signin'`

### Email notifications

Revora sends emails for hiring workflow events using Gmail SMTP.

Current events covered in the code:

- employer receives a notification when a seeker applies for a job
- applicant receives a notification when an employer marks the application as accepted or rejected
- followers of a company receive an alert when that company posts a new job

## Routes Overview

- `/` - home page with job listings and search
- `/signup/` - registration
- `/signin/` - login
- `/signout/` - logout
- `/dashboard/` - seeker or employer dashboard
- `/post_details/` - create or update seeker profile
- `/create_job/` - create a new job post
- `/apply_job/<job_id>/` - apply for a job
- `/applicant/<application_id>/` - employer review page for an applicant
- `/posts/` - view user posts
- `/create_post/` - create a post
- `/follow_company/<company_id>/` - follow a company
- `/inbox/` - chat inbox
- `/chat/<user_id>/` - conversation thread
- `/contact` - contact form
- `/about` - about page
- `/services` - services page
- `/admin/` - Django admin panel

## Development Notes

- The app currently uses SQLite, which is good for local development and demos.
- Uploaded files are stored locally inside the `media/` folder.
- There is minimal automated test coverage at the moment.
- Some views depend on whether the logged-in user has a `seeker_profile` or `company_profile`.

## Security Note

The current `Revora/settings.py` contains a hardcoded Django secret key and SMTP credentials. Before pushing this project to GitHub or deploying it, move these values into environment variables.

Example environment variables:

```powershell
$env:DJANGO_SECRET_KEY='replace-me'
$env:EMAIL_HOST_USER='your-email@example.com'
$env:EMAIL_HOST_PASSWORD='your-app-password'
```

Then update `settings.py` to read them with `os.environ.get(...)`.

## Future Improvements

- Add automated tests for models, forms, and views
- Prevent duplicate job applications for the same job and user
- Add pagination for jobs, posts, and chats
- Improve access control and validation across employer and seeker flows
- Add production-ready deployment settings

## License

This project is for educational and portfolio use.