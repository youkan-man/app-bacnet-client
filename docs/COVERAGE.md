# 対応範囲 — 0.5.0

固定コア: `2223994557b0d3c14e9e0ac645f5c00656b133c7`

- [対応表](https://github.com/youkan-man/app-bacnet-server/blob/2223994557b0d3c14e9e0ac645f5c00656b133c7/docs/COVERAGE.md)
- [動的接続先](https://github.com/youkan-man/app-bacnet-server/blob/2223994557b0d3c14e9e0ac645f5c00656b133c7/docs/DYNAMIC-CONNECTIONS.md)
- [MS/TP](https://github.com/youkan-man/app-bacnet-server/blob/2223994557b0d3c14e9e0ac645f5c00656b133c7/docs/MS-TP.md)
- [運用境界](https://github.com/youkan-man/app-bacnet-server/blob/2223994557b0d3c14e9e0ac645f5c00656b133c7/docs/SECURITY.md)

Web公開先とBACnet側のNIC/宛先は独立です。ログイン・ユーザー権限はありません。
MS/TPはネイティブ実装を含みますが、物理RS-485や第三者機器の適合試験とは区別します。

全操作は接続・ネットワークで選択した宛先を共通利用します。操作ごとのアドレス入力と確認モーダルはありません。サーバーのホストデバイス管理はサーバー版の機能であり、本クライアントは遠隔機器の探索・操作を担当します。
