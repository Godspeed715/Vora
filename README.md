# Vora (Campus Hair Booking Platform)

Vora is a full-stack campus grooming platform connecting students with barbers and stylists. This repository contains both the React frontend and the Python Flask backend, integrated with a local SQLite database.

## Tech Stack

### Frontend
- **Framework:** React 18+ (Vite)
- **Language:** TypeScript
- **Styling:** Tailwind CSS
- **Animations:** Framer Motion
- **Icons:** Lucide React

### Backend
- **Framework:** Python (Flask)
- **Database:** SQLite
- **Authentication:** JWT (Flask-JWT-Extended)

## Running the App Locally

To run the full stack locally, you need to start both the Python backend API and the Vite frontend dev server.

### 1. Backend Setup

The backend serves the API and manages the SQLite database.

1. Open a terminal and navigate to the `backend` directory:
   ```bash
   cd backend
   ```
2. *(Optional but recommended)* Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```
3. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Initialize the SQLite Database with seed data:
   ```bash
   python init_db.py
   ```
   *This will create a `campus_hair_booking.db` file in the `backend` folder.*
5. Start the Flask server:
   ```bash
   python backend.py
   ```
   *The backend will now be running on `http://localhost:5000`.*

### 2. Frontend Setup

The frontend proxies all API requests (`/api/*`) to the backend running on port `5000`.

1. Open a **new** terminal window and navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```
2. Install the Node dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
4. Open your browser to the URL provided by Vite (usually `http://localhost:5173` or `http://localhost:3000`).

## Demo Accounts

The `init_db.py` script automatically provisions several demo accounts you can use to test the different roles:

**Admin Role:**
- **Email:** `admin@campus.edu`
- **Password:** `adminpass`
- *(Admin portal PIN is `0000`)*

**Provider Role (Barber/Stylist):**
- **Email:** `yinka@campus.edu` (Stylist)
- **Password:** `pass123`

**Student Role:**
- **Email:** `temi@campus.edu`
- **Password:** `pass456`

## Role-Based Architecture
- **Admin**: Has access to platform statistics and provider approval workflows. Navigates solely via the Admin Portal.
- **Provider**: Has access to their personal dashboard to view timelines, incoming bookings, and stats. They can also browse their own appointments.
- **Student**: Has access to the main platform directories (Barbers, Stylists), and can book slots with available providers.

Booked slots are verified against the database, meaning available slots on the UI will dynamically disappear as they are booked.
