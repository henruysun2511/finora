import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../ai_chat/presentation/providers/ai_chat_notifier.dart';
import 'receipt_capture_screen.dart';

/// Màn hình quét hóa đơn AI OCR — dùng chung giao diện Camera HUD đồng bộ với nút `+`
class ScanReceiptScreen extends ConsumerWidget {
  const ScanReceiptScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return ReceiptCaptureScreen(
      navigateToCreate: false,
      onConfirmImage: (bytes, filename) async {
        await ref.read(aiChatNotifierProvider.notifier).sendMediaMessage(
              bytes,
              filename,
              userPromptHint:
                  '📷 Đã quét hóa đơn: $filename. Hãy bóc tách và tạo giao dịch giúp tôi.',
            );
      },
    );
  }
}
