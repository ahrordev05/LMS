import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/auth_provider.dart';
import '../theme/app_theme.dart';
import 'dashboard_screen.dart';
import 'schedule_screen.dart';
import 'modules_screen.dart';
import 'profile_screen.dart';
import 'qr_generator_screen.dart';

class MainShell extends StatefulWidget {
  const MainShell({super.key});

  @override
  State<MainShell> createState() => _MainShellState();
}

class _MainShellState extends State<MainShell> {
  int _currentIndex = 0;

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();
    final isProfessor = auth.user?.isProfessor ?? false;

    // Screens differ based on role
    final screens = [
      const DashboardScreen(),
      const ScheduleScreen(),
      const SizedBox(), // Placeholder for QR tab
      const ModulesScreen(),
      const ProfileScreen(),
    ];

    return Scaffold(
      body: IndexedStack(
        index: _currentIndex,
        children: screens,
      ),
      bottomNavigationBar: Container(
        decoration: BoxDecoration(
          color: Colors.white,
          boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: 0.06), blurRadius: 12, offset: const Offset(0, -2))],
        ),
        child: SafeArea(
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 8),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceAround,
              children: [
                _buildNavItem(Icons.dashboard_outlined, Icons.dashboard, 'Home', 0),
                _buildNavItem(Icons.calendar_today_outlined, Icons.calendar_today, 'Schedule', 1),
                _buildQRButton(isProfessor),
                _buildNavItem(Icons.menu_book_outlined, Icons.menu_book, 'Modules', 3),
                _buildNavItem(Icons.person_outline, Icons.person, 'Profile', 4),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildNavItem(IconData icon, IconData activeIcon, String label, int index) {
    final isActive = _currentIndex == index;
    return GestureDetector(
      onTap: () => setState(() => _currentIndex = index),
      behavior: HitTestBehavior.opaque,
      child: SizedBox(
        width: 64,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(isActive ? activeIcon : icon, color: isActive ? AppColors.primary : Colors.grey[500], size: 24),
            const SizedBox(height: 4),
            Text(label, style: TextStyle(
              fontSize: 11,
              color: isActive ? AppColors.primary : Colors.grey[500],
              fontWeight: isActive ? FontWeight.w600 : FontWeight.normal,
            )),
          ],
        ),
      ),
    );
  }

  Widget _buildQRButton(bool isProfessor) {
    return GestureDetector(
      onTap: () {
        if (isProfessor) {
          // Professor → QR generator
          Navigator.push(context, MaterialPageRoute(builder: (_) => const QRGeneratorScreen()));
        } else {
          // Student → QR scanner
          Navigator.pushNamed(context, '/qr-scanner');
        }
      },
      child: Container(
        width: 56, height: 56,
        decoration: BoxDecoration(
          color: isProfessor ? Colors.green : AppColors.primary,
          shape: BoxShape.circle,
          boxShadow: [BoxShadow(
            color: (isProfessor ? Colors.green : AppColors.primary).withValues(alpha: 0.3),
            blurRadius: 12, offset: const Offset(0, 4),
          )],
        ),
        child: Icon(
          isProfessor ? Icons.qr_code_2 : Icons.qr_code_scanner,
          color: Colors.white, size: 28,
        ),
      ),
    );
  }
}
