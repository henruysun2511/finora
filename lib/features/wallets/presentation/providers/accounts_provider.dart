import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/api_constants.dart';
import '../../../../core/network/dio_client.dart';
import '../../../../core/network/paginated_list.dart';
import '../../domain/models/account_item_model.dart';

/// Provider nạp danh sách tài khoản tài chính (Tiền mặt, Ngân hàng, Ví điện tử...) từ API GET /api/v1/accounts
final accountsListProvider =
    FutureProvider.autoDispose<List<AccountItemModel>>((ref) async {
  final dio = ref.watch(dioProvider);

    final list = await fetchAllPages(dio, ApiConstants.accounts);

    final accounts = list
        .whereType<Map<String, dynamic>>()
        .map(AccountItemModel.fromJson)
        .toList();

    return accounts;
});

