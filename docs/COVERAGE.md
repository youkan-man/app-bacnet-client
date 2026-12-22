# 対応範囲 — 0.5.0

固定コア: `0a82c8247a57d2fe80a91ba6ee8836024c115a2d`

- [対応表](https://github.com/youkan-man/app-bacnet-server/blob/0a82c8247a57d2fe80a91ba6ee8836024c115a2d/docs/COVERAGE.md)
- [動的接続先](https://github.com/youkan-man/app-bacnet-server/blob/0a82c8247a57d2fe80a91ba6ee8836024c115a2d/docs/DYNAMIC-CONNECTIONS.md)
- [MS/TP](https://github.com/youkan-man/app-bacnet-server/blob/0a82c8247a57d2fe80a91ba6ee8836024c115a2d/docs/MS-TP.md)
- [運用境界](https://github.com/youkan-man/app-bacnet-server/blob/0a82c8247a57d2fe80a91ba6ee8836024c115a2d/docs/SECURITY.md)

Web公開先とBACnet側のNIC/宛先は独立です。ログイン・ユーザー権限はありません。
MS/TPはネイティブ実装を含みますが、物理RS-485や第三者機器の適合試験とは区別します。

全操作は接続・ネットワークで選択した宛先を共通利用します。操作ごとのアドレス入力と確認モーダルはありません。サーバーのホストデバイス管理はサーバー版の機能であり、本クライアントは遠隔機器の探索・操作を担当します。
