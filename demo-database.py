import os
import sqlite3

DATA_DIR = "data"
DB_PATH = os.path.join(DATA_DIR, "demo.db")


def build_demo_database(db_path: str = DB_PATH) -> None:
    """Generates a fully synthetic SQLite database for competition demos."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    # Remove existing demo DB to ensure a clean slate
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Enable foreign key constraints
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Create Tables
    cursor.executescript(
        """
    CREATE TABLE organizations (
        org_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        sector TEXT NOT NULL,
        headquarters_city TEXT NOT NULL
    );

    CREATE TABLE researchers (
        researcher_id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        role TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        org_id INTEGER NOT NULL,
        FOREIGN KEY (org_id) REFERENCES organizations (org_id)
    );

    CREATE TABLE projects (
        project_id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        topic TEXT NOT NULL,
        budget INTEGER NOT NULL,
        status TEXT NOT NULL,
        lead_researcher_id INTEGER NOT NULL,
        FOREIGN KEY (lead_researcher_id) REFERENCES researchers (researcher_id)
    );

    CREATE TABLE events (
        event_id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_name TEXT NOT NULL,
        location TEXT NOT NULL,
        year INTEGER NOT NULL,
        project_id INTEGER NOT NULL,
        FOREIGN KEY (project_id) REFERENCES projects (project_id)
    );

    CREATE TABLE partnerships (
        partnership_id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER NOT NULL,
        partner_org_id INTEGER NOT NULL,
        funding_provided INTEGER NOT NULL,
        FOREIGN KEY (project_id) REFERENCES projects (project_id),
        FOREIGN KEY (partner_org_id) REFERENCES organizations (org_id)
    );
    """
    )

    # 2. Seed Fictional Data
    organizations = [
        (1, "Aetherius Energy Institute", "Clean Tech", "Verdant City"),
        (2, "Apex BioLabs", "Healthcare AI", "Nova Haven"),
        (3, "Nebula Quantum Analytics", "Computing", "Orbit City"),
        (4, "Horizon Robotics", "Automation", "Echo Valley"),
        (5, "Solaria Environmental Systems", "Sustainability", "Verdant City"),
    ]

    researchers = [
        (
            1,
            "Dr. Elena Vance",
            "Lead Physicist",
            "elena.vance@aetherius.test",
            1,
        ),
        (2, "Marcus Aurelius Vance", "Data Scientist", "marcus.v@apex.test", 2),
        (
            3,
            "Sora Takahashi",
            "Quantum Engineer",
            "sora.t@nebulaq.test",
            3,
        ),
        (
            4,
            "Amara Okafor",
            "Robotics Director",
            "amara.o@horizon.test",
            4,
        ),
        (
            5,
            "Liam O'Connor",
            "Environmental Scientist",
            "liam.c@solaria.test",
            5,
        ),
    ]

    projects = [
        (
            101,
            "Project Zero Emission",
            "Grid Energy Storage",
            2500000,
            "Active",
            1,
        ),
        (
            102,
            "Neural Micro-Diagnostic",
            "On-Device Medical Diagnostics",
            1800000,
            "Active",
            2,
        ),
        (
            103,
            "Fault-Tolerant Qubit Engine",
            "Quantum Processing",
            4200000,
            "Planning",
            3,
        ),
        (
            104,
            "Autonomous Search Rover",
            "Disaster Response Robotics",
            1200000,
            "Completed",
            4,
        ),
        (
            105,
            "Micro-Algae Carbon Sink",
            "Carbon Capture",
            950000,
            "Active",
            5,
        ),
    ]

    events = [
        (
            201,
            "Global Clean Energy Summit",
            "Verdant City Convention Center",
            2025,
            101,
        ),
        (
            202,
            "BioAI Innovation Expo",
            "Nova Haven Tech Dome",
            2025,
            102,
        ),
        (
            203,
            "International Quantum Symposium",
            "Orbit City Auditorium",
            2026,
            103,
        ),
        (
            204,
            "Robotics Field Demonstration",
            "Echo Valley Proving Grounds",
            2024,
            104,
        ),
        (
            205,
            "Sustainability Tech Showcase",
            "Verdant City Hall",
            2026,
            105,
        ),
    ]

    partnerships = [
        (1, 101, 5, 500000),  # Solaria co-funds Zero Emission
        (2, 102, 3, 300000),  # Nebula co-funds Neural Micro-Diagnostic
        (3, 103, 1, 1000000),  # Aetherius co-funds Quantum Engine
        (4, 104, 2, 250000),  # Apex co-funds Search Rover
        (5, 105, 1, 150000),  # Aetherius co-funds Micro-Algae Sink
    ]

    cursor.executemany(
        "INSERT INTO organizations VALUES (?,?,?,?)", organizations
    )
    cursor.executemany("INSERT INTO researchers VALUES (?,?,?,?,?)", researchers)
    cursor.executemany("INSERT INTO projects VALUES (?,?,?,?,?,?)", projects)
    cursor.executemany("INSERT INTO events VALUES (?,?,?,?,?)", events)
    cursor.executemany("INSERT INTO partnerships VALUES (?,?,?,?)", partnerships)

    conn.commit()
    conn.close()
    print(f"Successfully generated synthetic demo database at: {db_path}")


if __name__ == "__main__":
    build_demo_database()
