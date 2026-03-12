# Construction Attendance Management System

A comprehensive construction site attendance management system with face recognition, mobile app, and web dashboard.

## Features

### 🎯 Core Features
- **Face Recognition Attendance**: Real-time face detection and recognition for worker check-in/check-out
- **Mobile Application**: Flutter-based mobile app for on-site attendance tracking
- **Web Dashboard**: Admin interface for managing workers, viewing reports, and system monitoring
- **Offline Support**: Mobile app works offline with automatic sync when connectivity is restored
- **GPS Location Verification**: Ensures attendance is recorded from the construction site
- **Real-time Notifications**: Instant alerts for attendance events and system status

### 🔧 Technical Features
- **RESTful API**: FastAPI backend with comprehensive endpoints
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Face Recognition**: OpenCV and face_recognition library integration
- **Docker Deployment**: Containerized deployment with docker-compose
- **Security**: JWT authentication and role-based access control
- **Data Synchronization**: Automatic sync between mobile app and backend

## System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Mobile App    │    │   Web Dashboard │    │   Backend API   │
│   (Flutter)     │◄──►│   (HTML/CSS)    │◄──►│   (FastAPI)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │ Face Recognition│    │   PostgreSQL    │
                       │   (OpenCV)      │    │   Database      │
                       └─────────────────┘    └─────────────────┘
```

## Project Structure

```
construction-attendance-app/
├── backend/                    # FastAPI Backend
│   ├── api/                    # API endpoints
│   │   ├── v1/
│   │   │   ├── auth.py         # Authentication endpoints
│   │   │   ├── face_recognition.py  # Face recognition endpoints
│   │   │   ├── workers.py      # Worker management endpoints
│   │   │   ├── attendance.py   # Attendance tracking endpoints
│   │   │   └── reports.py      # Reporting endpoints
│   ├── models/                 # Database models
│   │   ├── base.py            # Base model
│   │   ├── user.py            # User model
│   │   ├── worker.py          # Worker model
│   │   └── attendance.py      # Attendance model
│   ├── core/                   # Core functionality
│   │   ├── database.py        # Database configuration
│   │   ├── face_recognition.py # Face recognition engine
│   │   ├── config.py          # Configuration
│   │   ├── logging.py         # Logging setup
│   │   └── middleware.py      # Middleware
│   ├── services/              # Business logic
│   │   ├── auth_service.py    # Authentication service
│   │   ├── face_recognition_service.py # Face recognition service
│   │   ├── worker_service.py  # Worker management service
│   │   └── attendance_service.py # Attendance service
│   ├── utils/                 # Utility functions
│   │   ├── validators.py      # Input validation
│   │   └── helpers.py         # Helper functions
│   ├── requirements.txt       # Python dependencies
│   └── main.py               # Application entry point
├── mobile_app/                # Flutter Mobile Application
│   ├── lib/                   # Dart source code
│   │   ├── main.dart         # Application entry point
│   │   ├── screens/          # UI screens
│   │   │   ├── login_screen.dart
│   │   │   ├── dashboard_screen.dart
│   │   │   ├── face_recognition_screen.dart
│   │   │   ├── worker_management_screen.dart
│   │   │   ├── attendance_screen.dart
│   │   │   ├── reports_screen.dart
│   │   │   └── settings_screen.dart
│   │   ├── services/         # Mobile services
│   │   │   ├── api_service.dart
│   │   │   ├── face_recognition_service.dart
│   │   │   ├── worker_service.dart
│   │   │   └── attendance_service.dart
│   │   └── widgets/          # Reusable widgets
│   ├── pubspec.yaml          # Flutter dependencies
│   └── android/              # Android configuration
├── admin_portal/             # Web Dashboard
│   ├── index.html           # Main dashboard page
│   ├── css/
│   │   └── styles.css       # Styling
│   ├── js/
│   │   ├── dashboard.js     # Dashboard logic
│   │   ├── workers.js       # Worker management
│   │   ├── attendance.js    # Attendance tracking
│   │   └── reports.js       # Reporting functionality
│   └── assets/              # Static assets
├── deployment/               # Deployment configuration
│   ├── docker-compose.yml   # Docker configuration
│   ├── Dockerfile           # Backend Dockerfile
│   └── scripts/
│       └── deploy.sh        # Deployment script
└── README.md                # This file
```

## Installation

### Prerequisites

- Python 3.8+
- Node.js 16+ (for mobile app)
- Flutter 3.0+ (for mobile app)
- Docker & Docker Compose
- PostgreSQL

### Backend Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd construction-attendance-app/backend
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Initialize database:**
   ```bash
   python -m alembic upgrade head
   ```

5. **Run the application:**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

### Mobile App Setup

1. **Navigate to mobile app directory:**
   ```bash
   cd construction-attendance-app/mobile_app
   ```

2. **Install dependencies:**
   ```bash
   flutter pub get
   ```

3. **Run the app:**
   ```bash
   flutter run
   ```

### Web Dashboard

The admin portal is a static website that can be served from any web server:

```bash
cd construction-attendance-app/admin_portal
python -m http.server 8080
```

Then open `http://localhost:8080` in your browser.

### Docker Deployment

1. **Build and run with Docker Compose:**
   ```bash
   cd construction-attendance-app
   docker-compose up -d
   ```

2. **Access the services:**
   - Backend API: `http://localhost:8000`
   - Admin Dashboard: `http://localhost:8080`

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/logout` - User logout
- `POST /api/v1/auth/refresh` - Refresh token

### Face Recognition
- `POST /api/v1/face/register` - Register worker face
- `POST /api/v1/face/recognize` - Recognize face for attendance
- `GET /api/v1/face/verify/{worker_id}` - Verify worker face

### Workers
- `GET /api/v1/workers` - Get all workers
- `POST /api/v1/workers` - Create new worker
- `GET /api/v1/workers/{worker_id}` - Get worker details
- `PUT /api/v1/workers/{worker_id}` - Update worker
- `DELETE /api/v1/workers/{worker_id}` - Delete worker

### Attendance
- `POST /api/v1/attendance/check-in` - Worker check-in
- `POST /api/v1/attendance/check-out` - Worker check-out
- `GET /api/v1/attendance/worker/{worker_id}` - Get worker attendance
- `GET /api/v1/attendance/date/{date}` - Get daily attendance

### Reports
- `GET /api/v1/reports/attendance` - Generate attendance report
- `GET /api/v1/reports/summary` - Get summary report

## Face Recognition System

The system uses advanced face recognition technology:

### Features
- **Real-time Detection**: Live face detection from camera feed
- **Multiple Face Support**: Handle multiple faces in a single frame
- **Confidence Threshold**: Configurable recognition confidence levels
- **Face Enrollment**: Simple process for registering new workers
- **Face Verification**: Verify worker identity against registered faces

### Technology Stack
- **OpenCV**: Computer vision and image processing
- **face_recognition**: High-level face recognition library
- **NumPy**: Numerical computations
- **PIL**: Image processing

### Configuration
```python
# Face recognition settings
FACE_CONFIDENCE_THRESHOLD = 0.6
FACE_ENLARGEMENT_FACTOR = 2
MAX_FACES_IN_FRAME = 5
```

## Mobile Application

### Features
- **Offline Mode**: Works without internet connection
- **GPS Verification**: Ensures attendance from construction site
- **Face Capture**: Real-time face capture for attendance
- **Data Sync**: Automatic synchronization when online
- **Push Notifications**: Real-time attendance notifications

### Screens
1. **Login Screen**: User authentication
2. **Dashboard**: Overview of attendance statistics
3. **Face Recognition**: Camera interface for face capture
4. **Worker Management**: View and manage workers
5. **Attendance Records**: View attendance history
6. **Reports**: Generate and view reports
7. **Settings**: Application configuration

## Web Dashboard

### Features
- **Real-time Monitoring**: Live attendance tracking
- **Worker Management**: Add, edit, delete workers
- **Report Generation**: Generate detailed attendance reports
- **System Health**: Monitor system status and performance
- **User Management**: Manage admin users and permissions

### Pages
1. **Dashboard**: System overview and statistics
2. **Workers**: Worker management interface
3. **Attendance**: Attendance tracking and history
4. **Reports**: Report generation and viewing
5. **Settings**: System configuration

## Database Schema

### Tables

#### users
- `id`: Primary key
- `username`: Unique username
- `email`: User email
- `password_hash`: Hashed password
- `role`: User role (admin, supervisor, worker)
- `created_at`: Creation timestamp

#### workers
- `id`: Primary key
- `name`: Worker name
- `employee_id`: Unique employee identifier
- `face_encoding`: Face recognition encoding
- `face_image_path`: Path to face image
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

#### attendance
- `id`: Primary key
- `worker_id`: Foreign key to workers
- `check_in_time`: Check-in timestamp
- `check_out_time`: Check-out timestamp
- `location`: GPS coordinates
- `face_confidence`: Recognition confidence score
- `created_at`: Creation timestamp

## Security

### Authentication
- JWT tokens for stateless authentication
- Password hashing with bcrypt
- Token expiration and refresh mechanism

### Authorization
- Role-based access control (RBAC)
- Permission-based endpoint access
- Secure API key management

### Data Protection
- HTTPS enforcement
- Input validation and sanitization
- SQL injection prevention
- Face data encryption

## Configuration

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/attendance_db

# Authentication
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Face Recognition
FACE_CONFIDENCE_THRESHOLD=0.6
FACE_ENLARGEMENT_FACTOR=2
MAX_FACES_IN_FRAME=5

# Application
DEBUG=True
LOG_LEVEL=INFO
```

## Development

### Backend Development

1. **Code Style**: Use Black for code formatting
   ```bash
   black .
   ```

2. **Linting**: Use flake8 for linting
   ```bash
   flake8 .
   ```

3. **Testing**: Run tests with pytest
   ```bash
   pytest
   ```

### Mobile App Development

1. **Code Analysis**: Use Flutter's built-in analysis
   ```bash
   flutter analyze
   ```

2. **Testing**: Run widget tests
   ```bash
   flutter test
   ```

3. **Build**: Create release builds
   ```bash
   flutter build apk
   flutter build ios
   ```

### Frontend Development

1. **Linting**: Use ESLint for JavaScript
   ```bash
   npx eslint js/
   ```

2. **Testing**: Manual testing recommended

## Deployment

### Production Deployment

1. **Environment Setup**:
   - Set up production database
   - Configure SSL certificates
   - Set up reverse proxy (nginx)

2. **Application Deployment**:
   - Use Docker Compose for containerization
   - Set up load balancing if needed
   - Configure monitoring and logging

3. **Security Hardening**:
   - Enable HTTPS
   - Set up firewall rules
   - Configure rate limiting

### Monitoring

- **Application Monitoring**: Use Prometheus and Grafana
- **Log Aggregation**: Use ELK stack or similar
- **Error Tracking**: Use Sentry or similar service
- **Performance Monitoring**: Monitor response times and throughput

## Troubleshooting

### Common Issues

1. **Face Recognition Not Working**:
   - Check camera permissions
   - Ensure good lighting conditions
   - Verify face enrollment process

2. **Mobile App Sync Issues**:
   - Check internet connectivity
   - Verify API endpoint configuration
   - Check for data conflicts

3. **Database Connection Issues**:
   - Verify database URL
   - Check database server status
   - Ensure proper credentials

### Logs

- **Backend Logs**: Check `logs/` directory
- **Mobile Logs**: Use `flutter logs`
- **Frontend Logs**: Use browser developer tools

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for your changes
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue on GitHub
- Contact the development team
- Check the documentation

## Future Enhancements

- **Mobile Biometrics**: Fingerprint and iris recognition
- **AI Analytics**: Predictive attendance analytics
- **Integration**: Integration with payroll systems
- **Mobile SDK**: Native iOS and Android SDKs
- **Cloud Storage**: Cloud-based face data storage
- **Multi-site Support**: Support for multiple construction sites