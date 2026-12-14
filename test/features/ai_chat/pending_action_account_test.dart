import 'package:finora_mb/features/ai_chat/domain/models/chat_message_model.dart';
import 'package:finora_mb/features/ai_chat/domain/models/pending_action_detail_model.dart';
import 'package:finora_mb/features/ai_chat/domain/models/send_message_input.dart';
import 'package:finora_mb/features/ai_chat/domain/repositories/ai_chat_repository.dart';
import 'package:finora_mb/features/ai_chat/presentation/providers/ai_chat_notifier.dart';
import 'package:finora_mb/features/ai_chat/presentation/providers/ai_chat_state.dart';
import 'package:finora_mb/features/ai_chat/presentation/widgets/confirmation_prompt_card.dart';
import 'package:finora_mb/features/ai_chat/presentation/widgets/edit_transaction_draft_bottom_sheet.dart';
import 'package:finora_mb/features/categories/domain/models/category.dart';
import 'package:finora_mb/features/categories/domain/models/category_type.dart';
import 'package:finora_mb/features/categories/presentation/providers/category_list_provider.dart';
import 'package:finora_mb/features/wallets/domain/models/account_item_model.dart';
import 'package:finora_mb/features/wallets/presentation/providers/accounts_provider.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:google_fonts/google_fonts.dart';

class _Repository implements AiChatRepository {
  EditTransactionDraft? confirmedDraft;

  @override
  Future<List<ChatMessageModel>> getHistory({
    required String walletId,
    String? beforeId,
    int limit = 30,
  }) async =>
      [
        ChatMessageModel(
          id: 'message',
          role: ChatRoleEnum.assistant,
          messageType: ChatMessageTypeEnum.confirmationPrompt,
          textContent: '',
          createdAt: DateTime(2026, 12, 15),
          pendingAction: const PendingActionSummary(
            id: 'action',
            status: PendingActionStatusEnum.pending,
          ),
          payloadJson: const {
            'preview': {
              'name': 'Ăn trưa',
              'amount': 50000,
              'type': 'EXPENSE',
              'accountId': 'first',
              'accountName': 'Tài khoản đầu tiên',
              'categoryId': 'old-category',
              'categoryName': 'Danh mục cũ',
            },
            'toolInput': {'accountId': 'first', 'categoryId': 'old-category'},
          },
        ),
      ];

  @override
  Future<PendingActionDetailModel> executePendingAction({
    required String actionId,
    required PendingActionDecision action,
    EditTransactionDraft? editedData,
  }) async {
    confirmedDraft = editedData;
    return PendingActionDetailModel(
      id: actionId,
      toolName: 'create_transaction',
      toolInput: editedData?.toJson() ?? {},
      previewPayload: const {},
      status: PendingActionStatusEnum.confirmed,
      expiresAt: DateTime(2027),
      createdAt: DateTime(2026, 12, 15),
    );
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

class _Categories extends CategoryListNotifier {
  @override
  Future<List<Category>> build() async => const [
        Category(
            id: 'new-category', name: 'Ăn uống', type: CategoryType.expense),
      ];
}

void main() {
  testWidgets('edited account survives reopening and confirming pending action',
      (tester) async {
    final previousFontFetching = GoogleFonts.config.allowRuntimeFetching;
    GoogleFonts.config.allowRuntimeFetching = false;
    addTearDown(() {
      GoogleFonts.config.allowRuntimeFetching = previousFontFetching;
    });
    tester.view.physicalSize = const Size(900, 1600);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final repository = _Repository();
    final notifierProvider = StateNotifierProvider<AiChatNotifier, AiChatState>(
      (ref) => AiChatNotifier(repository: repository, ref: ref),
    );
    final container = ProviderContainer(overrides: [
      accountsListProvider.overrideWith((ref) async => const [
            AccountItemModel(
              id: 'first',
              name: 'Tài khoản đầu tiên',
              balance: 1000000,
            ),
            AccountItemModel(
              id: 'second',
              name: 'Tài khoản đã chọn',
              balance: 1000000,
            ),
          ]),
      categoryListProvider.overrideWith(_Categories.new),
    ]);
    addTearDown(container.dispose);
    final notifier = container.read(notifierProvider.notifier);
    await notifier.loadHistory('wallet');

    notifier.updatePendingActionDraft(
        'action',
        const EditTransactionDraft(
          accountId: 'second',
          accountName: 'Tài khoản đã chọn',
          categoryId: 'new-category',
          categoryName: 'Ăn uống',
        ));

    final payload =
        container.read(notifierProvider).messages.single.payloadJson!;
    for (final data in [payload, payload['preview'], payload['toolInput']]) {
      expect(data['accountId'], 'second');
      expect(data['categoryId'], 'new-category');
    }

    await tester.pumpWidget(UncontrolledProviderScope(
      container: container,
      child: MaterialApp(
          home: Scaffold(
              body: Consumer(
        builder: (context, ref, _) => SingleChildScrollView(
          child: ConfirmationPromptCard(
            message: ref.watch(notifierProvider).messages.single,
            onSaveDraft: notifier.updatePendingActionDraft,
          ),
        ),
      ))),
    ));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Sửa'));
    await tester.pumpAndSettle();

    final sheet = tester.widget<EditTransactionDraftBottomSheet>(
      find.byType(EditTransactionDraftBottomSheet),
    );
    expect(sheet.initialAccountId, 'second');
    expect(sheet.initialCategoryId, 'new-category');
    await tester.ensureVisible(find.text('Lưu thay đổi'));
    await tester.tap(find.text('Lưu thay đổi'));
    await tester.pumpAndSettle();
    expect(find.byType(EditTransactionDraftBottomSheet), findsNothing);

    await notifier.confirmPendingAction('action');
    expect(repository.confirmedDraft?.toJson()['accountId'], 'second');
    expect(repository.confirmedDraft?.toJson()['categoryId'], 'new-category');
    expect(tester.takeException(), isNull);
    await tester.pumpWidget(const SizedBox.shrink());
  });
}
