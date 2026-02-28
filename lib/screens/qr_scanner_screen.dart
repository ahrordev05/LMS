import 'package:flutter/material.dart';
import 'package:mobile_scanner/mobile_scanner.dart';
import 'package:provider/provider.dart';
import '../providers/academic_provider.dart';
import '../theme/app_theme.dart';

class QRScannerScreen extends StatefulWidget {
  const QRScannerScreen({super.key});

  @override
  State<QRScannerScreen> createState() => _QRScannerScreenState();
}

class _QRScannerScreenState extends State<QRScannerScreen> {
  final MobileScannerController _controller = MobileScannerController();
  bool _isProcessing = false;
  String? _resultMessage;
  bool? _resultSuccess;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  Future<void> _handleBarcode(BarcodeCapture capture) async {
    if (_isProcessing) return;
    final barcode = capture.barcodes.firstOrNull;
    if (barcode == null || barcode.rawValue == null) return;

    final qrCode = barcode.rawValue!;
    if (!qrCode.startsWith('lms-att-')) return; // Only handle our QR codes

    setState(() => _isProcessing = true);
    await _controller.stop();

    if (!mounted) return;
    final academic = context.read<AcademicProvider>();
    final result = await academic.scanAttendance(qrCode: qrCode);

    if (mounted) {
      setState(() {
        _isProcessing = false;
        if (result != null) {
          _resultMessage = result['message'] ?? 'Attendance recorded!';
          _resultSuccess = result['in_range'] ?? true;
        } else {
          _resultMessage = academic.error ?? 'Failed to record attendance.';
          _resultSuccess = false;
        }
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.black,
      appBar: AppBar(
        title: const Text('QR Attendance'),
        backgroundColor: Colors.black,
        foregroundColor: Colors.white,
        elevation: 0,
      ),
      body: _resultMessage != null ? _buildResult() : _buildScanner(),
    );
  }

  Widget _buildScanner() {
    return Stack(
      children: [
        MobileScanner(
          controller: _controller,
          onDetect: _handleBarcode,
        ),

        // Overlay with scanning frame
        Center(
          child: Container(
            width: 280, height: 280,
            decoration: BoxDecoration(
              border: Border.all(color: AppColors.primary, width: 3),
              borderRadius: BorderRadius.circular(20),
            ),
          ),
        ),

        // Bottom info
        Positioned(
          left: 0, right: 0, bottom: 60,
          child: Column(
            children: [
              if (_isProcessing)
                const CircularProgressIndicator(color: Colors.white)
              else
                const Text(
                  'Point camera at attendance QR code',
                  style: TextStyle(color: Colors.white, fontSize: 16, fontWeight: FontWeight.w500),
                  textAlign: TextAlign.center,
                ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildResult() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              _resultSuccess! ? Icons.check_circle : Icons.error,
              size: 80,
              color: _resultSuccess! ? Colors.green : Colors.red,
            ),
            const SizedBox(height: 24),
            Text(
              _resultSuccess! ? 'Success!' : 'Error',
              style: TextStyle(
                fontSize: 24, fontWeight: FontWeight.bold,
                color: _resultSuccess! ? Colors.green : Colors.red,
              ),
            ),
            const SizedBox(height: 12),
            Text(
              _resultMessage!,
              style: const TextStyle(fontSize: 16, color: Colors.white70),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 32),
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                ElevatedButton.icon(
                  onPressed: () {
                    setState(() {
                      _resultMessage = null;
                      _resultSuccess = null;
                    });
                    _controller.start();
                  },
                  icon: const Icon(Icons.qr_code_scanner),
                  label: const Text('Scan Again'),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: AppColors.primary,
                    foregroundColor: Colors.white,
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                    padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
                  ),
                ),
                const SizedBox(width: 12),
                OutlinedButton(
                  onPressed: () => Navigator.pop(context),
                  style: OutlinedButton.styleFrom(
                    foregroundColor: Colors.white,
                    side: const BorderSide(color: Colors.white54),
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                    padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
                  ),
                  child: const Text('Done'),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
