/// API and app configuration constants.
class AppConstants {
  AppConstants._();

  // Change this to your machine's IP when testing on physical device
  static const String baseUrl = 'http://localhost:8000'; // Web / iOS simulator
  // static const String baseUrl = 'http://10.0.2.2:8000'; // Android emulator
  // static const String baseUrl = 'http://192.168.x.x:8000'; // physical device

  static const String apiPrefix = '/api';

  // Auth endpoints
  static const String loginUrl = '$apiPrefix/auth/login/';
  static const String registerUrl = '$apiPrefix/auth/register/';
  static const String tokenRefreshUrl = '$apiPrefix/auth/token/refresh/';
  static const String profileUrl = '$apiPrefix/auth/profile/';
  static const String dashboardUrl = '$apiPrefix/auth/dashboard/';

  // Academic endpoints
  static const String enrollmentsUrl = '$apiPrefix/academics/my-enrollments/';
  static const String scheduleUrl = '$apiPrefix/academics/my-schedule/';
  static const String modulesUrl = '$apiPrefix/academics/modules/';
  static const String groupsUrl = '$apiPrefix/academics/groups/';

  // Attendance endpoints
  static const String scanQrUrl = '$apiPrefix/attendance/scan/';
  static const String attendanceHistoryUrl = '$apiPrefix/attendance/history/';
  static const String attendanceSessionsUrl = '$apiPrefix/attendance/sessions/';
  static const String analyticsUrl = '$apiPrefix/attendance/analytics/';

  // Assignments endpoints
  static const String assignmentsUrl = '$apiPrefix/assignments/assignments/';
  static const String submissionsUrl = '$apiPrefix/assignments/submissions/';
  static const String mySubmissionsUrl = '$apiPrefix/assignments/my-submissions/';

  // Documents endpoints
  static const String certificatesUrl = '$apiPrefix/documents/certificates/';
  static const String formsUrl = '$apiPrefix/documents/forms/';

  // Notifications endpoints
  static const String notificationsUrl = '$apiPrefix/notifications/';
  static const String unreadCountUrl = '$apiPrefix/notifications/unread-count/';

  // Rankings endpoints
  static const String rankingsUrl = '$apiPrefix/rankings/';
  static const String myRankingUrl = '$apiPrefix/rankings/me/';
}
