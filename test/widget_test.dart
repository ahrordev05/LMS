import 'package:flutter_test/flutter_test.dart';

import 'package:lms/main.dart';

void main() {
  testWidgets('LMS app smoke test', (WidgetTester tester) async {
    await tester.pumpWidget(const LMSApp());

    // Verify login screen is shown
    expect(find.text('Sign in to your account'), findsOneWidget);
    expect(find.text('Sign in with Microsoft'), findsOneWidget);
  });
}
