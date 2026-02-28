/// Module model matching Django academics.Module.
class ModuleModel {
  final int id;
  final String code;
  final String title;
  final String description;
  final int credits;
  final String semester;
  final String professorName;
  final String icon;
  final bool isActive;
  final List<ScheduleModel>? schedules;

  ModuleModel({
    required this.id,
    required this.code,
    required this.title,
    this.description = '',
    required this.credits,
    required this.semester,
    required this.professorName,
    this.icon = 'menu_book',
    this.isActive = true,
    this.schedules,
  });

  factory ModuleModel.fromJson(Map<String, dynamic> json) {
    return ModuleModel(
      id: json['id'],
      code: json['code'] ?? '',
      title: json['title'] ?? '',
      description: json['description'] ?? '',
      credits: json['credits'] ?? 3,
      semester: json['semester'] ?? '',
      professorName: json['professor_name'] ?? '',
      icon: json['icon'] ?? 'menu_book',
      isActive: json['is_active'] ?? true,
      schedules: json['schedules'] != null
          ? (json['schedules'] as List).map((s) => ScheduleModel.fromJson(s)).toList()
          : null,
    );
  }
}

/// Enrollment model matching Django academics.Enrollment.
class EnrollmentModel {
  final int id;
  final ModuleModel module;
  final String status;
  final double progress;
  final String finalGrade;
  final String enrolledAt;

  EnrollmentModel({
    required this.id,
    required this.module,
    required this.status,
    required this.progress,
    this.finalGrade = '',
    required this.enrolledAt,
  });

  factory EnrollmentModel.fromJson(Map<String, dynamic> json) {
    return EnrollmentModel(
      id: json['id'],
      module: ModuleModel.fromJson(json['module']),
      status: json['status'] ?? 'active',
      progress: (json['progress'] ?? 0).toDouble(),
      finalGrade: json['final_grade'] ?? '',
      enrolledAt: json['enrolled_at'] ?? '',
    );
  }
}

/// Schedule model matching Django academics.Schedule.
class ScheduleModel {
  final int id;
  final int? moduleId;
  final String moduleCode;
  final String moduleTitle;
  final String professorName;
  final int dayOfWeek;
  final String dayName;
  final String startTime;
  final String endTime;
  final String room;
  final String building;

  ScheduleModel({
    required this.id,
    this.moduleId,
    required this.moduleCode,
    required this.moduleTitle,
    required this.professorName,
    required this.dayOfWeek,
    required this.dayName,
    required this.startTime,
    required this.endTime,
    required this.room,
    this.building = '',
  });

  factory ScheduleModel.fromJson(Map<String, dynamic> json) {
    return ScheduleModel(
      id: json['id'],
      moduleId: json['module'],
      moduleCode: json['module_code'] ?? '',
      moduleTitle: json['module_title'] ?? '',
      professorName: json['professor_name'] ?? '',
      dayOfWeek: json['day_of_week'] ?? 0,
      dayName: json['day_name'] ?? '',
      startTime: json['start_time'] ?? '',
      endTime: json['end_time'] ?? '',
      room: json['room'] ?? '',
      building: json['building'] ?? '',
    );
  }

  /// Format time as "HH:MM"
  String get formattedStartTime {
    if (startTime.length >= 5) return startTime.substring(0, 5);
    return startTime;
  }
}

/// Group model
class GroupModel {
  final int id;
  final String name;
  final String department;
  final int year;
  final int capacity;
  final int? studentCount;

  GroupModel({
    required this.id,
    required this.name,
    required this.department,
    required this.year,
    required this.capacity,
    this.studentCount,
  });

  factory GroupModel.fromJson(Map<String, dynamic> json) {
    return GroupModel(
      id: json['id'],
      name: json['name'] ?? '',
      department: json['department'] ?? '',
      year: json['year'] ?? 1,
      capacity: json['capacity'] ?? 30,
      studentCount: json['student_count'],
    );
  }
}
