"""Management command to seed the database with realistic test data."""
from datetime import time, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone

from users.models import User, StudentProfile, ProfessorProfile
from academics.models import Group, Module, Enrollment, Schedule
from assignments.models import Assignment, Submission
from notifications.models import Notification
from rankings.models import Ranking


class Command(BaseCommand):
    help = "Seed database with realistic university LMS data"

    def handle(self, *args, **options):
        self.stdout.write("🌱 Seeding database...")

        # ── Groups ───────────────────────────────────────────────
        cs22 = Group.objects.get_or_create(name="CS-22", defaults={"department": "Computer Science", "year": 2, "capacity": 25})[0]
        cs21 = Group.objects.get_or_create(name="CS-21", defaults={"department": "Computer Science", "year": 3, "capacity": 25})[0]
        ce22 = Group.objects.get_or_create(name="CE-22", defaults={"department": "Civil Engineering", "year": 2, "capacity": 30})[0]
        self.stdout.write(f"  ✅ Groups: {Group.objects.count()}")

        # ── Professors ───────────────────────────────────────────
        professors_data = [
            {"email": "elena@university.edu", "first_name": "Elena", "last_name": "Rodriguez", "employee_id": "P001", "department": "Computer Science", "title": "professor"},
            {"email": "michael@university.edu", "first_name": "Michael", "last_name": "Chen", "employee_id": "P002", "department": "Computer Science", "title": "doctor"},
            {"email": "sarah@university.edu", "first_name": "Sarah", "last_name": "Jenkins", "employee_id": "P003", "department": "Computer Science", "title": "professor"},
            {"email": "robert@university.edu", "first_name": "Robert", "last_name": "Vance", "employee_id": "P004", "department": "Computer Science", "title": "doctor"},
        ]
        professors = []
        for pd in professors_data:
            user, created = User.objects.get_or_create(
                email=pd["email"],
                defaults={
                    "username": pd["email"].split("@")[0],
                    "first_name": pd["first_name"],
                    "last_name": pd["last_name"],
                    "role": "professor",
                },
            )
            if created:
                user.set_password("prof2026!")
                user.save()
            ProfessorProfile.objects.get_or_create(
                user=user,
                defaults={"employee_id": pd["employee_id"], "department": pd["department"], "title": pd["title"]},
            )
            professors.append(user)
        self.stdout.write(f"  ✅ Professors: {len(professors)}")

        # ── Students ─────────────────────────────────────────────
        students_data = [
            {"email": "alexander@student.university.edu", "first_name": "Alexander", "last_name": "Johnson", "student_id": "2024-8842", "gpa": "3.85", "group": cs22},
            {"email": "sarah.c@student.university.edu", "first_name": "Sarah", "last_name": "Connor", "student_id": "2024-8843", "gpa": "3.98", "group": cs22},
            {"email": "marcus@student.university.edu", "first_name": "Marcus", "last_name": "Wright", "student_id": "2024-8844", "gpa": "3.95", "group": ce22},
            {"email": "kyle@student.university.edu", "first_name": "Kyle", "last_name": "Reese", "student_id": "2024-8845", "gpa": "3.92", "group": cs22},
            {"email": "katherine@student.university.edu", "first_name": "Katherine", "last_name": "Brewster", "student_id": "2024-8846", "gpa": "3.90", "group": cs22},
            {"email": "cameron@student.university.edu", "first_name": "Cameron", "last_name": "Phillips", "student_id": "2024-8847", "gpa": "3.82", "group": cs21},
            {"email": "felix@student.university.edu", "first_name": "Felix", "last_name": "Graham", "student_id": "2024-8848", "gpa": "3.78", "group": cs22},
            {"email": "marcus.t@student.university.edu", "first_name": "Marcus", "last_name": "Thorne", "student_id": "2024-8849", "gpa": "3.65", "group": cs22},
        ]
        students = []
        for sd in students_data:
            user, created = User.objects.get_or_create(
                email=sd["email"],
                defaults={
                    "username": sd["email"].split("@")[0],
                    "first_name": sd["first_name"],
                    "last_name": sd["last_name"],
                    "role": "student",
                },
            )
            if created:
                user.set_password("student2026!")
                user.save()
            StudentProfile.objects.get_or_create(
                user=user,
                defaults={
                    "student_id": sd["student_id"],
                    "department": "Computer Science",
                    "year": 2,
                    "gpa": Decimal(sd["gpa"]),
                    "group": sd["group"],
                },
            )
            students.append(user)
        self.stdout.write(f"  ✅ Students: {len(students)}")

        # ── Admin User ───────────────────────────────────────────
        admin_user, created = User.objects.get_or_create(
            email="admin@university.edu",
            defaults={
                "username": "admin",
                "first_name": "System",
                "last_name": "Admin",
                "role": "admin",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin_user.set_password("admin2026!")
            admin_user.save()
        self.stdout.write("  ✅ Admin user created")

        # ── Modules ──────────────────────────────────────────────
        modules_data = [
            {"code": "CS201", "title": "Advanced Data Structures", "credits": 4, "semester": "Spring 2024", "professor": professors[0], "icon": "analytics"},
            {"code": "CS202", "title": "Software Architecture", "credits": 3, "semester": "Spring 2024", "professor": professors[1], "icon": "architecture"},
            {"code": "CS203", "title": "Artificial Intelligence", "credits": 4, "semester": "Spring 2024", "professor": professors[2], "icon": "psychology"},
            {"code": "CS204", "title": "Cyber Security Basics", "credits": 3, "semester": "Spring 2024", "professor": professors[3], "icon": "security"},
            {"code": "CS101", "title": "Intro to Data Science", "credits": 3, "semester": "Spring 2024", "professor": professors[0], "icon": "data_usage"},
        ]
        modules = []
        for md in modules_data:
            m, _ = Module.objects.get_or_create(code=md["code"], defaults=md)
            modules.append(m)
        self.stdout.write(f"  ✅ Modules: {len(modules)}")

        # ── Schedules ────────────────────────────────────────────
        schedules_data = [
            {"module": modules[0], "day_of_week": 0, "start_time": time(9, 30), "end_time": time(11, 0), "room": "Room 402B", "building": "Building A"},
            {"module": modules[1], "day_of_week": 0, "start_time": time(15, 30), "end_time": time(17, 0), "room": "Room 205", "building": "Building B"},
            {"module": modules[2], "day_of_week": 1, "start_time": time(11, 15), "end_time": time(12, 45), "room": "Hall A", "building": "Main Building"},
            {"module": modules[3], "day_of_week": 2, "start_time": time(13, 0), "end_time": time(14, 30), "room": "SecLab 10", "building": "Building C"},
            {"module": modules[4], "day_of_week": 3, "start_time": time(8, 30), "end_time": time(10, 0), "room": "Lab 402", "building": "Building A"},
            {"module": modules[2], "day_of_week": 3, "start_time": time(10, 15), "end_time": time(11, 45), "room": "Grand Hall A", "building": "Main Building"},
        ]
        for sd in schedules_data:
            Schedule.objects.get_or_create(
                module=sd["module"], day_of_week=sd["day_of_week"], start_time=sd["start_time"],
                defaults=sd,
            )
        self.stdout.write(f"  ✅ Schedules: {Schedule.objects.count()}")

        # ── Enrollments ──────────────────────────────────────────
        alex = students[0]  # Alexander Johnson — main user
        for i, m in enumerate(modules[:3]):
            progress = [0.75, 0.42, 0.90][i]
            Enrollment.objects.get_or_create(
                student=alex, module=m,
                defaults={"status": "active", "progress": progress},
            )
        Enrollment.objects.get_or_create(
            student=alex, module=modules[3],
            defaults={"status": "upcoming", "progress": 0.0},
        )
        # Enroll other students too
        for s in students[1:5]:
            for m in modules[:3]:
                Enrollment.objects.get_or_create(student=s, module=m, defaults={"status": "active", "progress": 0.5})
        self.stdout.write(f"  ✅ Enrollments: {Enrollment.objects.count()}")

        # ── Assignments ──────────────────────────────────────────
        now = timezone.now()
        a1, _ = Assignment.objects.get_or_create(
            module=modules[0], title="Assignment 1: Sorting",
            defaults={"description": "Implement 3 sorting algorithms in Java.", "due_date": now - timedelta(days=30), "max_score": 100},
        )
        a2, _ = Assignment.objects.get_or_create(
            module=modules[0], title="Quiz: Complexity",
            defaults={"description": "Weekly quiz covering Big O notation.", "due_date": now - timedelta(days=7), "max_score": 50},
        )
        a3, _ = Assignment.objects.get_or_create(
            module=modules[2], title="AI Project: Minimax",
            defaults={"description": "Implement Minimax algorithm for Tic-Tac-Toe.", "due_date": now + timedelta(days=14), "max_score": 100},
        )

        Submission.objects.get_or_create(
            assignment=a1, student=alex,
            defaults={"status": "graded", "score": 95, "feedback": "Excellent work!", "graded_at": now - timedelta(days=25)},
        )
        Submission.objects.get_or_create(
            assignment=a2, student=alex,
            defaults={"status": "submitted"},
        )
        self.stdout.write(f"  ✅ Assignments: {Assignment.objects.count()}, Submissions: {Submission.objects.count()}")

        # ── Notifications ────────────────────────────────────────
        notifications_data = [
            {"title": "New Library Operating Hours for Finals Week", "body": "Starting Monday, the central library will be open 24/7 to accommodate study sessions during the finals period.", "notif_type": "announcement"},
            {"title": "Campus Network Maintenance Notice", "body": "Scheduled downtime for the main LMS servers this Saturday between 12:00 AM and 6:00 AM.", "notif_type": "system"},
            {"title": "Winter Sports Fest Registrations Open", "body": "The annual inter-departmental sports tournament is back! Sign up your teams before Nov 1.", "notif_type": "announcement"},
            {"title": "Assignment Graded: Sorting", "body": "Your Assignment 1: Sorting has been graded. Score: 95/100.", "notif_type": "grade"},
        ]
        for nd in notifications_data:
            Notification.objects.get_or_create(
                recipient=alex, title=nd["title"],
                defaults={"body": nd["body"], "notif_type": nd["notif_type"]},
            )
        self.stdout.write(f"  ✅ Notifications: {Notification.objects.count()}")

        # ── Rankings ─────────────────────────────────────────────
        rankings_data = [
            (students[1], 1, "3.98"),  # Sarah Connor
            (students[2], 2, "3.95"),  # Marcus Wright
            (students[3], 3, "3.92"),  # Kyle Reese
            (students[4], 4, "3.90"),  # Katherine Brewster
            (students[0], 5, "3.85"),  # Alexander Johnson
            (students[5], 6, "3.82"),  # Cameron Phillips
            (students[6], 7, "3.78"),  # Felix Graham
            (students[7], 8, "3.65"),  # Marcus Thorne
        ]
        for student, rank, gpa in rankings_data:
            profile = student.student_profile
            Ranking.objects.get_or_create(
                student=student, rank_type="gpa", semester="Spring 2024",
                defaults={
                    "rank": rank,
                    "score": Decimal(gpa),
                    "total_students": len(rankings_data),
                    "department": profile.department,
                },
            )
        self.stdout.write(f"  ✅ Rankings: {Ranking.objects.count()}")

        self.stdout.write(self.style.SUCCESS("\n🎉 Database seeded successfully!"))
        self.stdout.write(self.style.SUCCESS("  Student login: alexander@student.university.edu / student2026!"))
        self.stdout.write(self.style.SUCCESS("  Professor login: elena@university.edu / prof2026!"))
        self.stdout.write(self.style.SUCCESS("  Admin login: admin@university.edu / admin2026!"))
