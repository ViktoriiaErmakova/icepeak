# IT Connect API - Complete CRUD Documentation

## 🚀 API Overview

The IT Connect API provides comprehensive CRUD operations for managing IT events, users, participants, topics, and administrative data. All endpoints are documented with Swagger and available at `/apidocs/` when the server is running.

## 📋 Base URL
- **Development**: `http://127.0.0.1:5000`
- **API Documentation**: `http://127.0.0.1:5000/apidocs/`

## 🔐 Authentication Endpoints

### POST `/auth/login`
Login with username and password
```json
{
  "login": "username",
  "password": "password"
}
```

### POST `/auth/register`
Register a new user
```json
{
  "login": "username",
  "password": "password",
  "name": "Full Name"
}
```

## 👥 User Management (`/api/users`)

### GET `/api/users/`
- **Description**: Get all users with pagination
- **Query Parameters**: `page`, `per_page`
- **Response**: List of users with pagination info

### GET `/api/users/{user_id}`
- **Description**: Get user by ID
- **Response**: User details

### POST `/api/users/`
- **Description**: Create new user
- **Body**: `login`, `password`, `name`, `status`, `dialog_id`

### PUT `/api/users/{user_id}`
- **Description**: Update user
- **Body**: `login`, `password`, `name`, `status`, `dialog_id`

### DELETE `/api/users/{user_id}`
- **Description**: Delete user

### GET `/api/users/{user_id}/roles`
- **Description**: Get user roles

### POST `/api/users/{user_id}/roles`
- **Description**: Assign role to user
- **Body**: `role_id`

## 🎯 Event Management (`/api/events`)

### GET `/api/events/`
- **Description**: Get all events with pagination
- **Query Parameters**: `page`, `per_page`, `type_id`
- **Response**: List of events with pagination info

### GET `/api/events/{event_id}`
- **Description**: Get event by ID with topics and points
- **Response**: Event details with related data

### POST `/api/events/`
- **Description**: Create new event
- **Body**: `name`, `event_time` (ISO format), `type_id`, `topics` (array of topic IDs)

### PUT `/api/events/{event_id}`
- **Description**: Update event
- **Body**: `name`, `event_time`, `type_id`

### DELETE `/api/events/{event_id}`
- **Description**: Delete event and related data

### POST `/api/events/{event_id}/topics`
- **Description**: Add topic to event
- **Body**: `topic_id`

### DELETE `/api/events/{event_id}/topics/{topic_id}`
- **Description**: Remove topic from event

### POST `/api/events/{event_id}/points`
- **Description**: Add point to event
- **Body**: `name`

### DELETE `/api/events/{event_id}/points/{point_id}`
- **Description**: Remove point from event

## 🏷️ Topic Management (`/api/topics`)

### GET `/api/topics/`
- **Description**: Get all topics with pagination
- **Query Parameters**: `page`, `per_page`, `parent_id`
- **Response**: List of topics with hierarchy info

### GET `/api/topics/{topic_id}`
- **Description**: Get topic by ID with children and events
- **Response**: Topic details with related data

### POST `/api/topics/`
- **Description**: Create new topic
- **Body**: `topic`, `parent_id`

### PUT `/api/topics/{topic_id}`
- **Description**: Update topic
- **Body**: `topic`, `parent_id`

### DELETE `/api/topics/{topic_id}`
- **Description**: Delete topic (only if no children or events)

### GET `/api/topics/{topic_id}/children`
- **Description**: Get child topics

### GET `/api/topics/{topic_id}/events`
- **Description**: Get events using this topic

## 👤 Participant Management (`/api/participants`)

### GET `/api/participants/`
- **Description**: Get all participants with pagination
- **Query Parameters**: `page`, `per_page`, `event_id`, `user_id`, `status_id`
- **Response**: List of participants with user and event info

### GET `/api/participants/{participant_id}`
- **Description**: Get participant by ID with matches and data
- **Response**: Participant details with related data

### POST `/api/participants/`
- **Description**: Create new participant
- **Body**: `user_id`, `event_id`, `status_id`

### PUT `/api/participants/{participant_id}`
- **Description**: Update participant
- **Body**: `status_id`

### DELETE `/api/participants/{participant_id}`
- **Description**: Delete participant and related data

### POST `/api/participants/{participant_id}/data`
- **Description**: Update participant data
- **Body**: `chat_data_json`

### POST `/api/participants/{participant_id}/matches`
- **Description**: Create participant match
- **Body**: `participant2_id`, `topic_to_talk`

### DELETE `/api/participants/{participant_id}/matches/{match_id}`
- **Description**: Delete participant match

## ⚙️ Administrative Endpoints (`/api/admin`)

### Event Types
- `GET /api/admin/event-types` - Get all event types
- `GET /api/admin/event-types/{type_id}` - Get event type by ID
- `POST /api/admin/event-types` - Create event type
- `PUT /api/admin/event-types/{type_id}` - Update event type
- `DELETE /api/admin/event-types/{type_id}` - Delete event type

### User Statuses
- `GET /api/admin/user-statuses` - Get all user statuses
- `GET /api/admin/user-statuses/{status_id}` - Get user status by ID
- `POST /api/admin/user-statuses` - Create user status
- `PUT /api/admin/user-statuses/{status_id}` - Update user status
- `DELETE /api/admin/user-statuses/{status_id}` - Delete user status

### Roles
- `GET /api/admin/roles` - Get all roles
- `GET /api/admin/roles/{role_id}` - Get role by ID
- `POST /api/admin/roles` - Create role
- `PUT /api/admin/roles/{role_id}` - Update role
- `DELETE /api/admin/roles/{role_id}` - Delete role

## 🔄 Legacy Endpoints

### GET `/event/`
- **Description**: Legacy event list (limited to 10 events)
- **Response**: Simple event list

### POST `/event/`
- **Description**: Legacy event creation
- **Body**: `title`

## 📊 Response Format

All API responses follow a consistent format:

### Success Response
```json
{
  "message": "Operation successful",
  "data": { ... },
  "total": 100,
  "pages": 10,
  "current_page": 1
}
```

### Error Response
```json
{
  "error": "Error message description"
}
```

## 🔍 Query Parameters

### Pagination
- `page`: Page number (default: 1)
- `per_page`: Items per page (default: 10)

### Filtering
- `type_id`: Filter by event type
- `user_id`: Filter by user
- `event_id`: Filter by event
- `status_id`: Filter by status
- `parent_id`: Filter by parent topic

## 🛡️ Error Handling

The API returns appropriate HTTP status codes:
- `200`: Success
- `201`: Created
- `400`: Bad Request
- `401`: Unauthorized
- `404`: Not Found
- `500`: Internal Server Error

## 📝 Data Validation

- Required fields are validated
- Unique constraints are enforced
- Foreign key relationships are validated
- Circular references are prevented
- Cascade deletions are handled properly

## 🚀 Getting Started

1. **Start the server**: `python run.py`
2. **Visit Swagger docs**: `http://127.0.0.1:5000/apidocs/`
3. **Test endpoints**: Use the interactive Swagger interface
4. **Set up database**: Run `flask db upgrade` after creating the database

## 🔧 Database Setup

1. Create PostgreSQL database
2. Set `DATABASE_URL` environment variable
3. Run migrations: `flask db upgrade`
4. Add initial data using the admin endpoints

## 📈 Features

- ✅ Complete CRUD operations for all entities
- ✅ Pagination support
- ✅ Relationship management
- ✅ Data validation
- ✅ Error handling
- ✅ Swagger documentation
- ✅ Database integration
- ✅ Legacy endpoint compatibility
- ✅ Hierarchical topic structure
- ✅ Participant matching system
- ✅ Role-based access control
