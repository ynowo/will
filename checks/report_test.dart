import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:will/ui/palettes.dart';
import 'package:will/ui/settings/app_log_page.dart';

void main() {
  const release = String.fromEnvironment('RELEASE');
  final old = release == '1.3.1';

  test('Sakura and Milky Lavender surfaces in the Android source', () {
    expect(release, isIn(['1.3.1', '1.3.19']));
    expect(palettes.length, old ? 14 : 15);
    for (final (id, light, dark) in [
      ('sakura_sky', 0xFFFCF3F6, 0xFF1A0E12),
      ('lavender_milk', 0xFFF6F4FB, 0xFF120F19),
    ]) {
      expect(paletteScheme(id, Brightness.light).surface.toARGB32(), light);
      expect(paletteScheme(id, Brightness.dark).surface.toARGB32(), dark);
    }
  });

  testWidgets('Copy all while the native log is still loading', (tester) async {
    expect(release, isIn(['1.3.1', '1.3.19']));
    const vpn = MethodChannel('will/vpn');
    final messenger = tester.binding.defaultBinaryMessenger;
    final pending = Completer<String>();
    final requests = <String>[];
    var copying = false;
    String? copied;
    messenger.setMockMethodCallHandler(vpn, (call) async {
      if (copying) requests.add(call.method);
      if (call.method == 'nativeLog' && copying) return pending.future;
      if (call.method == 'processExits') return copying ? 'exit-B' : 'exit-A';
      return '';
    });
    messenger.setMockMethodCallHandler(SystemChannels.platform, (call) async {
      if (call.method == 'Clipboard.setData') copied = call.arguments['text'];
      return null;
    });
    addTearDown(() {
      messenger.setMockMethodCallHandler(vpn, null);
      messenger.setMockMethodCallHandler(SystemChannels.platform, null);
    });
    await tester.pumpWidget(const MaterialApp(home: AppLogPage()));
    await tester.pumpAndSettle();
    copying = true;
    await tester.tap(find.byTooltip('Скопировать весь журнал'));
    await tester.pump();
    expect(requests, old ? ['nativeLog'] : ['nativeLog', 'processExits']);
    expect(copied, isNull);
    pending.complete('2026-12-18 07:10 I/test ready');
    await tester.pump();
    expect(copied, contains('ready'));
    expect(copied, contains(old ? 'exit-A' : 'exit-B'));
    expect(copied, isNot(contains(old ? 'exit-B' : 'exit-A')));
    await tester.pumpWidget(const SizedBox.shrink());
  });
}
