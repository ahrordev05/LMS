import 'package:flutter/material.dart';
import '../services/api_client.dart';
import '../utils/constants.dart';

/// Professor screen to manually mark students present/absent for a session.
class ManualAttendanceScreen extends StatefulWidget {
  const ManualAttendanceScreen({super.key});

  @override
  State<ManualAttendanceScreen> createState() => _ManualAttendanceScreenState();
}

class _ManualAttendanceScreenState extends State<ManualAttendanceScreen> {
  final _api = ApiClient();
  List<dynamic> _students = [];
  String _moduleTitle = '';
  int _totalPresent = 0;
  bool _isLoading = true;
  bool _isSaving = false;
  String? _error;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final sessionId = ModalRoute.of(context)?.settings.arguments as String?;
    if (sessionId != null && _isLoading) {
      _loadStudents(sessionId);
    }
  }

  Future<void> _loadStudents(String sessionId) async {
    try {
      final data = await _api.get('${AppConstants.attendanceSessionsUrl}$sessionId/students/');
      setState(() {
        _students = List<Map<String, dynamic>>.from(data['students'] ?? []);
        _moduleTitle = data['module'] ?? 'Module';
        _totalPresent = data['present'] ?? 0;
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  Future<void> _toggleAttendance(int index) async {
    final student = _students[index];
    final sessionId = ModalRoute.of(context)?.settings.arguments as String;
    final newStatus = !(student['is_present'] == true);

    setState(() => _isSaving = true);
    try {
      await _api.post(
        '${AppConstants.attendanceSessionsUrl}$sessionId/mark_manual/',
        body: {
          'student_id': student['id'],
          'is_present': newStatus,
        },
      );
      setState(() {
        _students[index] = {...student, 'is_present': newStatus, 'has_record': true};
        _totalPresent = _students.where((s) => s['is_present'] == true).length;
        _isSaving = false;
      });
    } catch (e) {
      setState(() => _isSaving = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Failed: $e'), backgroundColor: Colors.red),
        );
      }
    }
  }

  Future<void> _markAllPresent() async {
    final sessionId = ModalRoute.of(context)?.settings.arguments as String;
    setState(() => _isSaving = true);
    try {
      final body = {
        'students': _students.map((s) => {'student_id': s['id'], 'is_present': true}).toList(),
      };
      await _api.post('${AppConstants.attendanceSessionsUrl}$sessionId/mark_bulk/', body: body);
      setState(() {
        for (int i = 0; i < _students.length; i++) {
          _students[i] = {..._students[i], 'is_present': true, 'has_record': true};
        }
        _totalPresent = _students.length;
        _isSaving = false;
      });
    } catch (e) {
      setState(() => _isSaving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(_moduleTitle.isEmpty ? 'Manual Attendance' : _moduleTitle),
        backgroundColor: Colors.white,
        foregroundColor: Colors.black87,
        elevation: 0,
        actions: [
          if (!_isLoading && _students.isNotEmpty)
            TextButton(
              onPressed: _isSaving ? null : _markAllPresent,
              child: const Text('All Present'),
            ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text(_error!, style: const TextStyle(color: Colors.red)))
              : Column(
                  children: [
                    // Summary bar
                    Container(
                      padding: const EdgeInsets.all(16),
                      color: Colors.grey[50],
                      child: Row(
                        children: [
                          _buildSummaryChip('Total', '${_students.length}', Colors.blue),
                          const SizedBox(width: 12),
                          _buildSummaryChip('Present', '$_totalPresent', Colors.green),
                          const SizedBox(width: 12),
                          _buildSummaryChip('Absent', '${_students.length - _totalPresent}', Colors.red),
                        ],
                      ),
                    ),
                    // Student list
                    Expanded(
                      child: ListView.builder(
                        padding: const EdgeInsets.all(12),
                        itemCount: _students.length,
                        itemBuilder: (context, i) => _buildStudentTile(i),
                      ),
                    ),
                  ],
                ),
    );
  }

  Widget _buildSummaryChip(String label, String value, Color color) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 10),
        decoration: BoxDecoration(
          color: color.withValues(alpha: 0.08),
          borderRadius: BorderRadius.circular(10),
        ),
        child: Column(
          children: [
            Text(value, style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18, color: color)),
            Text(label, style: TextStyle(fontSize: 11, color: color)),
          ],
        ),
      ),
    );
  }

  Widget _buildStudentTile(int index) {
    final s = _students[index];
    final isPresent = s['is_present'] == true;
    final name = s['name'] ?? 'Unknown';
    final studentId = s['student_id'] ?? '';

    return Container(
      margin: const EdgeInsets.only(bottom: 6),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(10),
        boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: 0.03), blurRadius: 6)],
      ),
      child: ListTile(
        leading: CircleAvatar(
          backgroundColor: (isPresent ? Colors.green : Colors.grey).withValues(alpha: 0.15),
          child: Text(
            name.isNotEmpty ? name[0].toUpperCase() : '?',
            style: TextStyle(color: isPresent ? Colors.green : Colors.grey, fontWeight: FontWeight.bold),
          ),
        ),
        title: Text(name, style: const TextStyle(fontWeight: FontWeight.w500, fontSize: 14)),
        subtitle: Text(studentId, style: TextStyle(fontSize: 12, color: Colors.grey[500])),
        trailing: Switch(
          value: isPresent,
          onChanged: _isSaving ? null : (_) => _toggleAttendance(index),
          activeThumbColor: Colors.green,
        ),
      ),
    );
  }
}
