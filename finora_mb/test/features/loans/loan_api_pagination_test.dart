import 'package:dio/dio.dart';
import 'package:finora_mb/features/loans/data/services/loan_api_service.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('loads all pages of the loan list', () async {
    final pages = <int>[];
    final dio = Dio();
    dio.interceptors.add(InterceptorsWrapper(onRequest: (options, handler) {
      final page = options.queryParameters['page'] as int;
      pages.add(page);
      handler.resolve(Response(requestOptions: options, data: {
        'data': {
          'items': [
            {'id': 'loan-$page', 'principalAmount': 100, 'type': 'LENT'},
          ],
          'pagination': {'hasNext': page == 1},
        },
      }));
    }));
    final loans = await DioLoanApiService(dio).getLoans();
    expect(pages, [1, 2]);
    expect(loans.map((loan) => loan.id), ['loan-1', 'loan-2']);
  });
}
