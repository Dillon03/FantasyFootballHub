# FantasyFootballHub

## Executive Summary

FantasyFootballHub is a web application designed to help fantasy football players create and manage their own teams. Users can build their rosters, add or remove players, organize their starting lineups, and keep track of their teams in one place.

Managing a fantasy football team should be simple and organized. FantasyFootballHub provides an easy-to-use interface where users can make changes to their rosters without having to navigate a complicated fantasy football platform.

The goal of FantasyFootballHub is to provide a straightforward way for users to manage their fantasy football teams while keeping their information secure. Each user has their own account and can only manage teams that belong to them.

## Features

- User registration, login, and logout
- Personal fantasy football dashboard
- Fantasy team creation
- Player creation, editing, and removal
- Starter and bench management
- User-specific team and roster access
- Server-side input validation
- Login rate limiting
- Consistent and responsive user interface
- Persistent database storage

## Technology Stack

- Python 3.11
- Django 5.2.19
- SQLite
- HTML and CSS
- Django Axes
- Docker and Docker Compose
- GitHub Actions
- Django automated testing framework

## Application Architecture

FantasyFootballHub uses Django's Model-View-Template architecture.

- Models define fantasy teams, players, and their relationships.
- Views handle application logic, authorization, and user requests.
- Templates display the application interface.
- Django forms validate user input before saving information.
- SQLite stores user accounts, fantasy teams, and players.
- Django's authentication system manages user sessions and passwords.

The application uses a shared HTML template and stylesheet to maintain a consistent appearance across all pages.

## Installation Using Docker (Recommended)

### Prerequisites

- Git
- Docker Desktop
- Docker Compose

### Installation Steps

1. Clone the repository:

   ```bash
   git clone https://github.com/Dillon03/FantasyFootballHub.git
   ```

2. Navigate to the project folder:

   ```bash
   cd FantasyFootballHub
   ```

3. Start Docker Desktop and ensure the Docker engine is running.

4. Build and start the application:

   ```bash
   docker compose up --build
   ```

5. Open a browser and visit:

   http://localhost:8000/

6. Select Register to create a new account.

Database migrations are applied automatically when the container starts. Database information is stored in a persistent Docker volume.

To stop the application:

```bash
docker compose down
```

To restart the application:

```bash
docker compose up
```

Do not use `docker compose down -v` unless you intend to delete the stored database information.

## Manual Installation (Windows)

### Prerequisites

- Python 3.11
- Git

1. Clone the repository:

   ```powershell
   git clone https://github.com/Dillon03/FantasyFootballHub.git
   ```

2. Navigate to the project folder:

   ```powershell
   cd FantasyFootballHub
   ```

3. Create a virtual environment:

   ```powershell
   python -m venv venv
   ```

4. Install the required dependencies:

   ```powershell
   .\venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

5. Apply database migrations:

   ```powershell
   .\venv\Scripts\python.exe manage.py migrate
   ```

6. Start the Django development server:

   ```powershell
   .\venv\Scripts\python.exe manage.py runserver
   ```

7. Open a browser and visit:

   http://127.0.0.1:8000/

8. Register a new account and log in.

## Getting Started

1. Register a new account.
2. Log in using your username and password.
3. Click Create Team to create a fantasy football team.
4. Click Add Player to add players to your team.
5. Select Manage Roster to view your players.
6. Use Edit and Remove to update your roster.
7. Assign players as starters or bench players.
8. Click Logout when finished.

Each user can only view and manage their own fantasy teams and players.

## Demonstration Data

The application starts with an empty database when installed for the first time.

Register a standard user account before generating sample data.

### Generate Sample Data Using Docker

```bash
docker compose exec web python manage.py seed_demo YOUR_USERNAME
```

### Generate Sample Data Locally (Windows)

```powershell
.\venv\Scripts\python.exe manage.py seed_demo YOUR_USERNAME
```

Replace YOUR_USERNAME with your registered username.

The command creates a team named Demo Fantasy Team and populates it with the following sample players:

| Player | NFL Team | Position | Status |
|---|---|---|---|
| Josh Allen | Buffalo Bills | QB | Starter |
| James Cook | Buffalo Bills | RB | Starter |
| Justin Jefferson | Minnesota Vikings | WR | Starter |
| Ja'Marr Chase | Cincinnati Bengals | WR | Starter |
| Travis Kelce | Kansas City Chiefs | TE | Bench |

The sample data is illustrative and does not represent live NFL roster information.

A second standard user account can be created to demonstrate authorization and ownership restrictions.

Administrator privileges are not required. No shared passwords or preconfigured credentials are provided.

## Security Features

### Security Configuration

The Django secret key is no longer hardcoded in the application settings. A secret key can be supplied through the DJANGO_SECRET_KEY environment variable. If none is provided, a random key is generated at startup.

Debug mode and allowed hosts can also be configured through environment variables. By default, the application is restricted to localhost and intended for local demonstration.

Without a persistent secret key, existing login sessions may become invalid when the application restarts.

### Authentication

Django's built-in authentication system handles user registration, login, logout, password hashing, and session management.

Duplicate usernames and weak passwords are rejected during registration.

### Authorization

Users must be authenticated to access protected application pages.

Fantasy teams are associated with their owners, and players are associated with fantasy teams. Ownership checks prevent users from viewing, editing, or removing information belonging to other accounts.

Unauthorized access attempts return an HTTP 404 response for protected roster and player resources.

### Input Validation

Django ModelForms validate user input on the server before information is saved.

Validation includes:

- Required fields
- Maximum team name length of 100 characters
- Maximum player name length of 100 characters
- Maximum NFL team name length of 50 characters
- Valid player position choices
- Valid team ownership when adding or editing players

### SQL Injection Protection

The application uses Django's Object-Relational Mapping (ORM) system for database operations.

User input is treated as data rather than executable SQL in the implemented ORM queries.

### Cross-Site Scripting Protection

Django's automatic template escaping prevents HTML and JavaScript entered into team names from being executed when displayed on the dashboard.

### Password Guessing Protection

Django Axes provides login rate limiting.

The application is configured to lock login attempts after five failed attempts, using username and IP address lockout parameters.

The configured lockout duration is one hour.

### Cross-Site Request Forgery Protection

Forms that modify application information use Django CSRF tokens.

Requests without a valid CSRF token are rejected.

Player removal and logout require POST requests rather than GET requests.

## Automated Testing

FantasyFootballHub uses Django's built-in testing framework to verify application functionality and security.

A total of 28 automated tests were implemented.

| Test Category | Number of Tests | Result |
|---|---:|---|
| Authentication | 6 | Passed |
| Team Management | 3 | Passed |
| Player Management | 5 | Passed |
| Authorization | 5 | Passed |
| Input Validation | 5 | Passed |
| Malicious Input | 2 | Passed |
| Login Rate Limiting | 1 | Passed |
| CSRF Protection | 1 | Passed |
| Total | 28 | Passed |

### Running Tests Locally

```powershell
.\venv\Scripts\python.exe manage.py test rosters -v 2
```

### Running Tests Using Docker

```bash
docker compose run --rm web python manage.py test rosters -v 2
```

Django creates a separate temporary test database so existing application information is not modified during testing.

### Testing Results

All 28 automated tests passed during local testing.

Manual testing was also performed to verify registration, authentication, roster management, unauthorized access restrictions, malicious input handling, Docker functionality, and persistent database storage.

## Continuous Integration

GitHub Actions is configured to automatically run checks and tests whenever changes are pushed to the main branch or a pull request targets the main branch.

The workflow performs the following steps:

1. Checks out the repository.
2. Configures Python 3.11.
3. Installs application dependencies.
4. Checks the Django configuration.
5. Checks for missing database migrations.
6. Runs all 28 automated tests.

The initial GitHub Actions workflow completed successfully.

Workflow results are available at:

https://github.com/Dillon03/FantasyFootballHub/actions

## Milestone 2 Improvements

The following improvements were implemented after Milestone 1:

- Added user registration and password validation.
- Implemented login rate limiting using Django Axes.
- Improved server-side team creation validation.
- Redesigned application pages using a shared template and CSS.
- Implemented 28 automated functional and security tests.
- Configured GitHub Actions for continuous integration.
- Dockerized the application.
- Configured persistent database storage.
- Expanded installation, security, and testing documentation.
- Implemented a management command for generating demonstration data.
- Removed the hardcoded secret key and introduced environment-based security configuration.

## Known Limitations

- The application is intended for local development and demonstration.
- The application is not publicly deployed.
- Docker uses Django's development server rather than a production web server.
- Player information must be entered manually.
- Live NFL statistics and fantasy scoring are not supported.
- The application does not enforce position-specific starting lineup limits.
- SQLite is suitable for the current project but may not be appropriate for a larger production deployment.
- IP-based login lockouts may affect multiple users sharing an IP address.
- The automatic expiration of the one-hour login lockout has not been independently tested.
- Security testing covers selected misuse cases and does not constitute a comprehensive security audit.
- Production HTTPS and persistent secret key management have not been configured.

## Project Documentation

Additional project documentation, user stories, misuser stories, and interface mockups are available in the `docs` directory.

## License

No license has been assigned to FantasyFootballHub.