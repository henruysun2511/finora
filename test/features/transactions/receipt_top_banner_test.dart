import 'package:finora_mb/features/transactions/presentation/widgets/receipt_top_banner.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:google_fonts/google_fonts.dart';

void main() {
  testWidgets('attached receipt lays out and actions work on a narrow screen',
      (tester) async {
    GoogleFonts.config.allowRuntimeFetching = false;
    tester.view.physicalSize = const Size(320, 800);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    var captures = 0;
    var selections = 0;
    var removals = 0;
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ListView(
            padding: const EdgeInsets.all(16),
            children: [
              ReceiptTopBanner(
                isUploading: false,
                photoUrl: 'data:image/png;base64,'
                    'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=',
                onCapture: () => captures++,
                onPickGallery: () => selections++,
                onRemovePhoto: () => removals++,
              ),
            ],
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();

    expect(tester.takeException(), isNull);
    await tester.tap(find.text('Chụp lại'));
    await tester.tap(find.text('Đổi ảnh khác'));
    await tester.tap(find.byTooltip('Gỡ ảnh'));
    expect(captures, 1);
    expect(selections, 1);
    expect(removals, 1);
    expect(tester.takeException(), isNull);
  });
}
