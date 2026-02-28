import 'package:flutter/foundation.dart';
import '../models/module.dart';
import '../models/other_models.dart';
import '../services/api_client.dart';
import '../utils/constants.dart';

/// Manages academic data: enrollments, schedule, modules.
class AcademicProvider extends ChangeNotifier {
  List<EnrollmentModel> _enrollments = [];
  List<ScheduleModel> _schedule = [];
  List<RankingModel> _rankings = [];
  List<NotificationModel> _notifications = [];
  List<AssignmentModel> _assignments = [];
  List<CertificateModel> _certificates = [];
  List<AcademicFormModel> _forms = [];
  int _unreadCount = 0;
  bool _isLoading = false;
  String? _error;

  List<EnrollmentModel> get enrollments => _enrollments;
  List<ScheduleModel> get schedule => _schedule;
  List<RankingModel> get rankings => _rankings;
  List<NotificationModel> get notifications => _notifications;
  List<AssignmentModel> get assignments => _assignments;
  List<CertificateModel> get certificates => _certificates;
  List<AcademicFormModel> get forms => _forms;
  int get unreadCount => _unreadCount;
  bool get isLoading => _isLoading;
  String? get error => _error;

  final _api = ApiClient();

  /// Load enrolled modules.
  Future<void> loadEnrollments() async {
    _isLoading = true;
    notifyListeners();
    try {
      final data = await _api.getList(AppConstants.enrollmentsUrl);
      _enrollments = data.map((j) => EnrollmentModel.fromJson(j)).toList();
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Load schedule for the current user.
  Future<void> loadSchedule() async {
    try {
      final data = await _api.getList(AppConstants.scheduleUrl);
      _schedule = data.map((j) => ScheduleModel.fromJson(j)).toList();
      notifyListeners();
    } catch (e) {
      _error = e.toString();
    }
  }

  /// Load leaderboard/rankings.
  Future<void> loadRankings({String type = 'gpa'}) async {
    _isLoading = true;
    notifyListeners();
    try {
      final data = await _api.getList(
        AppConstants.rankingsUrl,
        queryParams: {'rank_type': type},
      );
      _rankings = data.map((j) => RankingModel.fromJson(j)).toList();
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Load notifications.
  Future<void> loadNotifications() async {
    try {
      final data = await _api.getList(AppConstants.notificationsUrl);
      _notifications = data.map((j) => NotificationModel.fromJson(j)).toList();

      final countData = await _api.get(AppConstants.unreadCountUrl);
      _unreadCount = countData['unread_count'] ?? 0;
      notifyListeners();
    } catch (e) {
      _error = e.toString();
    }
  }

  /// Load assignments.
  Future<void> loadAssignments() async {
    try {
      final data = await _api.getList(AppConstants.assignmentsUrl);
      _assignments = data.map((j) => AssignmentModel.fromJson(j)).toList();
      notifyListeners();
    } catch (e) {
      _error = e.toString();
    }
  }

  /// Load certificates.
  Future<void> loadCertificates() async {
    try {
      final data = await _api.getList(AppConstants.certificatesUrl);
      _certificates = data.map((j) => CertificateModel.fromJson(j)).toList();
      notifyListeners();
    } catch (e) {
      _error = e.toString();
    }
  }

  /// Request a new certificate.
  Future<CertificateModel?> requestCertificate(String certType) async {
    try {
      final data = await _api.post(
        AppConstants.certificatesUrl,
        body: {'cert_type': certType},
      );
      final cert = CertificateModel.fromJson(data);
      _certificates.insert(0, cert);
      notifyListeners();
      return cert;
    } catch (e) {
      _error = e.toString();
      return null;
    }
  }

  /// Generate a certificate PDF.
  Future<CertificateModel?> generateCertificate(int certId) async {
    try {
      final data = await _api.post('${AppConstants.certificatesUrl}$certId/generate/');
      final cert = CertificateModel.fromJson(data);
      final idx = _certificates.indexWhere((c) => c.id == certId);
      if (idx >= 0) _certificates[idx] = cert;
      notifyListeners();
      return cert;
    } catch (e) {
      _error = e.toString();
      return null;
    }
  }

  /// Load academic forms.
  Future<void> loadForms() async {
    try {
      final data = await _api.getList(AppConstants.formsUrl);
      _forms = data.map((j) => AcademicFormModel.fromJson(j)).toList();
      notifyListeners();
    } catch (e) {
      _error = e.toString();
    }
  }

  /// Submit a new academic form.
  Future<AcademicFormModel?> submitForm({
    required String formType,
    required String reason,
    Map<String, dynamic>? data,
  }) async {
    try {
      final response = await _api.post(AppConstants.formsUrl, body: {
        'form_type': formType,
        'reason': reason,
        'data': ?data,
      });
      // Submit it immediately
      final formId = response['id'];
      final submitData = await _api.post('${AppConstants.formsUrl}$formId/submit/');
      final form = AcademicFormModel.fromJson(submitData);
      _forms.insert(0, form);
      notifyListeners();
      return form;
    } catch (e) {
      _error = e.toString();
      return null;
    }
  }

  /// Mark notification as read.
  Future<void> markNotificationRead(int notifId) async {
    try {
      await _api.post('${AppConstants.notificationsUrl}$notifId/read/');
      final idx = _notifications.indexWhere((n) => n.id == notifId);
      if (idx >= 0) {
        _notifications[idx] = NotificationModel(
          id: _notifications[idx].id,
          notifType: _notifications[idx].notifType,
          title: _notifications[idx].title,
          body: _notifications[idx].body,
          isRead: true,
          createdAt: _notifications[idx].createdAt,
        );
        _unreadCount = _unreadCount > 0 ? _unreadCount - 1 : 0;
        notifyListeners();
      }
    } catch (_) {}
  }

  /// Scan QR for attendance.
  Future<Map<String, dynamic>?> scanAttendance({
    required String qrCode,
    double? latitude,
    double? longitude,
    String? deviceInfo,
  }) async {
    try {
      final data = await _api.post(AppConstants.scanQrUrl, body: {
        'qr_code': qrCode,
        'latitude': ?latitude,
        'longitude': ?longitude,
        'device_info': ?deviceInfo,
      });
      return data;
    } catch (e) {
      _error = e.toString();
      return null;
    }
  }

  /// Load all data at once.
  Future<void> loadAll() async {
    await Future.wait([
      loadEnrollments(),
      loadSchedule(),
      loadNotifications(),
      loadAssignments(),
    ]);
  }
}
