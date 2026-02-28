/// Assignment model
class AssignmentModel {
  final int id;
  final int moduleId;
  final String moduleCode;
  final String title;
  final String description;
  final String dueDate;
  final int maxScore;
  final bool isPublished;
  final String createdAt;

  AssignmentModel({
    required this.id,
    required this.moduleId,
    this.moduleCode = '',
    required this.title,
    required this.description,
    required this.dueDate,
    this.maxScore = 100,
    this.isPublished = true,
    required this.createdAt,
  });

  factory AssignmentModel.fromJson(Map<String, dynamic> json) {
    return AssignmentModel(
      id: json['id'],
      moduleId: json['module'] ?? 0,
      moduleCode: json['module_code'] ?? '',
      title: json['title'] ?? '',
      description: json['description'] ?? '',
      dueDate: json['due_date'] ?? '',
      maxScore: json['max_score'] ?? 100,
      isPublished: json['is_published'] ?? true,
      createdAt: json['created_at'] ?? '',
    );
  }
}

/// Submission model
class SubmissionModel {
  final int id;
  final int assignmentId;
  final String assignmentTitle;
  final String status;
  final int? score;
  final String feedback;
  final String submittedAt;

  SubmissionModel({
    required this.id,
    required this.assignmentId,
    this.assignmentTitle = '',
    required this.status,
    this.score,
    this.feedback = '',
    required this.submittedAt,
  });

  factory SubmissionModel.fromJson(Map<String, dynamic> json) {
    return SubmissionModel(
      id: json['id'],
      assignmentId: json['assignment'] ?? 0,
      assignmentTitle: json['assignment_title'] ?? '',
      status: json['status'] ?? 'submitted',
      score: json['score'],
      feedback: json['feedback'] ?? '',
      submittedAt: json['submitted_at'] ?? '',
    );
  }
}

/// Notification model
class NotificationModel {
  final int id;
  final String notifType;
  final String title;
  final String body;
  final bool isRead;
  final String createdAt;

  NotificationModel({
    required this.id,
    required this.notifType,
    required this.title,
    required this.body,
    this.isRead = false,
    required this.createdAt,
  });

  factory NotificationModel.fromJson(Map<String, dynamic> json) {
    return NotificationModel(
      id: json['id'],
      notifType: json['notif_type'] ?? 'system',
      title: json['title'] ?? '',
      body: json['body'] ?? '',
      isRead: json['is_read'] ?? false,
      createdAt: json['created_at'] ?? '',
    );
  }
}

/// Ranking model
class RankingModel {
  final int id;
  final int studentId;
  final String studentName;
  final String? studentAvatar;
  final String rankType;
  final int rank;
  final double score;
  final int totalStudents;
  final String department;
  final String semester;

  RankingModel({
    required this.id,
    required this.studentId,
    required this.studentName,
    this.studentAvatar,
    required this.rankType,
    required this.rank,
    required this.score,
    required this.totalStudents,
    this.department = '',
    this.semester = '',
  });

  factory RankingModel.fromJson(Map<String, dynamic> json) {
    final studentInfo = json['student_info'] as Map<String, dynamic>?;
    return RankingModel(
      id: json['id'],
      studentId: json['student'] ?? 0,
      studentName: studentInfo?['full_name'] ?? '',
      studentAvatar: studentInfo?['avatar'],
      rankType: json['rank_type'] ?? 'gpa',
      rank: json['rank'] ?? 0,
      score: double.tryParse(json['score'].toString()) ?? 0.0,
      totalStudents: json['total_students'] ?? 0,
      department: json['department'] ?? '',
      semester: json['semester'] ?? '',
    );
  }
}

/// Certificate model
class CertificateModel {
  final int id;
  final String certType;
  final String certTypeDisplay;
  final String status;
  final String statusDisplay;
  final String? file;
  final int? fileSize;
  final String requestedAt;
  final String? generatedAt;

  CertificateModel({
    required this.id,
    required this.certType,
    required this.certTypeDisplay,
    required this.status,
    required this.statusDisplay,
    this.file,
    this.fileSize,
    required this.requestedAt,
    this.generatedAt,
  });

  factory CertificateModel.fromJson(Map<String, dynamic> json) {
    return CertificateModel(
      id: json['id'],
      certType: json['cert_type'] ?? '',
      certTypeDisplay: json['cert_type_display'] ?? '',
      status: json['status'] ?? 'pending',
      statusDisplay: json['status_display'] ?? '',
      file: json['file'],
      fileSize: json['file_size'],
      requestedAt: json['requested_at'] ?? '',
      generatedAt: json['generated_at'],
    );
  }

  String get fileSizeFormatted {
    if (fileSize == null) return '';
    if (fileSize! < 1024) return '${fileSize}B';
    if (fileSize! < 1048576) return '${(fileSize! / 1024).toStringAsFixed(1)} KB';
    return '${(fileSize! / 1048576).toStringAsFixed(1)} MB';
  }
}

/// Academic Form model
class AcademicFormModel {
  final int id;
  final String formType;
  final String formTypeDisplay;
  final String status;
  final String statusDisplay;
  final String reason;
  final String? reviewerName;
  final String? reviewerNotes;
  final String? submittedAt;
  final String createdAt;

  AcademicFormModel({
    required this.id,
    required this.formType,
    required this.formTypeDisplay,
    required this.status,
    required this.statusDisplay,
    this.reason = '',
    this.reviewerName,
    this.reviewerNotes,
    this.submittedAt,
    required this.createdAt,
  });

  factory AcademicFormModel.fromJson(Map<String, dynamic> json) {
    return AcademicFormModel(
      id: json['id'],
      formType: json['form_type'] ?? '',
      formTypeDisplay: json['form_type_display'] ?? '',
      status: json['status'] ?? 'draft',
      statusDisplay: json['status_display'] ?? '',
      reason: json['reason'] ?? '',
      reviewerName: json['reviewer_name'],
      reviewerNotes: json['reviewer_notes'],
      submittedAt: json['submitted_at'],
      createdAt: json['created_at'] ?? '',
    );
  }
}
