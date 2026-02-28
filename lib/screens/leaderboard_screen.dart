import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/academic_provider.dart';
import '../theme/app_theme.dart';

class LeaderboardScreen extends StatefulWidget {
  const LeaderboardScreen({super.key});

  @override
  State<LeaderboardScreen> createState() => _LeaderboardScreenState();
}

class _LeaderboardScreenState extends State<LeaderboardScreen> {
  String _selectedFilter = 'gpa';

  @override
  void initState() {
    super.initState();
    context.read<AcademicProvider>().loadRankings();
  }

  @override
  Widget build(BuildContext context) {
    final academic = context.watch<AcademicProvider>();
    final rankings = academic.rankings;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Leaderboard'),
        backgroundColor: Colors.white,
        foregroundColor: Colors.black87,
        elevation: 0,
      ),
      body: Column(
        children: [
          // Filter chips
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            child: Row(
              children: [
                _buildFilterChip('GPA', 'gpa'),
                const SizedBox(width: 8),
                _buildFilterChip('Attendance', 'attendance'),
                const SizedBox(width: 8),
                _buildFilterChip('Overall', 'overall'),
              ],
            ),
          ),

          // Rankings list
          Expanded(
            child: academic.isLoading
                ? const Center(child: CircularProgressIndicator())
                : rankings.isEmpty
                    ? Center(
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            Icon(Icons.emoji_events, size: 64, color: Colors.grey[300]),
                            const SizedBox(height: 12),
                            Text('No rankings available', style: TextStyle(color: Colors.grey[500])),
                          ],
                        ),
                      )
                    : RefreshIndicator(
                        onRefresh: () => academic.loadRankings(type: _selectedFilter),
                        child: ListView.builder(
                          padding: const EdgeInsets.all(16),
                          itemCount: rankings.length,
                          itemBuilder: (context, i) => _buildRankingCard(rankings[i], i),
                        ),
                      ),
          ),
        ],
      ),
    );
  }

  Widget _buildFilterChip(String label, String value) {
    final isSelected = _selectedFilter == value;
    return FilterChip(
      label: Text(label),
      selected: isSelected,
      onSelected: (selected) {
        setState(() => _selectedFilter = value);
        context.read<AcademicProvider>().loadRankings(type: value);
      },
      backgroundColor: Colors.grey[100],
      selectedColor: AppColors.primary.withValues(alpha: 0.15),
      labelStyle: TextStyle(
        color: isSelected ? AppColors.primary : Colors.grey[700],
        fontWeight: isSelected ? FontWeight.bold : FontWeight.normal,
      ),
      checkmarkColor: AppColors.primary,
    );
  }

  Widget _buildRankingCard(dynamic ranking, int index) {
    final isTopThree = ranking.rank <= 3;
    final medals = ['🥇', '🥈', '🥉'];

    return Container(
      margin: const EdgeInsets.only(bottom: 8),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: isTopThree ? AppColors.primary.withValues(alpha: 0.04) : Colors.white,
        borderRadius: BorderRadius.circular(12),
        border: isTopThree ? Border.all(color: AppColors.primary.withValues(alpha: 0.2)) : null,
        boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: 0.04), blurRadius: 8)],
      ),
      child: Row(
        children: [
          // Rank
          SizedBox(
            width: 40,
            child: Center(
              child: Text(
                isTopThree ? medals[ranking.rank - 1] : '#${ranking.rank}',
                style: TextStyle(
                  fontSize: isTopThree ? 22 : 16,
                  fontWeight: FontWeight.bold,
                  color: isTopThree ? null : Colors.grey[600],
                ),
              ),
            ),
          ),
          const SizedBox(width: 12),

          // Avatar
          CircleAvatar(
            radius: 20,
            backgroundColor: AppColors.primary.withValues(alpha: 0.1),
            child: Text(
              ranking.studentName.isNotEmpty ? ranking.studentName[0] : '?',
              style: TextStyle(color: AppColors.primary, fontWeight: FontWeight.bold),
            ),
          ),
          const SizedBox(width: 12),

          // Name + department
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(ranking.studentName,
                  style: TextStyle(fontWeight: isTopThree ? FontWeight.bold : FontWeight.w500, fontSize: 14),
                ),
                Text(ranking.department, style: TextStyle(fontSize: 12, color: Colors.grey[500])),
              ],
            ),
          ),

          // Score
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
            decoration: BoxDecoration(
              color: AppColors.primary.withValues(alpha: 0.1),
              borderRadius: BorderRadius.circular(8),
            ),
            child: Text(
              ranking.score.toStringAsFixed(2),
              style: TextStyle(fontWeight: FontWeight.bold, color: AppColors.primary, fontSize: 14),
            ),
          ),
        ],
      ),
    );
  }
}
