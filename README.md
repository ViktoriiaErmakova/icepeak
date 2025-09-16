# IT Connect API

A Flask-based REST API for managing IT events and user connections. This application provides endpoints for user authentication and event management with a PostgreSQL database backend.

## Features

- **User Authentication**: Login system with user management
- **Event Management**: Create and manage IT events
- **Database Integration**: PostgreSQL with SQLAlchemy ORM
- **API Documentation**: Swagger/OpenAPI documentation
- **Database Migrations**: Flask-Migrate for schema management

## Prerequisites

- Python 3.8+
- PostgreSQL 12+
- pip (Python package manager)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd it-connect
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL database**
   ```bash
   # Create database
   createdb itconnectdb
   
   # Or using psql
   psql -U postgres
   CREATE DATABASE itconnectdb;
   ```

5. **Set environment variables**
   Create a `.env` file in the project root:
   ```env
   DATABASE_URL=postgresql+psycopg2://postgres:password@localhost:5432/itconnectdb
   FLASK_APP=app.py
   FLASK_ENV=development
   ```

6. **Initialize database migrations**
   ```bash
   flask db init
   flask db migrate -m "Initial migration"
   flask db upgrade
   ```

## Running the Application

1. **Start the Flask development server**
   ```bash
   python app.py
   ```

2. **Access the application**
   - API Base URL: http://localhost:5000
   - Swagger Documentation: http://localhost:5000/apidocs

## API Endpoints

### Authentication
- `POST /auth/login` - User login

### Events
- `GET /event/` - Get all events
- `POST /event/` - Create new event

## Database Schema

The application includes the following main models:
- **User**: User accounts with login credentials
- **Event**: IT events with topics and participants
- **Participant**: Event participants with matching system
- **Topic**: Event topics and categories
- **Roles**: User role management

## Development

### Database Migrations
```bash
# Create a new migration
flask db migrate -m "Description of changes"

# Apply migrations
flask db upgrade

# Rollback migration
flask db downgrade
```

### Project Structure
```
it-connect/
├── app.py              # Main application file
├── config.py           # Configuration settings
├── extensions.py       # Flask extensions
├── models.py           # Database models
├── requirements.txt    # Python dependencies
├── auth/               # Authentication module
│   ├── models.py
│   └── routes.py
├── event/              # Event management module
│   └── routes.py
└── migrations/         # Database migrations
    └── versions/
```

## Configuration

The application uses the following configuration options:
- `SQLALCHEMY_DATABASE_URI`: PostgreSQL connection string
- `SQLALCHEMY_TRACK_MODIFICATIONS`: Disabled for performance
- `SWAGGER`: API documentation configuration

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.