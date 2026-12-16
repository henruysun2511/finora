import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/api_constants.dart';
import '../../../../core/network/dio_client.dart';
import '../../../../core/network/paginated_list.dart';
import '../../../ai_chat/domain/models/wallet_item_model.dart';

/// Provider nạp danh sách ví thật của người dùng từ API GET /api/v1/wallets
final walletsListProvider =
    FutureProvider.autoDispose<List<WalletItemModel>>((ref) async {
  final dio = ref.watch(dioProvider);
    final list = await fetchAllPages(dio, ApiConstants.wallets);
    final wallets = list
        .whereType<Map<String, dynamic>>()
        .map(WalletItemModel.fromJson)
        .toList();
    return wallets;
});

