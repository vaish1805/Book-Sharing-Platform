# Book Sharing Application (FastAPI & SQLAlchemy)

A simple web application for managing a peer-to-peer book sharing system. Users can browse available books and send borrow requests, while owners manage their book inventory and approve/return requests.

##  Features

* **User Roles:** Separate experiences for **`user`** (borrower) and **`owner`** (lender).
* **Authentication:** Secure registration and login using FastAPI and **password hashing** (via `passlib`).
* **Book Management (Owner):** Owners can **add new books** and view their current inventory on the dashboard.
* **Borrowing (User):** Users view only **available books** and can initiate a borrow request.
* **Request Lifecycle (Owner):** Owners manage requests by viewing pending requests and clicking **Approve** or **Mark Returned**, updating the book's availability status.
* **History (User):** Users can view their complete borrowing history, including **Pending**, **Approved**, and **Returned** books, along with relevant dates (Requested, Due, Returned).
* **Database:** Data persistence handled by **SQLAlchemy ORM** using a local SQLite file.

---

## 🛠️ Technology Stack

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Backend Framework** | FastAPI | High-performance, async web framework. |
| **Database ORM** | SQLAlchemy | Python SQL toolkit and Object Relational Mapper. |
| **Server** | Uvicorn | ASGI server for running the application. |
| **Templating** | Jinja2 | Used to render the HTML pages. |
| **Frontend Styling** | Bootstrap 5 | Provides a clean, responsive UI. |
| **Security** | passlib | Used for secure password hashing. |

---

##  Setup and Installation
# Create and Activate Virtual Environment
python -m venv venv
venv\Scripts\activate

# Install Dependencies
pip install -r requirements.txt

# Database Initialization
The application uses SQLAlchemy to manage the database. Upon the first run, the database file (book_sharing.db) and all necessary tables (Users, Books, BorrowRequests) will be created automatically based on your models.py definitions.

No manual setup steps are required here.

# Run the Application
uvicorn main:app --reload

4.Initial User Flow
To test the full functionality, you will need at least one owner and one user.

# Owner Setup:

Go to /register and register with role=owner.

Login as the owner and navigate to the Owner Dashboard (/owner/dashboard).

Use the "Add a New Book" section to add a few books to the system.

# User Flow:

Go to /register and register with role=user.

Login as the user.

Go to the Available Books page (/books) and click "Borrow" on a book.

# Owner Action:

Login as the owner again.

In the "Borrow Requests" table, click Approve on the new request.

Once the user is done, the owner can click Mark Returned.