\# Event Ticket Booking System



A full-stack Event Ticket Booking System built as part of the Incubyte Software Craftsperson Apprenticeship assessment.



\## Technologies Used



\*\*Backend\*\*

\- Python

\- Django

\- Django REST Framework

\- JWT Authentication

\- SQLite



\*\*Frontend\*\*

\- React

\- JavaScript

\- HTML

\- CSS

\- Vite



\## Features



\### Authentication

\- User registration

\- User login using JWT authentication

\- Protected booking endpoints



\### Event Management

\- Create, view, update and delete events (admin only)

\- Search events by name, venue and category

\- Filter events by date and ticket price

\- Add seats to existing events

\- Unique event codes



\### Ticket Booking

\- Book multiple tickets

\- Check available seats

\- Calculate total booking price

\- View personal booking history

\- Cancel bookings

\- Restore available seats after cancellation

\- Prevent booking after an event has started



\## Project Structure



```text

Incubyte\_Event\_Ticket\_Booking/

│

├── backend/

│   ├── config/

│   ├── ticketing/

│   ├── manage.py

│   └── pytest.ini

│

├── frontend/

│   ├── public/

│   ├── src/

│   ├── package.json

│   └── vite.config.js

│

├── .gitignore

└── README.md

```



\## Setup and Installation



\### 1. Clone the repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd Incubyte\_Event\_Ticket\_Booking

```



\### 2. Backend Setup



Open a terminal in the project root.



```bash

cd backend

python -m venv .venv

```



Activate the virtual environment on Windows:



```powershell

.venv\\Scripts\\Activate.ps1

```



Install dependencies:



```bash

pip install django djangorestframework djangorestframework-simplejwt django-cors-headers pytest pytest-django pytest-cov

```



Apply database migrations:



```bash

python manage.py migrate

```



Create an administrator account:



```bash

python manage.py createsuperuser

```



Start the backend server:



```bash

python manage.py runserver

```



Backend URL: http://127.0.0.1:8000/



Django Admin: http://127.0.0.1:8000/admin/



\### 3. Frontend Setup



Open another terminal in the project root.



```bash

cd frontend

npm install

npm run dev

```



Frontend URL: http://localhost:5173/



\## API Endpoints



\### Authentication



| Method | Endpoint | Description |

|---|---|---|

| POST | `/api/auth/register` | Register a user |

| POST | `/api/auth/login` | Login and obtain JWT |

| POST | `/api/auth/refresh` | Refresh JWT |



\### Events



| Method | Endpoint | Description |

|---|---|---|

| GET | `/api/events` | View events |

| POST | `/api/events` | Create event (admin) |

| GET | `/api/events/search` | Search and filter events |

| PUT | `/api/events/{id}` | Update event (admin) |

| DELETE | `/api/events/{id}` | Delete event (admin) |

| POST | `/api/events/{id}/add-seats` | Add seats (admin) |



\### Bookings



| Method | Endpoint | Description |

|---|---|---|

| POST | `/api/events/{id}/book` | Book tickets |

| GET | `/api/bookings/me` | View personal bookings |

| POST | `/api/bookings/{id}/cancel` | Cancel a booking |



Protected endpoints require a valid JWT access token.



\## Running Tests



From the backend directory:



```bash

python -m pytest

```



To check the Django project:



```bash

python manage.py check

```



\### Test Results



Latest test run: \*\*36 tests passed\*\*.



\## My AI Usage



I used ChatGPT as an AI assistance tool during development.



AI assistance was used for understanding requirements, discussing application design, learning Django REST Framework and React concepts, debugging errors, reviewing implementation approaches, and improving project documentation.



I reviewed and tested the implementation while developing the application. I take responsibility for understanding and explaining the code submitted as part of this assessment.



Complete AI conversation exports and relevant prompts are maintained in the `prompts/` directory as required by the assessment.



\## Author



Varsha Mali



MCA Graduate | Python | Django | React | SQL

