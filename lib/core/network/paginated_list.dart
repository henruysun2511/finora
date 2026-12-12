import 'package:dio/dio.dart';

/// Fetches each page in a standard API response, preserving filters.
Future<List<dynamic>> fetchAllPages(
  Dio dio,
  String path, {
  Map<String, dynamic> query = const {},
}) async {
  final result = <dynamic>[];
  var page = (query['page'] as int?) ?? 1;
  while (true) {
    final response = await dio.get<dynamic>(path, queryParameters: {
      ...query,
      'page': page,
      'limit': query['limit'] ?? 100,
    });
    dynamic data = response.data;
    for (var depth = 0; depth < 3 && data is Map && data['data'] is Map; depth++) {
      data = data['data'];
    }
    final items = data is List
        ? data
        : data is Map
            ? (data['items'] ?? data['data'])
            : null;
    if (items is! List) {
      throw const FormatException('Dữ liệu danh sách không hợp lệ');
    }
    result.addAll(items);
    final pagination = data is Map ? data['pagination'] : null;
    if (pagination is! Map || pagination['hasNext'] != true || items.isEmpty) break;
    page++;
  }
  return result;
}
