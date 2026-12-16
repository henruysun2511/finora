import 'package:finora_mb/features/loans/data/dto/loan_request.dart';
import 'package:finora_mb/features/loans/data/dto/loan_response.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('create request only includes fields accepted by the loans API', () {
    final request = CreateLoanRequest(
      type: 'BORROWED',
      counterpartyName: 'Tuan',
      principalAmount: 5000000,
      affectsBalance: true,
      counterpartyUserId: 'friend-id',
      counterpartyPhone: '0918382819',
      sourceWalletId: 'wallet-id',
      accountId: 'account-id',
      dueDate: DateTime.utc(2026, 12, 19),
      interestRate: 0,
      interestPeriod: 'month',
      notes: 'Ghi chú',
      installmentMonths: 12,
    );

    expect(request.toJson(), {
      'type': 'BORROWED',
      'contactName': 'Tuan',
      'principalAmount': 5000000,
      'affectsBalance': true,
      'walletId': 'wallet-id',
      'accountId': 'account-id',
      'counterpartyUserId': 'friend-id',
      'contactInfo': '0918382819',
      'dueDate': '2026-12-19T00:00:00.000Z',
      'isInterestBearing': false,
      'interestRate': 0,
      'interestPeriod': 'MONTHLY',
      'note': 'Ghi chú',
    });
  });

  test('maps interest periods to the API enum values', () {
    const request = CreateLoanRequest(
      type: 'BORROWED',
      counterpartyName: 'Tuan',
      principalAmount: 5000000,
      affectsBalance: true,
      interestPeriod: 'year',
    );

    expect(request.toJson()['interestPeriod'], 'YEARLY');
  });

  test('normalizes API interest periods for the form', () {
    expect(
      LoanResponse.fromJson({'interestPeriod': 'YEARLY'}).interestPeriod,
      'year',
    );
    expect(
      LoanResponse.fromJson({'interestPeriod': 'MONTHLY'}).interestPeriod,
      'month',
    );
  });

  test('payment request only sends fields accepted by the loans API', () {
    final request = CreateLoanPaymentRequest(
      amount: 1000000,
      paymentDate: DateTime.utc(2026, 12, 19),
      affectsBalance: true,
      accountId: '22222222-2222-4222-8222-222222222222',
      notes: 'Trả đợt 1',
    );

    expect(request.toJson(), {
      'amount': 1000000,
      'paymentDate': '2026-12-19T00:00:00.000Z',
      'affectsBalance': true,
      'accountId': '22222222-2222-4222-8222-222222222222',
      'note': 'Trả đợt 1',
    });
  });

  test('create request does not invent wallet or account IDs', () {
    const request = CreateLoanRequest(
      type: 'BORROWED',
      counterpartyName: 'Tuan',
      principalAmount: 5000000,
      affectsBalance: true,
    );

    expect(request.toJson(), {
      'type': 'BORROWED',
      'contactName': 'Tuan',
      'principalAmount': 5000000,
      'affectsBalance': true,
    });
  });

  test('update request only includes fields accepted by the loans API', () {
    final request = UpdateLoanRequest(
      counterpartyName: 'Tuan',
      counterpartyUserId: 'friend-id',
      counterpartyPhone: '0918382819',
      dueDate: DateTime.utc(2026, 12, 19),
      notes: 'Ghi chú',
      principalAmount: 5000000,
    );

    expect(request.toJson(), {
      'contactName': 'Tuan',
      'contactInfo': '0918382819',
      'dueDate': '2026-12-19T00:00:00.000Z',
      'note': 'Ghi chú',
      'principalAmount': 5000000,
    });
  });
}
