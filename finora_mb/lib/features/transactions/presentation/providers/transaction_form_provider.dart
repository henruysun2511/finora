import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../settings/presentation/providers/user_settings_provider.dart';
import '../../../budgets/presentation/providers/budget_detail_provider.dart';
import '../../../budgets/presentation/providers/budget_list_provider.dart';
import '../../../dashboard/presentation/providers/dashboard_providers.dart';
import '../../domain/models/create_transaction_input.dart';
import '../../domain/models/transaction_enums.dart';
import '../../domain/models/transaction_item.dart';
import 'transaction_form_state.dart';
import 'transaction_list_provider.dart';
import 'transaction_providers.dart';

final transactionFormProvider =
    StateNotifierProvider.autoDispose<TransactionFormNotifier, TransactionFormState>(
        (ref) {
  return TransactionFormNotifier(ref);
});

class TransactionFormNotifier extends StateNotifier<TransactionFormState> {
  TransactionFormNotifier(this._ref)
      : super(_buildInitialState(_ref));

  final Ref _ref;

  static TransactionFormState _buildInitialState(Ref ref) {
    final generalSettings = ref.read(generalSettingsProvider).valueOrNull;
    final defaultHidden = generalSettings?.defaultAmountHidden ?? false;
    final defaultVisibility = generalSettings?.defaultTransactionVisibility ?? 'PRIVATE';

    return TransactionFormState(
      transactionDate: DateTime.now(),
      accountId: null,
      accountName: null,
      amountHidden: defaultHidden,
      visibility: defaultVisibility,
    );
  }

  void initWithTransaction(TransactionItem tx) {
    state = state.copyWith(
      type: tx.type,
      amount: tx.amount,
      amountString: tx.amount == tx.amount.roundToDouble()
          ? tx.amount.toInt().toString()
          : tx.amount.toString(),
      name: tx.name,
      categoryId: tx.categoryId,
      categoryName: tx.categoryName,
      categoryIcon: tx.categoryIcon,
      categoryColor: tx.categoryColor,
      accountId: tx.accountId,
      accountName: tx.accountName,
      toAccountId: tx.toAccountId,
      toAccountName: tx.toAccountName,
      transactionDate: tx.transactionDate,
      note: tx.note,
      photoUrl: tx.photoUrl,
      locationName: tx.locationName,
      excludeFromReport: tx.excludeFromReport,
      visibility: tx.visibility,
    );
  }

  void setType(TransactionType type) {
    state = state.copyWith(type: type);
  }

  void setAmountDirectly(double amount, String amountString) {
    state = state.copyWith(amount: amount, amountString: amountString);
  }

  void setAmount(double amount) {
    state = state.copyWith(amount: amount, amountString: amount.toInt().toString());
  }

  void setDate(DateTime date) {
    setTransactionDate(date);
  }

  void onKeyPress(String key) {
    var cur = state.amountString;

    if (key == '⌫') {
      if (cur.length <= 1) {
        cur = '0';
      } else {
        cur = cur.substring(0, cur.length - 1);
      }
    } else if (key == '000') {
      if (cur != '0') {
        if (cur.length < 12) cur += '000';
      }
    } else if (key == '.') {
      if (!cur.contains('.')) {
        cur += '.';
      }
    } else {
      if (cur == '0') {
        cur = key;
      } else if (cur.length < 12) {
        cur += key;
      }
    }

    final doubleVal = double.tryParse(cur) ?? 0.0;
    state = state.copyWith(amountString: cur, amount: doubleVal);
  }

  void setName(String name) {
    state = state.copyWith(name: name);
  }

  void setCategory({
    required String id,
    required String name,
    String? icon,
    String? color,
  }) {
    state = state.copyWith(
      categoryId: id,
      categoryName: name,
      categoryIcon: icon,
      categoryColor: color,
    );
  }

  void setAccount({required String id, required String name}) {
    state = state.copyWith(accountId: id, accountName: name);
  }

  void setToAccount({required String id, required String name}) {
    state = state.copyWith(toAccountId: id, toAccountName: name);
  }

  void setTransactionDate(DateTime date) {
    state = state.copyWith(transactionDate: date);
  }

  void setNote(String note) {
    state = state.copyWith(note: note);
  }

  void setLocationName(String location) {
    state = state.copyWith(locationName: location);
  }

  void setFee(double fee) {
    state = state.copyWith(fee: fee);
  }

  void setExcludeFromReport(bool val) {
    state = state.copyWith(excludeFromReport: val);
  }

  void setAmountHidden(bool val) {
    state = state.copyWith(amountHidden: val);
  }

  void setVisibility(String val) {
    state = state.copyWith(visibility: val);
  }

  void setPhoto(String? path) {
    if (path == null) {
      state = state.copyWith(clearPhoto: true);
    } else {
      state = state.copyWith(photoUrl: path);
    }
  }

  Future<TransactionItem?> submit() async {
    if (state.amount <= 0) {
      state = state.copyWith(errorMessage: 'Vui lòng nhập số tiền lớn hơn 0');
      return null;
    }

    if (state.accountId == null || state.accountId!.isEmpty) {
      state = state.copyWith(errorMessage: 'Vui lòng chọn tài khoản nguồn');
      return null;
    }

    if (state.type == TransactionType.transfer) {
      if (state.toAccountId == null || state.toAccountId!.isEmpty) {
        state = state.copyWith(errorMessage: 'Vui lòng chọn tài khoản đích');
        return null;
      }
      if (state.accountId == state.toAccountId) {
        state = state.copyWith(
            errorMessage: 'Tài khoản nhận không được trùng tài khoản chuyển');
        return null;
      }
    } else {
      if (state.categoryId == null || state.categoryId!.isEmpty) {
        state = state.copyWith(errorMessage: 'Vui lòng chọn danh mục thu/chi');
        return null;
      }
    }

    state = state.copyWith(isLoading: true, errorMessage: null);

    try {
      final repo = _ref.read(transactionRepositoryProvider);
      final txName = state.name?.trim().isNotEmpty == true
          ? state.name!.trim()
          : (state.note?.trim().isNotEmpty == true
              ? state.note!.trim()
              : state.categoryName);

      final input = CreateTransactionInput(
        accountId: state.accountId!,
        toAccountId: state.toAccountId,
        categoryId: state.categoryId,
        type: state.type,
        amount: state.amount,
        fee: state.fee,
        name: txName,
        note: state.note,
        locationName: state.locationName,
        excludeFromReport: state.excludeFromReport,
        amountHidden: state.amountHidden,
        visibility: state.visibility,
        transactionDate: state.transactionDate ?? DateTime.now(),
        photoUrl: state.photoUrl,
      );

      TransactionItem createdItem;
      if (state.type == TransactionType.transfer) {
        await repo.createTransfer(input);
        createdItem = TransactionItem(
          id: 'transfer-${DateTime.now().millisecondsSinceEpoch}',
          accountId: state.accountId!,
          accountName: state.accountName,
          toAccountId: state.toAccountId,
          type: TransactionType.transfer,
          amount: state.amount,
          currency: 'VND',
          name: txName ?? 'Chuyển khoản nội bộ',
          note: state.note,
          locationName: state.locationName,
          transactionDate: state.transactionDate ?? DateTime.now(),
          createdAt: DateTime.now(),
        );
      } else {
        final res = await repo.createTransaction(input);
        // Bổ sung thông tin danh mục và tài khoản từ form nếu backend chỉ trả id
        createdItem = res.copyWith(
          accountName: res.accountName ?? state.accountName,
          categoryName: res.categoryName ?? state.categoryName,
          categoryIcon: res.categoryIcon ?? state.categoryIcon,
          categoryColor: res.categoryColor ?? state.categoryColor,
        );
      }

      // Làm mới danh sách giao dịch, lịch trang chủ và ngân sách liên quan
      _ref.read(dailyGridProvider.notifier).refresh();
      _ref.invalidate(monthlyDailyGridProvider);
      _ref.invalidate(dashboardCalendarByMonthProvider);
      _ref.invalidate(budgetListProvider);
      _ref.invalidate(budgetDetailProvider);

      state = state.copyWith(isLoading: false);
      return createdItem;
    } catch (e) {
      state = state.copyWith(
        isLoading: false,
        errorMessage: e.toString().replaceAll('Exception: ', ''),
      );
      return null;
    }
  }

  Future<TransactionItem?> update(String transactionId) async {
    if (state.amount <= 0) {
      state = state.copyWith(errorMessage: 'Vui lòng nhập số tiền lớn hơn 0');
      return null;
    }

    if (state.accountId == null || state.accountId!.isEmpty) {
      state = state.copyWith(errorMessage: 'Vui lòng chọn tài khoản nguồn');
      return null;
    }

    if (state.type == TransactionType.transfer) {
      if (state.toAccountId == null || state.toAccountId!.isEmpty) {
        state = state.copyWith(errorMessage: 'Vui lòng chọn tài khoản đích');
        return null;
      }
      if (state.accountId == state.toAccountId) {
        state = state.copyWith(
            errorMessage: 'Tài khoản nhận không được trùng tài khoản chuyển');
        return null;
      }
    } else {
      if (state.categoryId == null || state.categoryId!.isEmpty) {
        state = state.copyWith(errorMessage: 'Vui lòng chọn danh mục thu/chi');
        return null;
      }
    }

    state = state.copyWith(isLoading: true, errorMessage: null);

    try {
      final repo = _ref.read(transactionRepositoryProvider);
      final txName = state.name?.trim().isNotEmpty == true
          ? state.name!.trim()
          : (state.note?.trim().isNotEmpty == true
              ? state.note!.trim()
              : state.categoryName);

      final body = <String, dynamic>{
        'accountId': state.accountId,
        if (state.toAccountId != null) 'toAccountId': state.toAccountId,
        if (state.categoryId != null) 'categoryId': state.categoryId,
        'type': state.type.code,
        'amount': state.amount,
        if (state.fee > 0) 'fee': state.fee,
        if (txName != null) 'name': txName,
        if (state.note != null) 'note': state.note,
        if (state.locationName != null) 'locationName': state.locationName,
        'excludeFromReport': state.excludeFromReport,
        'amountHidden': state.amountHidden,
        'visibility': state.visibility,
        if (state.transactionDate != null)
          'transactionDate': state.transactionDate!.toIso8601String(),
        if (state.photoUrl != null) 'photoUrl': state.photoUrl,
      };

      final res = await repo.updateTransaction(transactionId, body);
      final updatedItem = res.copyWith(
        accountName: res.accountName ?? state.accountName,
        categoryName: res.categoryName ?? state.categoryName,
        categoryIcon: res.categoryIcon ?? state.categoryIcon,
        categoryColor: res.categoryColor ?? state.categoryColor,
      );

      // Làm mới danh sách giao dịch, lịch trang chủ, chi tiết giao dịch và ngân sách liên quan
      _ref.read(dailyGridProvider.notifier).refresh();
      _ref.invalidate(monthlyDailyGridProvider);
      _ref.invalidate(dashboardCalendarByMonthProvider);
      _ref.invalidate(budgetListProvider);
      _ref.invalidate(budgetDetailProvider);
      _ref.invalidate(transactionDetailFutureProvider(transactionId));

      state = state.copyWith(isLoading: false);
      return updatedItem;
    } catch (e) {
      state = state.copyWith(
        isLoading: false,
        errorMessage: e.toString().replaceAll('Exception: ', ''),
      );
      return null;
    }
  }
}
