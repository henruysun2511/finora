import 'dart:typed_data';
import 'package:flutter/widgets.dart';

/// Stub controller cho các nền tảng Mobile/Desktop (dùng ImagePicker gốc)
class WebCameraController {
  bool get isSupported => false;
  bool get isReady => false;
  String? get errorMessage => null;

  Future<bool> start({bool useFrontCamera = false}) async => false;

  Future<void> resume() async {}

  Future<Uint8List?> captureJpeg() async => null;

  Widget buildPreview() => const SizedBox.shrink();

  void dispose() {}
}
