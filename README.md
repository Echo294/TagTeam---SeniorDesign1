# TagTeam

### Cooperative Multiplayer Strategy Game

TagTeam is a browser-based cooperative strategy game developed
as a senior design project at Central Michigan University.

Players work together to complete objectives, earn gold,
and unlock upgrades. The project also includes a dedicated
web platform for account management and virtual currency purchases.

## Project Features

### Account Management

- User registration and login
- Password hashing
- Session-based authentication
- Account dashboard
- Virtual currency balance management
- SQLite database integration

### Payment System

- Stripe payment integration
- Four virtual currency purchase packages
- Payment webhook integration
- Automatic account balance updates
- Premium currency intended for cosmetic purchases

### Backend Development

- Seven REST API endpoints
- Flask-based backend architecture
- Database operations
- User account and session management
- Communication between frontend and backend

## System Architecture

The project separates the game, website, and backend
into three main components.

- Unity handles game development.
- HTML, CSS, and JavaScript provide the web interface.
- Flask handles application logic and REST APIs.
- SQLite stores account information and currency balances.
- Stripe handles payment processing.

## Repository Structure

    TagTeam---SeniorDesign1/
    ├── Backend/
    │   └── Backend application and database logic
    ├── Tag Team Website/
    │   └── Frontend website and account interface
    ├── Tag Team/
    │   └── Unity game files
    ├── .gitignore
    └── README.md



## Development Status

### Completed

- [x] User registration
- [x] User authentication
- [x] Database integration
- [x] Account management
- [x] Stripe payment integration
- [x] Virtual currency purchases
- [x] Payment webhook integration

### In Development

- [ ] Complete multiplayer gameplay
- [ ] Game and account system integration
- [ ] Cosmetic item integration
- [ ] Final deployment

## Development Team

Developed collaboratively as a Central Michigan University
Computer Science senior design project.

## Application Screenshots

### Landing Page
![Landing Page](Screenshot%202026-12-02%20233410.png)

### Login and Registration
![Login](Screenshot%202026-12-02%20233519.png)

### Account Dashboard
![Dashboard](Screenshot%202026-12-02%20233541.png)

### Premium Currency Store
![Store](Screenshot%202026-12-02%20233552.png)

