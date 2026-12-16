import 'dart:async';
import 'dart:js_interop';
import 'dart:typed_data';
import 'dart:ui_web' as ui_web;

import 'package:flutter/widgets.dart';
import 'package:image_picker/image_picker.dart';
import 'package:web/web.dart' as web;

/// Controller điều khiển Camera trực tiếp qua WebRTC (getUserMedia) cho Flutter Web / Firebase Hosting
class WebCameraController {
  static int _nextViewId = 0;

  late final String _viewType;
  late final web.HTMLVideoElement _videoElement;
  web.MediaStream? _stream;
  bool _isReady = false;
  bool _isDisposed = false;
  String? _errorMessage;

  WebCameraController() {
    _viewType = 'finora-web-camera-${_nextViewId++}';
    _videoElement = web.HTMLVideoElement()
      ..autoplay = true
      ..muted = true
      ..playsInline = true;
    _videoElement.setAttribute('playsinline', 'true');
    _videoElement.setAttribute('webkit-playsinline', 'true');
    _videoElement.style
      ..width = '100%'
      ..height = '100%'
      ..objectFit = 'cover'
      ..pointerEvents = 'none';

    ui_web.platformViewRegistry.registerViewFactory(
      _viewType,
      (int _) {
        if (_stream != null) {
          scheduleMicrotask(() {
            try {
              _videoElement.play();
            } catch (_) {}
          });
        }
        return _videoElement;
      },
    );
  }

  bool get isSupported => true;
  bool get isReady => _isReady;
  String? get errorMessage => _errorMessage;

  Future<bool> start({bool useFrontCamera = false}) async {
    if (_isDisposed) return false;
    _stopStream();
    _isReady = false;
    _errorMessage = null;

    if (!web.window.isSecureContext) {
      _errorMessage =
          'Trình duyệt yêu cầu kết nối HTTPS để mở máy ảnh trực tiếp.';
      return false;
    }

    try {
      web.MediaStream stream;
      try {
        stream = await web.window.navigator.mediaDevices
            .getUserMedia(
              web.MediaStreamConstraints(
                video: web.MediaTrackConstraints(
                  facingMode: (useFrontCamera ? 'user' : 'environment').toJS,
                  width: web.ConstrainULongRange(ideal: 1280),
                  height: web.ConstrainULongRange(ideal: 1280),
                ),
                audio: false.toJS,
              ),
            )
            .toDart;
      } catch (_) {
        // Fallback nếu webcam desktop không hỗ trợ constraint facingMode
        stream = await web.window.navigator.mediaDevices
            .getUserMedia(
              web.MediaStreamConstraints(
                video: true.toJS,
                audio: false.toJS,
              ),
            )
            .toDart;
      }

      if (_isDisposed) {
        _stopSpecificStream(stream);
        return false;
      }

      _stream = stream;
      _videoElement.srcObject = stream;
      _videoElement.style.transform = useFrontCamera ? 'scaleX(-1)' : 'none';

      try {
        await _videoElement.play().toDart;
      } catch (_) {
        // Một số trình duyệt tự chạy autoplay nên play() có thể không cần thiết
      }

      if (_videoElement.videoWidth == 0) {
        await _videoElement.onLoadedMetadata.first.timeout(
          const Duration(seconds: 2),
          onTimeout: () => web.Event('timeout'),
        );
      }

      _isReady = !_isDisposed && _videoElement.videoWidth > 0;
      if (!_isReady && _errorMessage == null) {
        _errorMessage = 'Không nhận được luồng hình ảnh từ máy ảnh.';
      }
      return _isReady;
    } catch (e) {
      _errorMessage = 'Không thể truy cập máy ảnh trên trình duyệt: $e';
      return false;
    }
  }

  Future<void> resume() async {
    if (_isDisposed || !_isReady) return;
    try {
      await _videoElement.play().toDart;
    } catch (_) {}
  }

  Future<Uint8List?> captureJpeg() async {
    if (_isDisposed || !_isReady) return null;
    final width = _videoElement.videoWidth;
    final height = _videoElement.videoHeight;
    if (width <= 0 || height <= 0) return null;

    final canvas = web.HTMLCanvasElement()
      ..width = width
      ..height = height;
    canvas.context2D.drawImage(_videoElement, 0, 0);

    final completer = Completer<Uint8List?>();
    final blobCallback = (web.Blob blob) {
      final url = web.URL.createObjectURL(blob);
      XFile(url).readAsBytes().then((bytes) {
        web.URL.revokeObjectURL(url);
        if (!completer.isCompleted) {
          completer.complete(bytes);
        }
      }).catchError((_) {
        web.URL.revokeObjectURL(url);
        if (!completer.isCompleted) {
          completer.complete(null);
        }
      });
    }.toJS;

    canvas.toBlob(blobCallback, 'image/jpeg', 0.9.toJS);
    return completer.future;
  }

  Widget buildPreview() {
    return HtmlElementView(viewType: _viewType);
  }

  void _stopSpecificStream(web.MediaStream stream) {
    final tracks = stream.getTracks().toDart;
    for (final track in tracks) {
      track.stop();
    }
  }

  void _stopStream() {
    final stream = _stream;
    if (stream != null) {
      _stopSpecificStream(stream);
      _stream = null;
    }
    _videoElement.srcObject = null;
  }

  void dispose() {
    _isDisposed = true;
    _isReady = false;
    _stopStream();
  }
}
