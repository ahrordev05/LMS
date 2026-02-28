import 'package:flutter/foundation.dart';
import '../models/user.dart';
import '../services/api_client.dart';
import '../utils/constants.dart';
import '../utils/secure_storage.dart';

/// Manages authentication state, user profile, and dashboard data.
class AuthProvider extends ChangeNotifier {
  UserModel? _user;
  DashboardData? _dashboardData;
  bool _isLoading = false;
  bool _isLoggedIn = false;
  String? _error;

  UserModel? get user => _user;
  DashboardData? get dashboardData => _dashboardData;
  bool get isLoading => _isLoading;
  bool get isLoggedIn => _isLoggedIn;
  String? get error => _error;

  final _api = ApiClient();

  /// Check if we have stored tokens on app start.
  Future<bool> tryAutoLogin() async {
    final hasToken = await SecureStorage.hasTokens();
    if (!hasToken) return false;

    try {
      _isLoading = true;
      notifyListeners();

      final data = await _api.get(AppConstants.dashboardUrl);
      _dashboardData = DashboardData.fromJson(data);
      _user = _dashboardData!.user;
      _isLoggedIn = true;
      _error = null;
    } catch (e) {
      await SecureStorage.clearTokens();
      _isLoggedIn = false;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
    return _isLoggedIn;
  }

  /// Login with email and password.
  Future<bool> login(String email, String password) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final response = await _api.postNoAuth(
        AppConstants.loginUrl,
        body: {'email': email, 'password': password},
      );

      await SecureStorage.saveTokens(
        access: response['access'],
        refresh: response['refresh'],
      );

      _user = UserModel.fromJson(response['user']);
      _isLoggedIn = true;

      // Load dashboard data
      await refreshDashboard();

      return true;
    } on ApiException catch (e) {
      _error = e.message;
      return false;
    } catch (e) {
      _error = 'Connection failed. Please check your network.';
      return false;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Refresh dashboard data.
  Future<void> refreshDashboard() async {
    try {
      final data = await _api.get(AppConstants.dashboardUrl);
      _dashboardData = DashboardData.fromJson(data);
      _user = _dashboardData!.user;
      notifyListeners();
    } catch (_) {}
  }

  /// Logout.
  Future<void> logout() async {
    await SecureStorage.clearTokens();
    _user = null;
    _dashboardData = null;
    _isLoggedIn = false;
    _error = null;
    notifyListeners();
  }
}
