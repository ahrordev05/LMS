import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'providers/auth_provider.dart';
import 'providers/academic_provider.dart';
import 'screens/login_screen.dart';
import 'screens/main_shell.dart';
import 'screens/module_details_screen.dart';
import 'screens/qr_scanner_screen.dart';
import 'screens/leaderboard_screen.dart';
import 'screens/documents_screen.dart';
import 'screens/group_screen.dart';
import 'screens/attendance_history_screen.dart';
import 'screens/manual_attendance_screen.dart';
import 'theme/app_theme.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const LMSApp());
}

class LMSApp extends StatelessWidget {
  const LMSApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => AuthProvider()),
        ChangeNotifierProvider(create: (_) => AcademicProvider()),
      ],
      child: MaterialApp(
        title: 'University LMS',
        theme: AppTheme.lightTheme,
        debugShowCheckedModeBanner: false,
        home: const AuthGate(),
        routes: {
          '/login': (context) => const LoginScreen(),
          '/home': (context) => const MainShell(),
          '/module-details': (context) => const ModuleDetailsScreen(),
          '/qr-scanner': (context) => const QRScannerScreen(),
          '/leaderboard': (context) => const LeaderboardScreen(),
          '/documents': (context) => const DocumentsScreen(),
          '/group': (context) => const GroupScreen(),
          '/attendance-history': (context) => const AttendanceHistoryScreen(),
          '/manual-attendance': (context) => const ManualAttendanceScreen(),
        },
      ),
    );
  }
}

/// Checks auth state and routes accordingly.
class AuthGate extends StatefulWidget {
  const AuthGate({super.key});

  @override
  State<AuthGate> createState() => _AuthGateState();
}

class _AuthGateState extends State<AuthGate> {
  bool _checking = true;

  @override
  void initState() {
    super.initState();
    _checkAuth();
  }

  Future<void> _checkAuth() async {
    final auth = context.read<AuthProvider>();
    final loggedIn = await auth.tryAutoLogin();
    if (mounted) {
      setState(() => _checking = false);
      if (loggedIn) {
        context.read<AcademicProvider>().loadAll();
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_checking) {
      return const Scaffold(
        body: Center(child: CircularProgressIndicator()),
      );
    }

    final auth = context.watch<AuthProvider>();
    if (auth.isLoggedIn) {
      return const MainShell();
    }
    return const LoginScreen();
  }
}
