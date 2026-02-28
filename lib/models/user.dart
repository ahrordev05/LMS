/// User model matching the Django User + profiles.
class UserModel {
  final int id;
  final String email;
  final String username;
  final String firstName;
  final String lastName;
  final String fullName;
  final String role;
  final String phone;
  final String? avatar;
  final StudentProfile? studentProfile;
  final ProfessorProfile? professorProfile;
  final String dateJoined;

  UserModel({
    required this.id,
    required this.email,
    required this.username,
    required this.firstName,
    required this.lastName,
    required this.fullName,
    required this.role,
    this.phone = '',
    this.avatar,
    this.studentProfile,
    this.professorProfile,
    required this.dateJoined,
  });

  bool get isStudent => role == 'student';
  bool get isProfessor => role == 'professor';
  bool get isAdmin => role == 'admin';

  factory UserModel.fromJson(Map<String, dynamic> json) {
    return UserModel(
      id: json['id'],
      email: json['email'],
      username: json['username'],
      firstName: json['first_name'] ?? '',
      lastName: json['last_name'] ?? '',
      fullName: json['full_name'] ?? '',
      role: json['role'] ?? 'student',
      phone: json['phone'] ?? '',
      avatar: json['avatar'],
      studentProfile: json['student_profile'] != null
          ? StudentProfile.fromJson(json['student_profile'])
          : null,
      professorProfile: json['professor_profile'] != null
          ? ProfessorProfile.fromJson(json['professor_profile'])
          : null,
      dateJoined: json['date_joined'] ?? '',
    );
  }
}

class StudentProfile {
  final String studentId;
  final String department;
  final int year;
  final double gpa;
  final int? groupId;
  final String? groupName;

  StudentProfile({
    required this.studentId,
    required this.department,
    required this.year,
    required this.gpa,
    this.groupId,
    this.groupName,
  });

  factory StudentProfile.fromJson(Map<String, dynamic> json) {
    return StudentProfile(
      studentId: json['student_id'] ?? '',
      department: json['department'] ?? '',
      year: json['year'] ?? 1,
      gpa: double.tryParse(json['gpa'].toString()) ?? 0.0,
      groupId: json['group'],
      groupName: json['group_name'],
    );
  }
}

class ProfessorProfile {
  final String employeeId;
  final String department;
  final String title;

  ProfessorProfile({
    required this.employeeId,
    required this.department,
    required this.title,
  });

  factory ProfessorProfile.fromJson(Map<String, dynamic> json) {
    return ProfessorProfile(
      employeeId: json['employee_id'] ?? '',
      department: json['department'] ?? '',
      title: json['title'] ?? '',
    );
  }
}

/// Dashboard aggregated data
class DashboardData {
  final UserModel user;
  final double gpa;
  final double attendanceRate;
  final int activeModules;
  final int unreadNotifications;

  DashboardData({
    required this.user,
    required this.gpa,
    required this.attendanceRate,
    required this.activeModules,
    required this.unreadNotifications,
  });

  factory DashboardData.fromJson(Map<String, dynamic> json) {
    return DashboardData(
      user: UserModel.fromJson(json['user']),
      gpa: (json['gpa'] ?? 0).toDouble(),
      attendanceRate: (json['attendance_rate'] ?? 0).toDouble(),
      activeModules: json['active_modules'] ?? 0,
      unreadNotifications: json['unread_notifications'] ?? 0,
    );
  }
}
