import 'dart:convert';
import 'package:http/http.dart' as http;
import '../utils/constants.dart';
import '../utils/secure_storage.dart';

/// Central HTTP client with JWT token injection and refresh.
class ApiClient {
  static final ApiClient _instance = ApiClient._();
  factory ApiClient() => _instance;
  ApiClient._();

  /// GET request with auth headers.
  Future<Map<String, dynamic>> get(String endpoint, {Map<String, String>? queryParams}) async {
    final uri = _buildUri(endpoint, queryParams);
    final response = await http.get(uri, headers: await _authHeaders());
    return _handleResponse(response);
  }

  /// GET request returning a paginated list.
  Future<List<dynamic>> getList(String endpoint, {Map<String, String>? queryParams}) async {
    final data = await get(endpoint, queryParams: queryParams);
    return data['results'] as List<dynamic>? ?? [];
  }

  /// GET request returning a raw JSON array (non-paginated).
  Future<List<dynamic>> getRawList(String endpoint, {Map<String, String>? queryParams}) async {
    final uri = _buildUri(endpoint, queryParams);
    final response = await http.get(uri, headers: await _authHeaders());
    if (response.statusCode >= 200 && response.statusCode < 300) {
      if (response.body.isEmpty) return [];
      final decoded = jsonDecode(response.body);
      if (decoded is List) return decoded;
      if (decoded is Map && decoded.containsKey('results')) return decoded['results'] as List;
      return [decoded];
    }
    throw ApiException(response.statusCode, response.body);
  }

  /// POST request with JSON body.
  Future<Map<String, dynamic>> post(String endpoint, {Map<String, dynamic>? body}) async {
    final uri = _buildUri(endpoint);
    final response = await http.post(
      uri,
      headers: await _authHeaders(json: true),
      body: body != null ? jsonEncode(body) : null,
    );
    return _handleResponse(response);
  }

  /// POST with no auth (for login/register).
  Future<Map<String, dynamic>> postNoAuth(String endpoint, {required Map<String, dynamic> body}) async {
    final uri = _buildUri(endpoint);
    final response = await http.post(
      uri,
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode(body),
    );
    return _handleResponse(response);
  }

  /// PATCH request.
  Future<Map<String, dynamic>> patch(String endpoint, {Map<String, dynamic>? body}) async {
    final uri = _buildUri(endpoint);
    final response = await http.patch(
      uri,
      headers: await _authHeaders(json: true),
      body: body != null ? jsonEncode(body) : null,
    );
    return _handleResponse(response);
  }

  /// DELETE request.
  Future<void> delete(String endpoint) async {
    final uri = _buildUri(endpoint);
    final response = await http.delete(uri, headers: await _authHeaders());
    if (response.statusCode >= 400) {
      throw ApiException(response.statusCode, response.body);
    }
  }

  Uri _buildUri(String endpoint, [Map<String, String>? queryParams]) {
    final base = AppConstants.baseUrl + endpoint;
    final uri = Uri.parse(base);
    if (queryParams != null && queryParams.isNotEmpty) {
      return uri.replace(queryParameters: queryParams);
    }
    return uri;
  }

  Future<Map<String, String>> _authHeaders({bool json = false}) async {
    final token = await SecureStorage.getAccessToken();
    return {
      if (token != null) 'Authorization': 'Bearer $token',
      if (json) 'Content-Type': 'application/json',
    };
  }

  Map<String, dynamic> _handleResponse(http.Response response) {
    if (response.statusCode >= 200 && response.statusCode < 300) {
      if (response.body.isEmpty) return {};
      return jsonDecode(response.body) as Map<String, dynamic>;
    }

    // Try to extract error details
    String message;
    try {
      final body = jsonDecode(response.body);
      if (body is Map) {
        message = body['detail'] ?? body['error'] ?? body.values.first.toString();
      } else {
        message = response.body;
      }
    } catch (_) {
      message = response.body;
    }

    throw ApiException(response.statusCode, message);
  }
}

class ApiException implements Exception {
  final int statusCode;
  final String message;
  ApiException(this.statusCode, this.message);

  @override
  String toString() => 'ApiException($statusCode): $message';

  bool get isUnauthorized => statusCode == 401;
  bool get isForbidden => statusCode == 403;
  bool get isNotFound => statusCode == 404;
}
