# Elevate Skills – AI Powered Learning Management System

Elevate Skills is a full-stack AI-powered Learning Management System designed to provide a structured and intelligent online learning experience.

The platform allows instructors to create and manage courses, students to enroll in courses and track their learning progress, and administrators to manage users, course approvals, and platform operations.

A key feature of the platform is a course-specific RAG-based AI learning assistant that answers student questions using instructor-uploaded course documents.

---

## Features

### Authentication and Authorization

* User registration and login
* JWT-based authentication
* Secure password hashing using Bcrypt
* Role-Based Access Control (RBAC)
* Student, Instructor, and Admin roles
* Role-specific API and application access

---

## Student Module

Students can explore courses and manage their learning activities.

### Course Discovery

* Browse published courses
* Search courses by keyword
* Filter courses by:

  * Category
  * Sub-category
  * Level
  * Price
* View detailed course information
* View course curriculum and instructor information

### Course Enrollment

* Enroll in available courses
* Prevent duplicate enrollment in the same course
* Access enrolled courses from the student dashboard

> Payment gateway integration is currently not implemented. Course enrollment does not currently use an online payment workflow.

### Learning and Progress Tracking

* Access course sections and lessons
* View video lessons
* Read article-based lessons
* Mark lessons as complete
* Track individual lesson progress
* Automatically calculate overall course progress
* Access enrolled course content

### Quiz and Assessment

* Attempt course quizzes after completing lessons
* True/False question format
* Unlimited quiz attempts
* Immediate quiz result generation
* View quiz score
* View pass or fail status

### Certificate Management

* Generate certificates after successfully passing a course quiz
* Unique certificate verification code
* View student certificates
* View certificate details
* Public certificate verification

### AI Learning Assistant

* Course-specific AI chatbot
* Available to enrolled students
* Ask questions related to course content
* Responses generated using instructor-uploaded course documents
* Retrieval-Augmented Generation (RAG) architecture
* Course-restricted knowledge retrieval
* Persistent chat sessions
* Conversation history management
* Chat messages stored by session

---

## Instructor Module

Instructors can create, organize, and manage learning content.

### Course Management

* Create new courses
* Update course information
* Manage draft courses
* Configure:

  * Course title
  * Description
  * Short description
  * Category
  * Sub-category
  * Level
  * Language
  * Price information
  * Discount information
  * Course thumbnail
* Submit courses for admin approval
* View course approval status
* Edit and resubmit rejected courses

### Section Management

* Create course sections
* Update sections
* Delete sections
* Configure section sort order
* Organize course curriculum

### Lesson Management

* Create lessons within sections
* Support video lessons
* Support article-based lessons
* Configure lesson sort order
* Configure preview-accessible lessons
* Manage lesson content

### Quiz Management

* Create one quiz for a course
* Configure:

  * Quiz title
  * Description
  * Total marks
  * Passing marks
  * Optional time limit
* Add True/False questions
* Configure question marks
* Define correct answers
* Manage quiz questions

### Course Document Management

* Upload PDF course documents
* Store course documents using Cloudinary
* Use documents as the knowledge source for the AI chatbot
* Track document processing status:

  * Pending
  * Processing
  * Ready
  * Failed
* Process documents for vector embedding generation

### Student Monitoring

* View students enrolled in instructor courses
* Monitor course enrollment information

---

## Admin Module

Administrators manage platform operations and course publication workflows.

### User Management

* View students and instructors
* Manage user accounts
* Activate users
* Deactivate users
* Soft-delete user accounts

### Course Approval

* View submitted courses
* Review instructor-created courses
* Approve courses
* Reject courses with a reason
* Publish approved courses
* Manage course approval status

### Category Management

* Create categories
* Update categories
* Deactivate categories
* Create sub-categories
* Update sub-categories
* Deactivate sub-categories
* Link sub-categories with parent categories

### Platform Monitoring

* Monitor course enrollments
* Monitor course completion information
* Manage platform-level operations

---

## AI-Powered RAG Chatbot

The platform includes a Retrieval-Augmented Generation based educational chatbot.

The chatbot is designed to provide course-specific learning assistance.

### RAG Workflow

1. Instructor uploads a PDF document for a course.
2. The document is processed and its text content is extracted.
3. Document content is divided into smaller chunks.
4. Vector embeddings are generated for the document chunks.
5. Embeddings are stored in ChromaDB.
6. A student asks a question from an enrolled course.
7. Relevant course document chunks are retrieved from ChromaDB.
8. Retrieved content and conversation context are provided to the AI model.
9. The AI model generates a contextual response.
10. The conversation is stored in the student's chat session.

### AI Chatbot Restrictions

* Students must be enrolled in the course.
* The chatbot is associated with a specific course.
* Document retrieval is restricted to the selected course.
* Chat sessions belong to individual students.
* Messages are stored within their respective chat sessions.

---

## Technology Stack

### Frontend

* React.js
* TypeScript / JavaScript
* Tailwind CSS
* Axios

### Backend

* Python
* FastAPI
* Pydantic
* SQLAlchemy ORM
* Alembic

### Database

* PostgreSQL

### Authentication

* JWT Authentication
* Bcrypt Password Hashing
* Role-Based Access Control

### AI and RAG

* Retrieval-Augmented Generation
* AI Language Model Integration
* Vector Embedding Model
* ChromaDB Vector Database
* Course-specific document retrieval

### File Storage

* Cloudinary

  * Course thumbnails
  * PDF course documents
* Local Server Storage

  * Course video files

---

## Project Architecture

The backend follows a layered architecture to separate application responsibilities.

```text
API / Routes
     |
     v
Service Layer
     |
     v
Repository Layer
     |
     v
SQLAlchemy Models
     |
     v
PostgreSQL Database
```

### API Layer

Handles HTTP requests, request validation, authentication dependencies, and API responses.

### Service Layer

Contains application business logic and authorization-related validations.

### Repository Layer

Handles database queries and database operations.

### Model Layer

Defines SQLAlchemy database entities and relationships.

### Schema Layer

Uses Pydantic schemas for request validation and response serialization.

---

## Main Database Entities

### User Management

* Roles
* Users
* Student Profiles
* Instructor Profiles

### Course Management

* Categories
* Courses
* Sections
* Lessons
* Lesson Videos
* Lesson Articles

### Learning and Assessment

* Enrollments
* Lesson Progress
* Quizzes
* Quiz Questions
* Quiz Attempts
* Quiz Answers
* Certificates

### AI Learning Assistant

* Course Documents
* AI Chat Sessions
* AI Chat Messages

### Administration

* Platform Settings
* Audit Logs

Some database entities may exist for planned or incomplete modules but are not currently exposed as completed application features.

---

## Features Not Currently Implemented

The following features described in the original project requirements are not currently implemented:

### Payment Integration

* Online payment gateway integration
* Payment transaction processing
* Automatic enrollment after successful payment
* Payment verification
* Revenue tracking
* Instructor revenue share calculation
* Platform revenue reports

### Notification System

* Student notifications
* Instructor notifications
* Admin notifications
* Course approval notifications
* Enrollment notifications
* Certificate notifications

### Course Reviews and Ratings

* Student course ratings
* Written course reviews
* Instructor review monitoring
* Admin review moderation
* Hide or remove inappropriate reviews

These features can be added in future development phases.

---

## Security

The application implements multiple security mechanisms:

* JWT-based authentication
* Bcrypt password hashing
* Role-Based Access Control
* Protected API endpoints
* Course enrollment access validation
* Instructor course ownership validation
* Admin-only management operations
* Soft-delete mechanisms
* Course-specific AI document retrieval

---

## Prerequisites

Make sure the following tools are installed:

* Python 3.10+
* Node.js
* PostgreSQL
* Git

---

## Backend Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <project-folder>
```

### 2. Navigate to the Backend

```bash
cd backend
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux / macOS

```bash
source venv/bin/activate
```

### 5. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the backend project directory.

Example:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/database_name

SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret

AI_API_KEY=your_ai_api_key
```

Update the environment variable names according to the actual backend configuration.

### 7. Run Database Migrations

```bash
alembic upgrade head
```

### 8. Start the FastAPI Server

```bash
uvicorn app.main:app --reload
```

The backend server will run on:

```text
http://localhost:8000
```

### API Documentation

Swagger documentation:

```text
http://localhost:8000/docs
```

ReDoc documentation:

```text
http://localhost:8000/redoc
```

---

## Frontend Setup

### 1. Navigate to the Frontend Directory

```bash
cd frontend
```

### 2. Install Dependencies

```bash
npm install
```

### 3. Configure Environment Variables

Create a `.env` file in the frontend directory.

Example:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Update the variable according to the frontend configuration.

### 4. Start the Development Server

```bash
npm run dev
```

Open the local URL displayed by the development server in your browser.

---

## User Roles

| Role       | Main Responsibilities                                                                                                             |
| ---------- | --------------------------------------------------------------------------------------------------------------------------------- |
| Student    | Browse courses, enroll in courses, complete lessons, track progress, attempt quizzes, access certificates, and use the AI chatbot |
| Instructor | Create courses, manage curriculum, create quizzes, upload course documents, and monitor enrolled students                         |
| Admin      | Manage users, approve courses, manage categories, and monitor platform operations                                                 |

---

## Course Workflow

```text
Instructor Creates Course
        |
        v
Course Saved as Draft
        |
        v
Instructor Adds Sections and Lessons
        |
        v
Instructor Creates Quiz
        |
        v
Instructor Uploads Course Documents
        |
        v
Instructor Submits Course
        |
        v
Admin Reviews Course
        |
        +------ Rejected ------> Instructor Updates Course
        |
        v
Approved
        |
        v
Course Published
        |
        v
Student Enrolls
        |
        v
Student Completes Lessons
        |
        v
Student Attempts Quiz
        |
        v
Quiz Passed
        |
        v
Certificate Generated
```

---

## Future Enhancements

Potential future improvements include:

* Payment gateway integration
* Course reviews and ratings
* Notification system
* Personalized course recommendations
* Student and instructor discussion forums
* Live class integration
* Android and iOS applications
* Multi-language course support
* Advanced analytics dashboards
* Instructor revenue and payout management

---

## Project Objective

The objective of Elevate Skills is to provide a scalable online learning platform that combines structured course management with AI-assisted learning.

The course-specific RAG chatbot improves the learning experience by providing contextual answers based on instructor-provided learning documents while maintaining course-level knowledge isolation.

---

## Conclusion

Elevate Skills provides a centralized platform for course creation, structured learning, progress tracking, quizzes, certificate management, and AI-powered educational assistance.

The system uses role-based access control and a layered backend architecture to maintain secure and organized application workflows.

Payment integration, notifications, and course review features are currently outside the implemented feature set and are planned for future development.
