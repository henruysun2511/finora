import 'package:dio/dio.dart';
import 'package:finora_mb/core/network/paginated_list.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('loads all pages and preserves filters', () async {
    final dio = Dio();
    final pages = <int>[];
    dio.interceptors.add(InterceptorsWrapper(onRequest: (options, handler) {
      final page = options.queryParameters['page'] as int;
      pages.add(page);
      expect(options.queryParameters['type'], 'EXPENSE');
      handler.resolve(Response(requestOptions: options, data: {
        'data': {'items': [page], 'pagination': {'hasNext': page == 1}},
      }));
    }));
    expect(await fetchAllPages(dio, '/test', query: {'type': 'EXPENSE'}), [1, 2]);
    expect(pages, [1, 2]);
  });

  test('rejects malformed responses and propagates network errors', () async {
    final dio = Dio();
    dio.interceptors.add(InterceptorsWrapper(onRequest: (options, handler) {
      handler.resolve(Response(requestOptions: options, data: {'data': {}}));
    }));
    await expectLater(fetchAllPages(dio, '/test'), throwsFormatException);
    final offline = Dio();
    offline.interceptors.add(InterceptorsWrapper(onRequest: (options, handler) {
      handler.reject(DioException(requestOptions: options, type: DioExceptionType.connectionError));
    }));
    await expectLater(fetchAllPages(offline, '/test'), throwsA(isA<DioException>()));
  });
}
